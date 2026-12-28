"""Multi-user authentication and RBAC service using bcrypt and PyJWT (HS256)."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone
from enum import StrEnum

import bcrypt
import jwt
from pydantic import BaseModel
from sqlalchemy import Engine, create_engine, event, select
from sqlalchemy.orm import sessionmaker

from app.shared.db.models import Base
from app.shared.db.paper_models import AuditEventORM, RevokedTokenORM, UserORM


class UserRole(StrEnum):
    ADMIN = "ADMIN"
    RESEARCHER = "RESEARCHER"
    PAPER_TRADER = "PAPER_TRADER"
    READ_ONLY = "READ_ONLY"


class UserPublicView(BaseModel):
    """Public user projection — never exposes password_hash."""

    user_id: str
    username: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime


class TokenPayload(BaseModel):
    user_id: str
    username: str
    role: UserRole
    jti: str
    exp: datetime


def hash_password(plain_password: str) -> str:
    if len(plain_password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _enable_sqlite_fk(engine: Engine) -> None:
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def _set_pragma(dbapi_conn, _conn_record) -> None:
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()


class AuthService:
    """Handles user registration, bcrypt authentication, JWT issuance, and revocation."""

    def __init__(
        self,
        database_url: str,
        *,
        secret_key: str,
        token_expire_minutes: int = 60,
        issuer: str = "trading-intelligence-system",
        audience: str = "tis-api",
    ) -> None:
        self.engine: Engine = create_engine(database_url, future=True)
        _enable_sqlite_fk(self.engine)
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.secret_key = secret_key
        self.token_expire_minutes = token_expire_minutes
        self.issuer = issuer
        self.audience = audience
        Base.metadata.create_all(self.engine)

    def create_user(
        self,
        *,
        username: str,
        email: str,
        password: str,
        role: UserRole = UserRole.READ_ONLY,
        actor: str = "system",
    ) -> UserPublicView:
        clean_user = username.strip().lower()
        clean_email = email.strip().lower()
        if len(clean_user) < 3:
            raise ValueError("Username must be at least 3 characters.")
        if "@" not in clean_email:
            raise ValueError("Invalid email address.")
        pw_hash = hash_password(password)
        now = _now()
        user_id = f"usr_{uuid.uuid4().hex[:10]}"

        with self._session_factory() as session:
            existing = session.scalar(
                select(UserORM).where(
                    (UserORM.username == clean_user) | (UserORM.email == clean_email)
                )
            )
            if existing is not None:
                raise ValueError("Username or email already registered.")
            row = UserORM(
                user_id=user_id,
                username=clean_user,
                email=clean_email,
                password_hash=pw_hash,
                role=role.value,
                is_active=True,
                created_at=now,
            )
            session.add(row)
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="auth",
                    action="USER_CREATED",
                    actor=actor,
                    entity_type="user",
                    entity_id=user_id,
                    details_json=json.dumps({"username": clean_user, "role": role.value}),
                    created_at=now,
                )
            )
            session.commit()
            return UserPublicView(
                user_id=row.user_id,
                username=row.username,
                email=row.email,
                role=UserRole(row.role),
                is_active=row.is_active,
                created_at=row.created_at,
            )

    def authenticate(self, username: str, password: str) -> tuple[UserPublicView, str, datetime]:
        clean_user = username.strip().lower()
        with self._session_factory() as session:
            row = session.scalar(select(UserORM).where(UserORM.username == clean_user))
            if row is None or not row.is_active or not verify_password(password, row.password_hash):
                raise PermissionError("Invalid credentials.")
            now = _now()
            exp = now + timedelta(minutes=self.token_expire_minutes)
            jti = uuid.uuid4().hex
            token = jwt.encode(
                {
                    "sub": row.user_id,
                    "username": row.username,
                    "role": row.role,
                    "jti": jti,
                    "iss": self.issuer,
                    "aud": self.audience,
                    "iat": int(now.timestamp()),
                    "exp": int(exp.timestamp()),
                },
                self.secret_key,
                algorithm="HS256",
            )
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="auth",
                    action="USER_LOGIN",
                    actor=row.user_id,
                    entity_type="user",
                    entity_id=row.user_id,
                    details_json=json.dumps({"username": row.username, "jti": jti}),
                    created_at=now,
                )
            )
            session.commit()
            return (
                UserPublicView(
                    user_id=row.user_id,
                    username=row.username,
                    email=row.email,
                    role=UserRole(row.role),
                    is_active=row.is_active,
                    created_at=row.created_at,
                ),
                token,
                exp,
            )

    def verify_token(self, token: str) -> TokenPayload:
        try:
            decoded = jwt.decode(
                token,
                self.secret_key,
                algorithms=["HS256"],
                issuer=self.issuer,
                audience=self.audience,
                options={"require": ["sub", "jti", "exp", "iat", "iss", "aud"]},
            )
        except jwt.ExpiredSignatureError as exc:
            raise PermissionError("Access token has expired.") from exc
        except jwt.InvalidTokenError as exc:
            raise PermissionError("Invalid access token.") from exc

        jti = str(decoded.get("jti", ""))
        user_id = str(decoded.get("sub", ""))
        if not jti or not user_id:
            raise PermissionError("Malformed token payload.")

        with self._session_factory() as session:
            if session.get(RevokedTokenORM, jti) is not None:
                raise PermissionError("Access token has been revoked.")
            user = session.get(UserORM, user_id)
            if user is None or not user.is_active:
                raise PermissionError("User account is inactive or missing.")
            return TokenPayload(
                user_id=user.user_id,
                username=user.username,
                role=UserRole(user.role),
                jti=jti,
                exp=datetime.fromtimestamp(int(decoded["exp"]), tz=timezone.utc),
            )

    def revoke_token(self, token: str) -> None:
        payload = self.verify_token(token)
        now = _now()
        with self._session_factory() as session:
            if session.get(RevokedTokenORM, payload.jti) is None:
                session.add(
                    RevokedTokenORM(
                        jti=payload.jti,
                        expires_at=payload.exp,
                        revoked_at=now,
                    )
                )
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="auth",
                    action="USER_LOGOUT",
                    actor=payload.user_id,
                    entity_type="user",
                    entity_id=payload.user_id,
                    details_json=json.dumps({"jti": payload.jti}),
                    created_at=now,
                )
            )
            session.commit()

    def list_users(self) -> list[UserPublicView]:
        with self._session_factory() as session:
            rows = session.scalars(select(UserORM).order_by(UserORM.created_at.desc())).all()
            return [
                UserPublicView(
                    user_id=r.user_id,
                    username=r.username,
                    email=r.email,
                    role=UserRole(r.role),
                    is_active=r.is_active,
                    created_at=r.created_at,
                )
                for r in rows
            ]
