"""Tests for environment-based configuration management."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_default_settings_safe_for_phase_0() -> None:
    settings = Settings(_env_file=None)
    assert settings.live_trading_enabled is False
    assert settings.broker_adapter == "none"
    assert settings.api_v1_prefix == "/api/v1"
    assert "http://localhost:5173" in settings.cors_origin_list


def test_live_trading_is_rejected() -> None:
    with pytest.raises(ValidationError, match="Live trading is disabled"):
        Settings(_env_file=None, live_trading_enabled=True)


def test_api_prefix_normalization() -> None:
    settings = Settings(_env_file=None, api_v1_prefix="/api/v2/")
    assert settings.api_v1_prefix == "/api/v2"


def test_api_prefix_must_start_with_slash() -> None:
    with pytest.raises(ValidationError, match="must start with '/'"):
        Settings(_env_file=None, api_v1_prefix="api/v1")


def test_cors_origins_parsing() -> None:
    settings = Settings(
        _env_file=None,
        cors_origins="http://localhost:5173, http://127.0.0.1:5173 , ",
    )
    assert settings.cors_origin_list == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
