"""FastAPI dependency providers backed by application state."""

from __future__ import annotations

from pathlib import Path

from fastapi import Request

from app.core.config import Settings
from app.core.production_checks import assert_production_settings
from app.core.rate_limit import build_rate_limiter
from app.shared.auth import AuthService
from app.shared.db.ai_review_repo import AIReviewRepository
from app.shared.db.catalog import DataCatalogRepository
from app.shared.db.governance_repo import PersistentGovernanceService
from app.shared.db.membership_review_repo import MembershipReviewRepository
from app.shared.db.migrations import run_upgrades
from app.shared.db.workspace_repo import WorkspaceRepository
from app.shared.paper_trading import PaperTradingService


def resolve_database_url(settings: Settings) -> str:
    """Resolve SQLAlchemy URL, defaulting to a local SQLite workspace DB if unset."""
    if settings.database_url:
        return settings.database_url
    db_path = Path(settings.data_dir) / "workspace" / "tis_workspace.sqlite"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{db_path.as_posix()}"


def init_app_services(app_state, settings: Settings) -> None:
    """Initialize stateful workspace services on FastAPI ``app.state``."""
    assert_production_settings(settings)
    db_url = resolve_database_url(settings)
    app_state.database_url = db_url
    run_upgrades(db_url)
    app_state.auth_service = AuthService(
        db_url,
        secret_key=settings.auth_secret_key,
        token_expire_minutes=settings.access_token_expire_minutes,
        issuer=settings.jwt_issuer,
        audience=settings.jwt_audience,
    )
    app_state.paper_service = PaperTradingService(db_url)
    app_state.workspace_repo = WorkspaceRepository(db_url)
    app_state.catalog_repo = DataCatalogRepository(db_url)
    app_state.catalog_repo.create_schema()
    app_state.membership_review_repo = MembershipReviewRepository(db_url)
    app_state.membership_review_repo.create_schema()
    app_state.ai_review_repo = AIReviewRepository(db_url)
    app_state.ai_review_repo.create_schema()
    app_state.governance_registry = PersistentGovernanceService(db_url)
    app_state.rate_limiter = build_rate_limiter(
        redis_url=settings.redis_url,
        max_requests=settings.rate_limit_per_minute,
        window_seconds=60,
        fail_closed=settings.rate_limit_fail_closed,
    )


def get_auth_service(request: Request) -> AuthService:
    return request.app.state.auth_service


def get_paper_service(request: Request) -> PaperTradingService:
    return request.app.state.paper_service


def get_workspace_repo(request: Request) -> WorkspaceRepository:
    return request.app.state.workspace_repo


def get_catalog_repo(request: Request) -> DataCatalogRepository:
    return request.app.state.catalog_repo


def get_governance_registry(request: Request) -> PersistentGovernanceService:
    return request.app.state.governance_registry


def get_membership_review_repo(request: Request) -> MembershipReviewRepository:
    return request.app.state.membership_review_repo


def get_ai_review_repo(request: Request) -> AIReviewRepository:
    return request.app.state.ai_review_repo
