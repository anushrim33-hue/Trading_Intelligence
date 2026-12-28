"""Phase 10.2 API security headers, rate limiting, and production config guard tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_production_config_requires_auth_and_strong_secret() -> None:
    with pytest.raises(ValueError, match="enforce_user_auth"):
        Settings(
            app_env="production",
            enforce_user_auth=False,
            auth_secret_key="x" * 40,
        )
    with pytest.raises(ValueError, match="AUTH_SECRET_KEY"):
        Settings(
            app_env="production",
            enforce_user_auth=True,
            auth_secret_key="short",
        )


def test_security_headers_and_rate_limiting(tmp_path: Path) -> None:
    db_file = tmp_path / "sec.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
        rate_limit_per_minute=10,
    )
    with TestClient(create_app(settings=settings)) as client:
        resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        assert resp.headers.get("x-content-type-options") == "nosniff"
        assert resp.headers.get("x-frame-options") == "DENY"
        assert resp.headers.get("cache-control") == "no-store"

        statuses = [client.get("/api/v1/market/overview").status_code for _ in range(12)]
        assert 200 in statuses
        assert 429 in statuses
