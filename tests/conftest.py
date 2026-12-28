"""Shared pytest fixtures for Phase 0 backend tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def test_settings() -> Settings:
    """Return isolated test settings that do not rely on a local `.env` file."""
    return Settings(
        _env_file=None,
        app_env="test",
        debug=True,
        log_level="INFO",
        log_format="text",
        cors_origins="http://localhost:5173",
    )


@pytest.fixture
def client(test_settings: Settings) -> TestClient:
    """Return a FastAPI TestClient wired to test settings."""
    app = create_app(settings=test_settings)
    with TestClient(app) as test_client:
        yield test_client
