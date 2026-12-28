"""Phase 10.3 production configuration validator tests."""

from __future__ import annotations

import pytest

from app.core.config import Settings
from app.core.production_checks import assert_production_settings, validate_production_settings


def test_production_checks_reject_unsafe_defaults() -> None:
    unsafe = Settings(
        app_env="production",
        debug=True,
        enforce_user_auth=True,
        auth_secret_key="x" * 40,
        cors_origins="*",
        database_url="sqlite:///local.sqlite",
        redis_url=None,
        postgres_password="change_me",
    )
    errors = validate_production_settings(unsafe)
    joined = " ".join(errors)
    assert "DEBUG" in joined
    assert "PostgreSQL" in joined
    assert "REDIS_URL" in joined
    assert "CORS_ORIGINS" in joined
    assert "POSTGRES_PASSWORD" in joined
    with pytest.raises(RuntimeError):
        assert_production_settings(unsafe)


def test_production_checks_pass_with_valid_config() -> None:
    safe = Settings(
        app_env="production",
        debug=False,
        enforce_user_auth=True,
        auth_secret_key="z" * 48,
        cors_origins="https://terminal.example.com",
        trusted_hosts="terminal.example.com",
        database_url="postgresql+psycopg://tis_user:secret@db.internal:5432/tis",
        redis_url="redis://:secret@redis.internal:6379/0",
        rate_limit_fail_closed=True,
        postgres_password="strong-prod-password",
    )
    assert validate_production_settings(safe) == []
