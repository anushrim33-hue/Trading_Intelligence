"""FastAPI application entrypoint and factory."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.deps import init_app_services
from app.api.router import api_router
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging, get_logger


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown lifecycle."""
    settings: Settings = app.state.settings
    logger = get_logger("lifecycle")
    logger.info(
        "Starting %s v%s (env=%s, live_trading=%s)",
        settings.app_name,
        settings.app_version,
        settings.app_env,
        settings.live_trading_enabled,
    )
    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Construct and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()
    configure_logging(
        level=resolved_settings.log_level,
        log_format=resolved_settings.log_format,
    )

    expose_docs = resolved_settings.app_env not in ("staging", "production")
    app = FastAPI(
        title=resolved_settings.app_name,
        version=resolved_settings.app_version,
        description=(
            "Research-grade dual-track Trading Intelligence System for Indian equities. "
            "Phase 10.2 hardened research workspace and paper trading platform: "
            "live trading disabled, no live broker connectivity."
        ),
        debug=resolved_settings.debug,
        docs_url="/docs" if expose_docs else None,
        redoc_url="/redoc" if expose_docs else None,
        openapi_url="/openapi.json" if expose_docs else None,
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings
    init_app_services(app.state, resolved_settings)

    if resolved_settings.app_env in ("staging", "production"):
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=resolved_settings.trusted_host_list,
        )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Accept", "Content-Type", "Authorization", "X-API-Key"],
    )

    @app.middleware("http")
    async def security_and_rate_limit_middleware(request: Request, call_next):
        if request.url.path != f"{resolved_settings.api_v1_prefix}/health":
            client_ip = request.client.host if request.client else "unknown"
            limiter = request.app.state.rate_limiter
            allowed, retry_after = limiter.check(f"{client_ip}:{request.url.path}")
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded. Retry later."},
                    headers={"Retry-After": str(retry_after)},
                )
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if request.url.path.startswith(resolved_settings.api_v1_prefix):
            response.headers["Cache-Control"] = "no-store"
        return response

    app.include_router(api_router, prefix=resolved_settings.api_v1_prefix)
    return app


app = create_app()
