"""Health and system status service logic (kept outside API routes)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel

from app.core.config import Settings


class TrackSummary(BaseModel):
    """Static architecture summary for a trading engine track."""

    id: Literal["positional", "intraday"]
    name: str
    universe: str
    horizons: list[str]
    data_frequency: str
    architecture_style: str
    status: Literal["scaffolded_not_implemented"] = "scaffolded_not_implemented"


class HealthResponse(BaseModel):
    """Response payload for the health endpoint."""

    status: Literal["ok"]
    service: str
    version: str
    environment: str
    phase: str
    timestamp: str
    live_trading_enabled: bool
    broker_adapter: str
    tracks: list[TrackSummary]


def build_health_response(settings: Settings) -> HealthResponse:
    """Build the Phase 0 health response from application settings."""
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        phase="Phase 1 — Data Engineering Foundation",
        timestamp=datetime.now(timezone.utc).isoformat(),
        live_trading_enabled=settings.live_trading_enabled,
        broker_adapter=settings.broker_adapter,
        tracks=[
            TrackSummary(
                id="positional",
                name="Track A — Positional Intelligence",
                universe="Nifty 500",
                horizons=["20 trading days (relative return)"],
                data_frequency="Daily & fundamental (point-in-time)",
                architecture_style="Batch research & cross-sectional ranking",
            ),
            TrackSummary(
                id="intraday",
                name="Track B — Intraday Intelligence",
                universe="Liquid Nifty 100/200",
                horizons=["15m", "30m", "60m"],
                data_frequency="1-minute & 5-minute bars",
                architecture_style="Event-driven simulation",
            ),
        ],
    )
