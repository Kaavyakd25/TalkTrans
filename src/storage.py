from contextlib import contextmanager
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import sqlite3
import uuid

import soundfile as sf

PROJECT_ROOT = Path(__file__).resolve().parent.parent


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
    """Yield a SQLite connection configured with dict-like row access."""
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
    """Create persistent storage directories and the recordings table if missing."""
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


def _row_to_dict(row):
    """Serialize a SQLite row into the API response dictionary."""
    recording_id = row["id"]
    keys = row.keys()
    original_codemix = row["codemix_transcript"]
    original_english = row["english_translation"]
    edited_codemix = row["edited_codemix_transcript"] if "edited_codemix_transcript" in keys else None
    edited_english = row["edited_english_translation"] if "edited_english_translation" in keys else None
    raw_source = row["translation_source"] if "translation_source" in keys else None
    if edited_english is None:
        translation_source = "auto_api"
    else:
        translation_source = raw_source if raw_source in ("auto_sync", "manual_edit") else "manual_edit"
    updated_at = row["updated_at"] if "updated_at" in keys else None

    return {
        "id": recording_id,
        "title": row["title"],
        "audio_filename": row["audio_filename"],
        "audio_url": f"/api/recordings/{recording_id}/audio",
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


def save_recording(
    source_audio_path,
    audio_filename,
    suffix,
    codemix,
    english,
    duration_seconds,
    processing_time,
    error_message=None,
):
    """Persist the uploaded audio file on disk and insert metadata into SQLite."""
    init_db()
    recording_id = uuid.uuid4().hex
    safe_suffix = suffix if suffix.startswith(".") else f".{suffix}"
    stored_filename = f"{recording_id}{safe_suffix}"
    destination = UPLOAD_DIR / stored_filename

    shutil.copy2(source_audio_path, destination)

    status = "partial" if error_message else "completed"
    title = generate_recording_title(codemix, english, audio_filename)
    created_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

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


def list_recordings(search_query=None):
    """Return recordings ordered newest-first, optionally filtered by search text."""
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


def get_recording(recording_id):
    """Fetch a single recording record by ID, or None if missing."""
    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()
    return _row_to_dict(row) if row else None


def get_recording_audio(recording_id):
    """Resolve the stored audio Path and original filename safely."""
    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT audio_path, audio_filename FROM recordings WHERE id = ?",
            (recording_id,),
        ).fetchone()

    if not row:
        return None, None

    candidate = (UPLOAD_DIR / row["audio_path"]).resolve()
    upload_root = UPLOAD_DIR.resolve()
    # Guard against path traversal if the DB row was ever altered externally.
    if upload_root not in candidate.parents or not candidate.is_file():
        return None, None

    return candidate, row["audio_filename"]


def rename_recording(recording_id, new_title):
    """Update a recording's display title and return the updated record."""
    init_db()
    cleaned_title = (new_title or "").strip()
    if not cleaned_title:
        raise ValueError("Recording title cannot be empty.")
    if len(cleaned_title) > 120:
        cleaned_title = cleaned_title[:120].rstrip()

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
    recording_id, section, new_text, translation_source="manual_edit"
):
    """Save edited transcript or translation without overwriting original API text."""
    init_db()
    if section not in ("codemix", "english"):
        raise ValueError("Invalid section. Expected 'codemix' or 'english'.")
    if not isinstance(new_text, str) or not new_text.strip():
        raise ValueError("Edited text cannot be empty.")

    cleaned_text = new_text.strip()
    updated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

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
            source_val = (
                translation_source
                if translation_source in ("auto_sync", "manual_edit")
                else "manual_edit"
            )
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


def restore_recording_original(recording_id, section="all"):
    """Clear edited text for the requested section(s), restoring original API output."""
    init_db()
    if section not in ("codemix", "english", "all"):
        raise ValueError("Invalid section. Expected 'codemix', 'english', or 'all'.")

    updated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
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


def delete_recording(recording_id):
    """Delete a recording row and remove its stored audio file from disk."""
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
