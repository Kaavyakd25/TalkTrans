"""
Migrate existing local SQLite recordings + audio files into an authenticated
user's Supabase PostgreSQL & Storage account.

Usage (from project root):
    .venv\\Scripts\\python.exe src\\migrate_sqlite_to_supabase.py

Reads SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY from .env / environment and
prompts securely for the target user's Supabase email and password.
"""

from getpass import getpass
from pathlib import Path
import sqlite3
import sys

from storage import (
    _guess_mime_type,
    is_supabase_enabled,
)
from supabase_client import (
    create_anon_supabase_client,
    create_user_supabase_client,
    get_supabase_config,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _resolve_source_paths():
    backup_dir = PROJECT_ROOT / "data_backup_20261219"
    default_dir = PROJECT_ROOT / "data"
    if (backup_dir / "talktrans.db").is_file():
        return backup_dir / "talktrans.db", backup_dir / "uploads"
    if (default_dir / "talktrans.db").is_file():
        return default_dir / "talktrans.db", default_dir / "uploads"
    return None, None


def main():
    if not is_supabase_enabled():
        print(
            "Error: Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY in .env before migrating."
        )
        sys.exit(1)

    db_path, uploads_dir = _resolve_source_paths()
    if not db_path:
        print("No local SQLite database found to migrate.")
        return

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM recordings ORDER BY created_at ASC"
    ).fetchall()
    conn.close()

    if not rows:
        print("Local SQLite database has 0 recordings.")
        return

    print(f"Found {len(rows)} local recording(s) in {db_path}.")
    email = input("Enter your Supabase account email: ").strip()
    password = getpass("Enter your Supabase account password: ")

    anon_client = create_anon_supabase_client()
    auth_res = anon_client.auth.sign_in_with_password(
        {"email": email, "password": password}
    )
    session = getattr(auth_res, "session", None)
    user = getattr(auth_res, "user", None)
    if not session or not user:
        print("Authentication failed. Confirm your email/password and try again.")
        sys.exit(1)

    user_id = str(user.id)
    access_token = session.access_token
    user_client = create_user_supabase_client(access_token)
    _, _, bucket = get_supabase_config()

    migrated = 0
    skipped = 0
    for row in rows:
        rec_id = row["id"]
        existing = (
            user_client.table("recordings")
            .select("id")
            .eq("id", rec_id)
            .limit(1)
            .execute()
        )
        if existing.data:
            print(f"  Skipping {rec_id} (already exists in Supabase).")
            skipped += 1
            continue

        local_audio = uploads_dir / row["audio_path"]
        if not local_audio.is_file():
            print(f"  Skipping {rec_id} (audio file missing: {local_audio}).")
            skipped += 1
            continue

        suffix = local_audio.suffix or ".webm"
        object_path = f"{user_id}/{rec_id}{suffix}"
        mime_type = _guess_mime_type(suffix)

        user_client.storage.from_(bucket).upload(
            object_path,
            local_audio.read_bytes(),
            file_options={"content-type": mime_type, "upsert": "true"},
        )

        keys = row.keys()
        payload = {
            "id": rec_id,
            "user_id": user_id,
            "title": row["title"],
            "audio_filename": row["audio_filename"],
            "audio_path": object_path,
            "codemix_transcript": row["codemix_transcript"],
            "english_translation": row["english_translation"],
            "edited_codemix_transcript": (
                row["edited_codemix_transcript"]
                if "edited_codemix_transcript" in keys
                else None
            ),
            "edited_english_translation": (
                row["edited_english_translation"]
                if "edited_english_translation" in keys
                else None
            ),
            "translation_source": (
                row["translation_source"]
                if "translation_source" in keys and row["translation_source"]
                else "auto_api"
            ),
            "duration_seconds": row["duration_seconds"],
            "processing_time": row["processing_time"],
            "status": row["status"],
            "error_message": row["error_message"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"] if "updated_at" in keys else None,
        }

        try:
            user_client.table("recordings").insert(payload).execute()
            migrated += 1
            print(f"  Migrated {rec_id}: {row['title']}")
        except Exception as error:
            try:
                user_client.storage.from_(bucket).remove([object_path])
            except Exception:
                pass
            print(f"  Failed migrating {rec_id}: {error}")

    print(f"Done. Migrated: {migrated}, Skipped: {skipped}.")


if __name__ == "__main__":
    main()
