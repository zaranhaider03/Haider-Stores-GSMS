"""Create Supabase clients for browser-equivalent staff API requests."""

from functools import lru_cache

from supabase import Client, create_client

from config import get_settings


@lru_cache(maxsize=1)
def get_supabase_client() -> Client:
    """Return a cached client using only the public/anon key."""

    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_anon_key)


def create_authenticated_supabase_client(
    access_token: str,
    refresh_token: str,
) -> Client:
    """Create a public-key client carrying the staff member's JWT."""

    settings = get_settings()
    client = create_client(settings.supabase_url, settings.supabase_anon_key)
    client.auth.set_session(access_token, refresh_token)
    return client

def get_supabase_admin_client() -> Client:
    """Return a server-side Supabase client with the service-role key."""

    settings = get_settings()
    service_role_key = settings.supabase_service_role_key

    if not service_role_key:
        raise RuntimeError(
            "SUPABASE_SERVICE_ROLE_KEY is missing from environment settings."
        )

    return create_client(
        settings.supabase_url,
        service_role_key,
    )
