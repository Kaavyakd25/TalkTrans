import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import ClientOptions, create_client

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_STORAGE_BUCKET = "talktrans-audio"


class StorageConfigError(RuntimeError):
    """Raised when persistent storage configuration is missing or invalid."""


class AuthRequiredError(PermissionError):
    """Raised when a valid authenticated Supabase user session is required."""


class StorageOperationError(RuntimeError):
    """Raised when a Supabase Postgres or Storage operation fails."""


def is_production_environment():
    """Return True when running on Render or explicit production mode."""
    render_flag = os.getenv("RENDER", "").strip().lower() == "true"
    flask_env = os.getenv("FLASK_ENV", "").strip().lower() == "production"
    app_env = os.getenv("APP_ENV", "").strip().lower() == "production"
    return render_flag or flask_env or app_env


def get_supabase_config():
    """Return (supabase_url, publishable_key, bucket_name) from environment."""
    url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    key = (
        os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()
        or os.getenv("SUPABASE_ANON_KEY", "").strip()
        or os.getenv("SUPABASE_KEY", "").strip()
    )
    bucket = os.getenv("SUPABASE_STORAGE_BUCKET", "").strip() or DEFAULT_STORAGE_BUCKET
    return url, key, bucket


def is_supabase_enabled():
    """
    Determine whether Supabase should be used.

    - In production (e.g. Render), Supabase credentials are mandatory; missing
      credentials raise StorageConfigError rather than falling back to local SQLite.
    - Partial credentials always raise StorageConfigError.
    - In local development without Supabase env vars (unless STORAGE_BACKEND=supabase),
      returns False so local SQLite development remains available.
    """
    url, key, _ = get_supabase_config()
    forced_backend = os.getenv("STORAGE_BACKEND", "").strip().lower()

    if bool(url) ^ bool(key):
        raise StorageConfigError(
            "Incomplete Supabase configuration. Both SUPABASE_URL and "
            "SUPABASE_PUBLISHABLE_KEY must be set."
        )

    if url and key:
        if not url.startswith(("https://", "http://")):
            raise StorageConfigError("SUPABASE_URL must start with https:// or http://.")
        return True

    if is_production_environment() or forced_backend == "supabase":
        raise StorageConfigError(
            "Supabase is not configured. Set SUPABASE_URL and "
            "SUPABASE_PUBLISHABLE_KEY environment variables."
        )

    return False


def create_anon_supabase_client():
    """Create a stateless Supabase client using only the public publishable key."""
    url, key, _ = get_supabase_config()
    if not url or not key:
        raise StorageConfigError(
            "Supabase credentials are missing. Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY."
        )
    return create_client(
        url,
        key,
        options=ClientOptions(
            auto_refresh_token=False,
            persist_session=False,
            storage_client_timeout=60,
        ),
    )


def create_user_supabase_client(access_token):
    """
    Create a Supabase client scoped to the authenticated user's JWT so Postgres
    and Storage RLS policies enforce per-user access on every operation.
    """
    if not access_token or not str(access_token).strip():
        raise AuthRequiredError("Authentication token is required.")

    url, key, _ = get_supabase_config()
    if not url or not key:
        raise StorageConfigError(
            "Supabase credentials are missing. Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY."
        )

    return create_client(
        url,
        key,
        options=ClientOptions(
            headers={"Authorization": f"Bearer {access_token.strip()}"},
            auto_refresh_token=False,
            persist_session=False,
            storage_client_timeout=60,
        ),
    )


def verify_access_token(access_token):
    """Validate a Supabase JWT via Supabase Auth and return (user_id, email)."""
    if not access_token or not str(access_token).strip():
        raise AuthRequiredError("Please sign in to continue.")

    client = create_anon_supabase_client()
    try:
        response = client.auth.get_user(access_token.strip())
    except Exception as error:
        raise AuthRequiredError(
            "Your session has expired or is invalid. Please sign in again."
        ) from error

    user = getattr(response, "user", None)
    if not user or not getattr(user, "id", None):
        raise AuthRequiredError("Please sign in to continue.")

    return str(user.id), getattr(user, "email", None)
