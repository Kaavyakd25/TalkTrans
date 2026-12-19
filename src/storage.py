from contextlib import contextmanager
from datetime import datetime, timezone
import logging
import mimetypes
import os
from pathlib import Path
import shutil
import sqlite3
import uuid

import soundfile as sf

from supabase_client import (
    AuthRequiredError,
    StorageConfigError,
    StorageOperationError,
    create_user_supabase_client,
    get_supabase_config,
    is_production_environment,
    is_supabase_enabled,
)

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

AUDIO_MIME_TYPES = {
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
}


def _resolve_data_dir():
    """Use DATA_DIR from environment when provided, else default to project data/."""
    configured = os.getenv("DATA_DIR", "").strip()
    if configured:
        return Path(configured).expanduser().resolve()
    return PROJECT_ROOT / "data"


DATA_DIR = _resolve_data_dir()
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "talktrans.db"


@contextmanager
def get_connection():
    """Yield a local SQLite connection (local development fallback only)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000;")
    conn.execute("PRAGMA journal_mode=WAL;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Initialize local SQLite tables when running without Supabase in local dev."""
    if is_supabase_enabled():
        return

    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS recordings (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                audio_filename TEXT NOT NULL,
                audio_path TEXT NOT NULL,
                codemix_transcript TEXT,
                english_translation TEXT,
                edited_codemix_transcript TEXT,
                edited_english_translation TEXT,
                translation_source TEXT DEFAULT 'auto_api',
                duration_seconds REAL,
                processing_time REAL,
                status TEXT NOT NULL,
                error_message TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT
            )
            """
        )
        existing_columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(recordings)").fetchall()
        }
        for col_name, col_type in (
            ("edited_codemix_transcript", "TEXT"),
            ("edited_english_translation", "TEXT"),
            ("translation_source", "TEXT DEFAULT 'auto_api'"),
            ("updated_at", "TEXT"),
        ):
            if col_name not in existing_columns:
                conn.execute(
                    f"ALTER TABLE recordings ADD COLUMN {col_name} {col_type}"
                )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_recordings_created_at
            ON recordings (created_at DESC)
            """
        )


def _row_to_dict(row, audio_url_override=None):
    """Serialize a SQLite or Supabase row into the API response dictionary."""
    recording_id = row["id"]
    keys = row.keys() if hasattr(row, "keys") else ()
    original_codemix = row["codemix_transcript"] if "codemix_transcript" in keys else None
    original_english = row["english_translation"] if "english_translation" in keys else None
    edited_codemix = row["edited_codemix_transcript"] if "edited_codemix_transcript" in keys else None
    edited_english = row["edited_english_translation"] if "edited_english_translation" in keys else None
    raw_source = row["translation_source"] if "translation_source" in keys else None

    if edited_english is None:
        translation_source = "auto_api"
    else:
        translation_source = (
            raw_source if raw_source in ("auto_sync", "manual_edit") else "manual_edit"
        )
    updated_at = row["updated_at"] if "updated_at" in keys else None

    return {
        "id": recording_id,
        "title": row["title"],
        "audio_filename": row["audio_filename"],
        "audio_url": (
            audio_url_override
            if audio_url_override is not None
            else f"/api/recordings/{recording_id}/audio"
        ),
        "codemix": edited_codemix if edited_codemix is not None else original_codemix,
        "english": edited_english if edited_english is not None else original_english,
        "original_codemix": original_codemix,
        "original_english": original_english,
        "is_codemix_edited": edited_codemix is not None,
        "is_english_edited": edited_english is not None,
        "translation_source": translation_source,
        "duration_seconds": row["duration_seconds"],
        "response_time": row["processing_time"],
        "status": row["status"],
        "error": row["error_message"],
        "created_at": row["created_at"],
        "updated_at": updated_at,
    }


def extract_audio_duration(file_path, fallback_duration=None):
    """Read audio duration via soundfile when supported, else use client fallback."""
    try:
        info = sf.info(str(file_path))
        if info.duration and info.duration > 0:
            return round(float(info.duration), 2)
    except (OSError, RuntimeError, ValueError):
        pass

    if fallback_duration is not None:
        try:
            parsed = float(fallback_duration)
            if parsed >= 0:
                return round(parsed, 2)
        except (TypeError, ValueError):
            pass

    return None


def generate_recording_title(codemix, english, audio_filename):
    """Build a concise, readable sidebar title from the translation output."""
    source_text = (english or codemix or "").strip()
    if source_text:
        words = source_text.split()
        snippet = " ".join(words[:7])
        if len(snippet) > 48:
            snippet = snippet[:45].rstrip() + "..."
        elif len(words) > 7:
            snippet += "..."
        return snippet

    stem = Path(audio_filename or "Recording").stem.replace("_", " ").strip()
    return stem[:48] or "Untitled Recording"


def _guess_mime_type(suffix):
    ext = suffix.lower() if suffix.startswith(".") else f".{suffix.lower()}"
    if ext in AUDIO_MIME_TYPES:
        return AUDIO_MIME_TYPES[ext]
    guessed, _ = mimetypes.guess_type(f"file{ext}")
    return guessed or "application/octet-stream"


def _require_supabase_context(user_id, access_token):
    if not user_id or not access_token:
        raise AuthRequiredError("Please sign in to access your recording history.")
    _, _, bucket = get_supabase_config()
    client = create_user_supabase_client(access_token)
    return client, bucket


def _format_supabase_error(error):
    """Extract readable Supabase/PostgREST error fields without leaking secrets."""
    parts = []
    for attr in ("code", "message", "hint", "details"):
        val = getattr(error, attr, None)
        if val:
            parts.append(f"{attr}={val}")
    if parts:
        return "; ".join(parts)
    if isinstance(error, dict):
        return "; ".join(f"{k}={v}" for k, v in error.items() if v)
    return str(error) or type(error).__name__


def _raise_storage_operation_error(context, public_message, error):
    """Log the full Supabase error and include details in local development."""
    detail = _format_supabase_error(error)
    logger.exception("Supabase %s failed: %s", context, detail)
    if is_production_environment():
        raise StorageOperationError(public_message) from error
    raise StorageOperationError(f"{public_message} [{detail}]") from error


def _create_signed_audio_url(client, bucket, object_path, expires_in=3600):
    if not object_path:
        return None
    try:
        signed = client.storage.from_(bucket).create_signed_url(object_path, expires_in)
        if isinstance(signed, dict):
            return signed.get("signedURL") or signed.get("signedUrl")
    except Exception as error:
        _raise_storage_operation_error(
            "create_signed_url",
            "Could not generate audio playback URL from Supabase Storage.",
            error,
        )
    return None


def _matches_search(row, term):
    haystacks = (
        row.get("title") or "",
        row.get("audio_filename") or "",
        row.get("codemix_transcript") or "",
        row.get("english_translation") or "",
        row.get("edited_codemix_transcript") or "",
        row.get("edited_english_translation") or "",
    )
    return any(term in text.lower() for text in haystacks)


def save_recording(
    source_audio_path,
    audio_filename,
    suffix,
    codemix,
    english,
    duration_seconds,
    processing_time,
    error_message=None,
    user_id=None,
    access_token=None,
):
    """Persist audio + metadata atomically (Supabase in production/configured, SQLite in local dev)."""
    recording_id = uuid.uuid4().hex
    safe_suffix = suffix if suffix.startswith(".") else f".{suffix}"
    status = "partial" if error_message else "completed"
    title = generate_recording_title(codemix, english, audio_filename)
    created_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    if is_supabase_enabled():
        client, bucket = _require_supabase_context(user_id, access_token)
        object_path = f"{user_id}/{recording_id}{safe_suffix}"
        mime_type = _guess_mime_type(safe_suffix)

        try:
            audio_bytes = Path(source_audio_path).read_bytes()
        except OSError as error:
            raise StorageOperationError("Failed to read uploaded audio file.") from error

        try:
            client.storage.from_(bucket).upload(
                object_path,
                audio_bytes,
                file_options={"content-type": mime_type, "upsert": "false"},
            )
        except Exception as error:
            _raise_storage_operation_error(
                "storage.upload",
                "Failed to upload audio to Supabase Storage. Recording was not saved.",
                error,
            )

        row_payload = {
            "id": recording_id,
            "user_id": user_id,
            "title": title,
            "audio_filename": audio_filename,
            "audio_path": object_path,
            "codemix_transcript": codemix,
            "english_translation": english,
            "translation_source": "auto_api",
            "duration_seconds": duration_seconds,
            "processing_time": processing_time,
            "status": status,
            "error_message": error_message,
            "created_at": created_at,
        }

        try:
            res = client.table("recordings").insert(row_payload).execute()
            rows = res.data or []
            if not rows:
                raise RuntimeError("Database insert returned no recording row.")
            saved_row = rows[0]
        except Exception as error:
            # Roll back storage object so incomplete recordings never linger.
            try:
                client.storage.from_(bucket).remove([object_path])
            except Exception as rollback_error:
                logger.warning(
                    "Storage rollback failed for %s: %s",
                    object_path,
                    _format_supabase_error(rollback_error),
                )
            _raise_storage_operation_error(
                "recordings.insert",
                "Failed to save recording metadata to Supabase PostgreSQL. "
                "The audio upload was rolled back.",
                error,
            )

        signed_url = _create_signed_audio_url(client, bucket, object_path)
        return _row_to_dict(saved_row, audio_url_override=signed_url)

    # Local SQLite fallback (local development only)
    init_db()
    stored_filename = f"{recording_id}{safe_suffix}"
    destination = UPLOAD_DIR / stored_filename
    shutil.copy2(source_audio_path, destination)

    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO recordings (
                    id,
                    title,
                    audio_filename,
                    audio_path,
                    codemix_transcript,
                    english_translation,
                    duration_seconds,
                    processing_time,
                    status,
                    error_message,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    recording_id,
                    title,
                    audio_filename,
                    stored_filename,
                    codemix,
                    english,
                    duration_seconds,
                    processing_time,
                    status,
                    error_message,
                    created_at,
                ),
            )
            row = conn.execute(
                "SELECT * FROM recordings WHERE id = ?",
                (recording_id,),
            ).fetchone()
    except Exception:
        if destination.exists():
            destination.unlink()
        raise

    return _row_to_dict(row)


def list_recordings(search_query=None, user_id=None, access_token=None):
    """Return recordings ordered newest-first, optionally filtered by search text."""
    if is_supabase_enabled():
        client, _ = _require_supabase_context(user_id, access_token)
        try:
            res = (
                client.table("recordings")
                .select("*")
                .order("created_at", desc=True)
                .execute()
            )
            rows = res.data or []
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.list",
                "Failed to load recording history from Supabase.",
                error,
            )

        if search_query and search_query.strip():
            term = search_query.strip().lower()
            rows = [row for row in rows if _matches_search(row, term)]

        return [_row_to_dict(row) for row in rows]

    init_db()
    with get_connection() as conn:
        if search_query and search_query.strip():
            term = f"%{search_query.strip().lower()}%"
            rows = conn.execute(
                """
                SELECT * FROM recordings
                WHERE LOWER(title) LIKE ?
                   OR LOWER(audio_filename) LIKE ?
                   OR LOWER(COALESCE(codemix_transcript, '')) LIKE ?
                   OR LOWER(COALESCE(english_translation, '')) LIKE ?
                   OR LOWER(COALESCE(edited_codemix_transcript, '')) LIKE ?
                   OR LOWER(COALESCE(edited_english_translation, '')) LIKE ?
                ORDER BY created_at DESC
                """,
                (term, term, term, term, term, term),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM recordings ORDER BY created_at DESC"
            ).fetchall()

    return [_row_to_dict(row) for row in rows]


def get_recording(recording_id, user_id=None, access_token=None):
    """Fetch a single recording record by ID, or None if missing."""
    if is_supabase_enabled():
        client, bucket = _require_supabase_context(user_id, access_token)
        try:
            res = (
                client.table("recordings")
                .select("*")
                .eq("id", recording_id)
                .limit(1)
                .execute()
            )
            rows = res.data or []
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.get",
                "Failed to load recording from Supabase.",
                error,
            )

        if not rows:
            return None

        row = rows[0]
        signed_url = _create_signed_audio_url(client, bucket, row.get("audio_path"))
        return _row_to_dict(row, audio_url_override=signed_url)

    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()
    return _row_to_dict(row) if row else None


def get_recording_audio(recording_id, user_id=None, access_token=None):
    """
    In local dev mode, return (Path, filename) from disk.
    In Supabase mode, return (bytes, filename, mimetype) from private Storage.
    """
    if is_supabase_enabled():
        client, bucket = _require_supabase_context(user_id, access_token)
        try:
            res = (
                client.table("recordings")
                .select("audio_path, audio_filename")
                .eq("id", recording_id)
                .limit(1)
                .execute()
            )
            rows = res.data or []
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.audio_lookup",
                "Failed to look up audio file metadata.",
                error,
            )

        if not rows:
            return None, None, None

        object_path = rows[0]["audio_path"]
        audio_filename = rows[0]["audio_filename"]
        try:
            audio_bytes = client.storage.from_(bucket).download(object_path)
        except Exception as error:
            _raise_storage_operation_error(
                "storage.download",
                "Failed to download audio file from Supabase Storage.",
                error,
            )

        mime_type = _guess_mime_type(Path(object_path).suffix or ".wav")
        return audio_bytes, audio_filename, mime_type

    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT audio_path, audio_filename FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()

    if not row:
        return None, None, None

    candidate = (UPLOAD_DIR / row["audio_path"]).resolve()
    upload_root = UPLOAD_DIR.resolve()
    if upload_root not in candidate.parents or not candidate.is_file():
        return None, None, None

    return candidate, row["audio_filename"], _guess_mime_type(candidate.suffix)


def rename_recording(recording_id, new_title, user_id=None, access_token=None):
    """Update a recording's display title and return the updated record."""
    cleaned_title = (new_title or "").strip()
    if not cleaned_title:
        raise ValueError("Recording title cannot be empty.")
    if len(cleaned_title) > 120:
        cleaned_title = cleaned_title[:120].rstrip()

    if is_supabase_enabled():
        client, bucket = _require_supabase_context(user_id, access_token)
        updated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        try:
            res = (
                client.table("recordings")
                .update({"title": cleaned_title, "updated_at": updated_at})
                .eq("id", recording_id)
                .execute()
            )
            rows = res.data or []
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.rename",
                "Failed to rename recording in Supabase.",
                error,
            )

        if not rows:
            return None
        row = rows[0]
        signed_url = _create_signed_audio_url(client, bucket, row.get("audio_path"))
        return _row_to_dict(row, audio_url_override=signed_url)

    init_db()
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE recordings SET title = ? WHERE id = ?",
            (cleaned_title, recording_id),
        )
        if cursor.rowcount == 0:
            return None
        row = conn.execute(
            "SELECT * FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()

    return _row_to_dict(row)


def update_recording_transcript(
    recording_id,
    section,
    new_text,
    translation_source="manual_edit",
    user_id=None,
    access_token=None,
):
    """Save edited transcript or translation without overwriting original API text."""
    if section not in ("codemix", "english"):
        raise ValueError("Invalid section. Expected 'codemix' or 'english'.")
    if not isinstance(new_text, str) or not new_text.strip():
        raise ValueError("Edited text cannot be empty.")

    cleaned_text = new_text.strip()
    updated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    source_val = (
        translation_source
        if translation_source in ("auto_sync", "manual_edit")
        else "manual_edit"
    )

    if is_supabase_enabled():
        client, bucket = _require_supabase_context(user_id, access_token)
        update_fields = {"updated_at": updated_at}
        if section == "codemix":
            update_fields["edited_codemix_transcript"] = cleaned_text
        else:
            update_fields["edited_english_translation"] = cleaned_text
            update_fields["translation_source"] = source_val

        try:
            res = (
                client.table("recordings")
                .update(update_fields)
                .eq("id", recording_id)
                .execute()
            )
            rows = res.data or []
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.update_transcript",
                "Failed to save transcript edits to Supabase.",
                error,
            )

        if not rows:
            return None
        row = rows[0]
        signed_url = _create_signed_audio_url(client, bucket, row.get("audio_path"))
        return _row_to_dict(row, audio_url_override=signed_url)

    init_db()
    with get_connection() as conn:
        if section == "codemix":
            cursor = conn.execute(
                """
                UPDATE recordings
                SET edited_codemix_transcript = ?, updated_at = ?
                WHERE id = ?
                """,
                (cleaned_text, updated_at, recording_id),
            )
        else:
            cursor = conn.execute(
                """
                UPDATE recordings
                SET edited_english_translation = ?, translation_source = ?, updated_at = ?
                WHERE id = ?
                """,
                (cleaned_text, source_val, updated_at, recording_id),
            )
        if cursor.rowcount == 0:
            return None
        row = conn.execute(
            "SELECT * FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()

    return _row_to_dict(row)


def restore_recording_original(
    recording_id, section="all", user_id=None, access_token=None
):
    """Clear edited text for the requested section(s), restoring original API output."""
    if section not in ("codemix", "english", "all"):
        raise ValueError("Invalid section. Expected 'codemix', 'english', or 'all'.")

    updated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    if is_supabase_enabled():
        client, bucket = _require_supabase_context(user_id, access_token)
        update_fields = {"updated_at": updated_at}
        if section == "codemix":
            update_fields["edited_codemix_transcript"] = None
        elif section == "english":
            update_fields["edited_english_translation"] = None
            update_fields["translation_source"] = "auto_api"
        else:
            update_fields["edited_codemix_transcript"] = None
            update_fields["edited_english_translation"] = None
            update_fields["translation_source"] = "auto_api"

        try:
            res = (
                client.table("recordings")
                .update(update_fields)
                .eq("id", recording_id)
                .execute()
            )
            rows = res.data or []
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.restore",
                "Failed to restore original transcript in Supabase.",
                error,
            )

        if not rows:
            return None
        row = rows[0]
        signed_url = _create_signed_audio_url(client, bucket, row.get("audio_path"))
        return _row_to_dict(row, audio_url_override=signed_url)

    init_db()
    if section == "codemix":
        assignments = "edited_codemix_transcript = NULL, updated_at = ?"
    elif section == "english":
        assignments = (
            "edited_english_translation = NULL, "
            "translation_source = 'auto_api', "
            "updated_at = ?"
        )
    else:
        assignments = (
            "edited_codemix_transcript = NULL, "
            "edited_english_translation = NULL, "
            "translation_source = 'auto_api', "
            "updated_at = ?"
        )

    with get_connection() as conn:
        cursor = conn.execute(
            f"UPDATE recordings SET {assignments} WHERE id = ?",
            (updated_at, recording_id),
        )
        if cursor.rowcount == 0:
            return None
        row = conn.execute(
            "SELECT * FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()

    return _row_to_dict(row)


def delete_recording(recording_id, user_id=None, access_token=None):
    """Delete a recording row and remove its stored audio file."""
    if is_supabase_enabled():
        client, bucket = _require_supabase_context(user_id, access_token)
        try:
            lookup = (
                client.table("recordings")
                .select("id, audio_path")
                .eq("id", recording_id)
                .limit(1)
                .execute()
            )
            rows = lookup.data or []
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.delete_lookup",
                "Failed to look up recording for deletion.",
                error,
            )

        if not rows:
            return False

        object_path = rows[0].get("audio_path")
        if object_path:
            try:
                client.storage.from_(bucket).remove([object_path])
            except Exception as error:
                _raise_storage_operation_error(
                    "storage.remove",
                    "Failed to delete audio file from Supabase Storage.",
                    error,
                )

        try:
            del_res = (
                client.table("recordings")
                .delete()
                .eq("id", recording_id)
                .execute()
            )
            if not (del_res.data or []):
                return False
        except Exception as error:
            _raise_storage_operation_error(
                "recordings.delete",
                "Audio file was removed, but database record deletion failed.",
                error,
            )

        return True

    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT audio_path FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()
        if not row:
            return False
        conn.execute("DELETE FROM recordings WHERE id = ?", (recording_id,))

    candidate = (UPLOAD_DIR / row["audio_path"]).resolve()
    upload_root = UPLOAD_DIR.resolve()
    if upload_root in candidate.parents and candidate.is_file():
        candidate.unlink()

    return True
