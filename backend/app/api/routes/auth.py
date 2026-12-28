"""Authentication routes: register (bootstrap/admin), login, logout, and current user."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.api.deps import get_auth_service
from app.core.security import require_roles, require_user
from app.shared.auth import AuthService, TokenPayload, UserRole

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterUserRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.PAPER_TRADER


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


@router.post("/register", status_code=status.HTTP_201_CREATED, summary="Register a user (first user or ADMIN)")
def register_user(
    payload: RegisterUserRequest,
    auth: AuthService = Depends(get_auth_service),
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> dict:
    # Allow first-user bootstrap as ADMIN; thereafter only ADMIN may create additional users
    caller: TokenPayload | None = None
    if authorization and authorization.lower().startswith("bearer "):
        try:
            caller = auth.verify_token(authorization.split(" ", 1)[1].strip())
        except PermissionError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=str(exc),
            ) from exc
    existing = auth.list_users()
    role = payload.role
    if not existing:
        role = UserRole.ADMIN
    elif caller is None or caller.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ADMIN users may register additional users.",
        )
    try:
        user = auth.create_user(
            username=payload.username,
            email=payload.email,
            password=payload.password,
            role=role,
            actor=caller.user_id if caller else "bootstrap",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"user": user.model_dump(mode="json")}


@router.post("/login", summary="Authenticate user and issue HS256 JWT access token")
def login(
    payload: LoginRequest,
    auth: AuthService = Depends(get_auth_service),
) -> dict:
    try:
        user, token, exp = auth.authenticate(payload.username, payload.password)
    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": exp.isoformat(),
        "user": user.model_dump(mode="json"),
    }


@router.post("/logout", summary="Revoke current Bearer JWT access token")
def logout(
    authorization: str | None = Header(default=None, alias="Authorization"),
    auth: AuthService = Depends(get_auth_service),
) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token.")
    token = authorization.split(" ", 1)[1].strip()
    try:
        auth.revoke_token(token)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    return {"status": "logged_out"}


@router.get("/me", summary="Return authenticated user profile (no password hash)")
def get_me(user: TokenPayload = Depends(require_user)) -> dict:
    return {
        "user_id": user.user_id,
        "username": user.username,
        "role": user.role.value,
        "token_expires_at": user.exp.isoformat(),
    }


@router.get(
    "/users",
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
    summary="List all platform users (ADMIN only)",
)
def list_users(auth: AuthService = Depends(get_auth_service)) -> dict:
    return {"users": [u.model_dump(mode="json") for u in auth.list_users()]}
