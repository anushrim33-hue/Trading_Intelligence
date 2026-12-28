"""Strategy Center & Pattern Intelligence read-only routes."""

from __future__ import annotations

from fastapi import APIRouter

from app.patterns.registry import PATTERN_METADATA_TABLE
from app.positional.portfolio.schemas import MarketRegime
from app.positional.portfolio.strategies import STRATEGY_SPECS

strategies_router = APIRouter(prefix="/strategies", tags=["strategies"])
patterns_router = APIRouter(prefix="/patterns", tags=["patterns"])


@strategies_router.get("", summary="List Track A strategies and Track B status")
def list_strategies() -> dict:
    positional = [
        {
            "strategy_id": s.strategy_id,
            "name": s.name,
            "track": "positional",
            "required_features": list(s.required_features),
            "allowed_regimes": [r.value for r in s.allowed_regimes],
            "holding_period_days": s.holding_period_days,
            "rebalance_frequency": s.rebalance_frequency.value,
            "entry_threshold": s.entry_threshold,
            "exit_threshold": s.exit_threshold,
            "explanation_code": s.explanation_code,
            "execution_mode": "RESEARCH_PAPER_ONLY",
        }
        for s in STRATEGY_SPECS
    ]
    return {
        "positional": positional,
        "intraday": {
            "status": "NO_LIVE_STRATEGIES_CONFIGURED",
            "supported_horizons": ["15m", "30m", "60m"],
            "note": "Intraday alpha engine (I01-I50) and risk/execution controls are ready; live signals require real intraday feed.",
        },
    }


@patterns_router.get("", summary="List registered pattern detectors and regimes")
def list_patterns() -> dict:
    patterns = [p.model_dump(mode="json") for p in PATTERN_METADATA_TABLE]
    return {
        "total_patterns": len(patterns),
        "regimes": [r.value for r in MarketRegime],
        "patterns": patterns,
        "live_detection_status": "DATA UNAVAILABLE / NOT CONNECTED",
    }
