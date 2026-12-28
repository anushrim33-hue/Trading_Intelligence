"""Phase 10.3 liveness and readiness probe tests (no secret leakage)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_liveness_and_readiness_probes(tmp_path: Path) -> None:
    db_file = tmp_path / "health.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
    )
    with TestClient(create_app(settings=settings)) as client:
        live = client.get("/api/v1/health/live")
        assert live.status_code == 200
        assert live.json()["status"] == "alive"

        ready = client.get("/api/v1/health/ready")
        assert ready.status_code == 200
        body = ready.json()
        assert body["status"] == "ready"
        assert body["checks"]["database"]["ok"] is True
        assert body["checks"]["migrations"]["ok"] is True
        assert body["checks"]["rate_limiter"]["ok"] is True
        assert body["checks"]["auth"]["ok"] is True
        # Never expose DB path / connection string in health payload
        assert "sqlite:///" not in ready.text
