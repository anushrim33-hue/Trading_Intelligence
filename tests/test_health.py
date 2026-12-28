"""Tests for the FastAPI health endpoint."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_endpoint_returns_phase_0_metadata(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "Trading Intelligence System"
    assert data["environment"] == "test"
    assert data["live_trading_enabled"] is False
    assert data["broker_adapter"] == "none"

    track_ids = {track["id"] for track in data["tracks"]}
    assert track_ids == {"positional", "intraday"}
    for track in data["tracks"]:
        assert track["status"] == "scaffolded_not_implemented"


def test_health_cors_header_for_allowed_origin(client: TestClient) -> None:
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173"},
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
