"""API security helpers: opt-in API key, JWT user authentication, and RBAC guards."""

from __future__ import annotations

import hmac
from typing import Callable

from fastapi import Depends, Header, HTTPException, Request, status

from app.core.config import Settings
from app.shared.auth import AuthService, TokenPayload, UserRole


def verify_api_key(
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    """Enforce ``X-API-Key`` when ``settings.api_auth_key`` is configured."""
    settings: Settings = request.app.state.settings
    expected = settings.api_auth_key
    if not expected:
        return
    if not x_api_key or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header.",
        )


def get_optional_user(
    request: Request,
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> TokenPayload | None:
    """Decode Bearer JWT if supplied; enforce presence when ``enforce_user_auth=True``."""
    settings: Settings = request.app.state.settings
    auth_service: AuthService = request.app.state.auth_service

    if not authorization:
        if settings.enforce_user_auth:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required (missing Bearer token).",
            )
        return None

    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header must use Bearer scheme.",
        )
    try:
        return auth_service.verify_token(parts[1].strip())
    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc


def require_user(
    user: TokenPayload | None = Depends(get_optional_user),
) -> TokenPayload:
    """Always require an authenticated user regardless of ``enforce_user_auth``."""
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    return user


def require_roles(*allowed_roles: UserRole) -> Callable:
    """Enforce RBAC roles when user auth is active (or when a user token is supplied)."""

    def _checker(
        request: Request,
        user: TokenPayload | None = Depends(get_optional_user),
    ) -> TokenPayload | None:
        settings: Settings = request.app.state.settings
        if user is None:
            if settings.enforce_user_auth:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required.",
                )
            return None
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role.value}' is not authorized for this action.",
            )
        return user

    return _checker
