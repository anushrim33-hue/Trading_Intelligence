"""Dashboard overview, market status, data center, experiments, backtests, reports, and settings."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Query, Request, status
from pydantic import BaseModel, Field

from app.api.deps import (
    get_catalog_repo,
    get_governance_registry,
    get_paper_service,
    get_workspace_repo,
)
from app.core.config import Settings
from app.core.security import require_roles, verify_api_key
from app.shared.auth import TokenPayload, UserRole
from app.shared.db.governance_repo import PersistentGovernanceService
from app.intraday.alpha.registry import INTRADAY_FACTOR_SPECS
from app.patterns.registry import PATTERN_METADATA_TABLE
from app.positional.factors.registry import DEFAULT_REGISTRY
from app.positional.portfolio.strategies import STRATEGY_SPECS
from app.shared.db.catalog import DataCatalogRepository
from app.shared.db.workspace_repo import WorkspaceRepository
from app.shared.paper_trading import PaperTradingService

router = APIRouter(tags=["workspace"])

UNAVAILABLE = "DATA UNAVAILABLE / NOT CONNECTED"


class CreateExperimentRequest(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    track: Literal["positional", "intraday"]
    model_name: str = Field(min_length=1, max_length=128)
    dataset_version: str = "unassigned"
    status: str = "RECORDED"
    metrics: dict = Field(default_factory=dict)
    notes: str | None = None


class CreateBacktestRequest(BaseModel):
    strategy_id: str = Field(min_length=1, max_length=64)
    track: Literal["positional", "intraday"]
    date_start: str | None = None
    date_end: str | None = None
    status: str = "PENDING_DATA"
    is_synthetic: bool = False
    metrics: dict = Field(default_factory=dict)
    notes: str | None = None


class UpdatePreferenceRequest(BaseModel):
    key: str = Field(min_length=1, max_length=64)
    value: str = Field(max_length=1000)


@router.get("/dashboard/overview", summary="Unified Phase 10 dashboard overview")
def dashboard_overview(
    request: Request,
    paper: PaperTradingService = Depends(get_paper_service),
    catalog: DataCatalogRepository = Depends(get_catalog_repo),
    registry: PersistentGovernanceService = Depends(get_governance_registry),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    settings: Settings = request.app.state.settings
    accounts = paper.list_accounts()
    summaries = [paper.get_portfolio_summary(a.account_id) for a in accounts]
    models = registry.list_models()
    datasets = catalog.list_entries()

    total_equity = round(sum(s.equity for s in summaries), 2)
    total_cash = round(sum(s.cash_balance for s in summaries), 2)
    total_market_value = round(sum(s.market_value for s in summaries), 2)
    total_realized = round(sum(s.realized_pnl for s in summaries), 2)
    total_unrealized = round(sum(s.unrealized_pnl for s in summaries), 2)
    total_positions = sum(s.open_positions_count for s in summaries)

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "environment": settings.app_env,
        "live_trading_enabled": settings.live_trading_enabled,
        "broker_adapter": settings.broker_adapter,
        "market_overview": {
            "feed_status": UNAVAILABLE,
            "benchmarks": {
                "NIFTY_50": None,
                "NIFTY_100": None,
                "NIFTY_200": None,
                "NIFTY_500": None,
                "INDIA_VIX": None,
            },
            "breadth": UNAVAILABLE,
            "sector_performance": [],
            "positional_regime": UNAVAILABLE,
            "intraday_regime": UNAVAILABLE,
        },
        "intelligence_overview": {
            "positional_factors_registered": len(DEFAULT_REGISTRY.all()),
            "intraday_factors_registered": len(INTRADAY_FACTOR_SPECS),
            "positional_strategies_registered": len(STRATEGY_SPECS),
            "pattern_detectors_registered": len(PATTERN_METADATA_TABLE),
            "top_candidates_status": UNAVAILABLE,
            "warnings": [
                "Live NSE market data feed is not connected.",
                "PostgreSQL integration is unverified; local SQLite workspace DB is active when DATABASE_URL is unset.",
                "All paper trading fills use simulated placeholder cost assumptions.",
            ],
        },
        "portfolio_overview": {
            "accounts_count": len(accounts),
            "total_equity": total_equity,
            "cash_balance": total_cash,
            "invested_market_value": total_market_value,
            "realized_pnl": total_realized,
            "unrealized_pnl": total_unrealized,
            "open_positions": total_positions,
            "execution_mode": "PAPER_SIMULATION_ONLY",
        },
        "model_overview": {
            "registered_models": len(models),
            "approved_models": sum(
                1 for m in models if m.state == "APPROVED_FOR_PAPER_TRADING"
            ),
            "rejected_models": sum(1 for m in models if m.state == "REJECTED"),
            "pending_research_models": sum(
                1
                for m in models
                if m.state not in ("APPROVED_FOR_PAPER_TRADING", "REJECTED")
            ),
            "auto_approval_enabled": False,
        },
        "data_overview": {
            "datasets_cataloged": len(datasets),
            "status": "ACTIVE" if datasets else UNAVAILABLE,
        },
        "workspace_counts": {
            "experiments": len(repo.list_experiments()),
            "backtests": len(repo.list_backtest_runs()),
            "audit_events": len(repo.list_audit_events(limit=500)),
        },
    }


@router.get("/market/overview", summary="Market data overview and session status")
def market_overview() -> dict:
    return {
        "feed_status": UNAVAILABLE,
        "session_status": "OFFLINE_RESEARCH_MODE",
        "exchange_timezone": "Asia/Kolkata",
        "indices": [
            {"symbol": "NIFTY 50", "value": None, "change_pct": None, "status": UNAVAILABLE},
            {"symbol": "NIFTY 100", "value": None, "change_pct": None, "status": UNAVAILABLE},
            {"symbol": "NIFTY 200", "value": None, "change_pct": None, "status": UNAVAILABLE},
            {"symbol": "NIFTY 500", "value": None, "change_pct": None, "status": UNAVAILABLE},
            {"symbol": "INDIA VIX", "value": None, "change_pct": None, "status": UNAVAILABLE},
        ],
    }


@router.get("/data-center/catalog", summary="Shared data catalog and ingestion runs")
def data_center_catalog(
    catalog: DataCatalogRepository = Depends(get_catalog_repo),
) -> dict:
    entries = catalog.list_entries()
    return {
        "status": "AVAILABLE" if entries else UNAVAILABLE,
        "total_datasets": len(entries),
        "datasets": [e.model_dump(mode="json") for e in entries],
        "storage_layers": {
            "historical_market_data": "Parquet + DuckDB",
            "metadata_target": "PostgreSQL (UNVERIFIED — SQLite active in local/test mode)",
        },
    }


@router.get("/experiments", summary="List research experiments")
def list_experiments(
    track: str | None = Query(default=None),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    return {"experiments": [e.model_dump(mode="json") for e in repo.list_experiments(track)]}


@router.post(
    "/experiments",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    summary="Record a research experiment",
)
def create_experiment(
    payload: CreateExperimentRequest,
    user: TokenPayload | None = Depends(require_roles(UserRole.ADMIN, UserRole.RESEARCHER)),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    exp = repo.create_experiment(**payload.model_dump(), actor=user.username if user else "researcher")
    return {"experiment": exp.model_dump(mode="json")}


@router.get("/backtests", summary="List recorded backtest runs")
def list_backtests(
    track: str | None = Query(default=None),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    return {"runs": [r.model_dump(mode="json") for r in repo.list_backtest_runs(track)]}


@router.post(
    "/backtests",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    summary="Record a backtest run metadata entry",
)
def create_backtest(
    payload: CreateBacktestRequest,
    user: TokenPayload | None = Depends(require_roles(UserRole.ADMIN, UserRole.RESEARCHER)),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    run = repo.create_backtest_run(**payload.model_dump(), actor=user.username if user else "researcher")
    return {"run": run.model_dump(mode="json")}


@router.get("/audit-events", summary="List recent platform audit events")
def list_audit_events(
    category: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    return {"events": [e.model_dump(mode="json") for e in repo.list_audit_events(limit, category)]}


@router.get("/reports/summary", summary="Summary report across tracks and governance")
def reports_summary(
    paper: PaperTradingService = Depends(get_paper_service),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
    registry: PersistentGovernanceService = Depends(get_governance_registry),
) -> dict:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "report_type": "WORKSPACE_READINESS_SUMMARY",
        "tracks": {
            "positional": {
                "factors": len(DEFAULT_REGISTRY.all()),
                "strategies": len(STRATEGY_SPECS),
                "horizon": "20 trading days (t+1 close to t+21 close)",
            },
            "intraday": {
                "factors": len(INTRADAY_FACTOR_SPECS),
                "horizons": ["15m", "30m", "60m"],
            },
        },
        "patterns_registered": len(PATTERN_METADATA_TABLE),
        "paper_accounts": len(paper.list_accounts()),
        "experiments_recorded": len(repo.list_experiments()),
        "backtests_recorded": len(repo.list_backtest_runs()),
        "governed_models": len(registry.list_models()),
        "disclaimer": "Research and paper trading only. No live market feed or real-money execution.",
    }


@router.get("/settings", summary="Read workspace settings and safety invariants")
def get_workspace_settings(
    request: Request,
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    settings: Settings = request.app.state.settings
    return {
        "safety_invariants": {
            "live_trading_enabled": settings.live_trading_enabled,
            "broker_adapter": settings.broker_adapter,
            "api_auth_configured": bool(settings.api_auth_key),
            "database_mode": "external_url" if settings.database_url else "local_sqlite_workspace",
        },
        "preferences": repo.get_preferences(),
    }


@router.post(
    "/settings/preferences",
    dependencies=[Depends(verify_api_key)],
    summary="Save a workspace preference",
)
def save_preference(
    payload: UpdatePreferenceRequest,
    _user: TokenPayload | None = Depends(require_roles(UserRole.ADMIN, UserRole.RESEARCHER, UserRole.PAPER_TRADER)),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    prefs = repo.set_preference(payload.key, payload.value)
    return {"preferences": prefs}
