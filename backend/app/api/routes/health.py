"""Health check, liveness, and readiness endpoints (no secrets exposed)."""

from __future__ import annotations

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.config import Settings
from app.shared.db.migrations import get_applied_migrations
from app.shared.system_status import HealthResponse, build_health_response

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="Service health check")
def get_health(request: Request) -> HealthResponse:
    """Return service health and architecture metadata."""
    settings: Settings = request.app.state.settings
    return build_health_response(settings)


@router.get("/health/live", summary="Liveness probe")
def get_liveness() -> dict:
    return {"status": "alive"}


@router.get("/health/ready", summary="Readiness probe checking DB, migrations, rate limiter, and auth")
def get_readiness(request: Request) -> JSONResponse:
    checks: dict[str, dict] = {}
    overall_ok = True

    # Database check (never leaks DATABASE_URL)
    try:
        paper = request.app.state.paper_service
        with paper.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        checks["database"] = {"ok": True, "dialect": paper.engine.dialect.name}
    except Exception as exc:
        overall_ok = False
        checks["database"] = {"ok": False, "error": type(exc).__name__}

    # Migration version check
    try:
        applied = get_applied_migrations(request.app.state.database_url)
        checks["migrations"] = {
            "ok": len(applied) > 0,
            "latest": applied[-1] if applied else None,
            "count": len(applied),
        }
        if not applied:
            overall_ok = False
    except Exception as exc:
        overall_ok = False
        checks["migrations"] = {"ok": False, "error": type(exc).__name__}

    # Rate limiter / Redis check
    try:
        limiter = request.app.state.rate_limiter
        ok, detail = limiter.ping()
        checks["rate_limiter"] = {"ok": ok, "status": detail}
        if not ok:
            overall_ok = False
    except Exception as exc:
        overall_ok = False
        checks["rate_limiter"] = {"ok": False, "error": type(exc).__name__}

    # Auth service check
    checks["auth"] = {
        "ok": hasattr(request.app.state, "auth_service"),
        "enforce_user_auth": request.app.state.settings.enforce_user_auth,
    }

    return JSONResponse(
        status_code=status.HTTP_200_OK if overall_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"status": "ready" if overall_ok else "degraded", "checks": checks},
    )
