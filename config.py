
"""Application configuration loaded only from environment variables."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    supabase_anon_key: str
    supabase_service_role_key: str = ""
    app_name: str = "General Store Management System"
    app_environment: str = "development"


def get_settings() -> Settings:
    """Return required application settings or raise a configuration error."""

    supabase_url = os.getenv("SUPABASE_URL", "").strip()
    supabase_anon_key = os.getenv("SUPABASE_ANON_KEY", "").strip()
    service_role_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()

    missing = [
        name
        for name, value in (
            ("SUPABASE_URL", supabase_url),
            ("SUPABASE_ANON_KEY", supabase_anon_key),
        )
        if not value
    ]

    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    if not (
        supabase_url.startswith("https://")
        and ".supabase.co" in supabase_url
    ):
        raise RuntimeError(
            "SUPABASE_URL must be the HTTPS URL of your Supabase project"
        )

    return Settings(
        supabase_url=supabase_url,
        supabase_anon_key=supabase_anon_key,
        supabase_service_role_key=service_role_key,
        app_name=os.getenv(
            "APP_NAME",
            "General Store Management System",
        ).strip(),
        app_environment=os.getenv(
            "APP_ENVIRONMENT",
            "development",
        ).strip(),
    )
