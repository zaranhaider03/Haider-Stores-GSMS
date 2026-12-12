import os

import pytest

import config


def test_missing_supabase_url_raises(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)

    with pytest.raises(RuntimeError, match="Missing required environment variables"):
        config.get_settings()


def test_settings_accept_supabase_project(monkeypatch):
    monkeypatch.setenv(
        "SUPABASE_URL",
        "https://example-project.supabase.co",
    )
    monkeypatch.setenv("SUPABASE_ANON_KEY", "publishable-test-key")

    settings = config.get_settings()

    assert settings.supabase_url.endswith(".supabase.co")
    assert settings.supabase_anon_key == "publishable-test-key"
