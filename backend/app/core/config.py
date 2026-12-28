"""Typed environment-based configuration management."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Trading Intelligence System"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    app_version: str = "0.1.0"
    debug: bool = True
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["text", "json"] = "text"

    # API Server
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Local Analytical Storage Paths
    data_dir: Path = Path("data")
    raw_data_dir: Path = Path("data/raw")
    processed_data_dir: Path = Path("data/processed")
    duckdb_path: Path = Path("data/warehouse/tis.duckdb")
    artifacts_dir: Path = Path("artifacts")

    # PostgreSQL Metadata Store (configured for Phase 1+; not connected in Phase 0)
    postgres_host: str = "localhost"
    postgres_port: int = Field(default=5432, ge=1, le=65535)
    postgres_db: str = "trading_intelligence"
    postgres_user: str = "tis_user"
    postgres_password: str = "change_me"
    database_url: str | None = None

    # Safety Guards (strictly enforced — research and paper trading only)
    live_trading_enabled: bool = False
    broker_adapter: Literal["none"] = "none"
    # Optional API key for mutating endpoints (leave unset in local dev/test)
    api_auth_key: str | None = None
    # Phase 10.2 Multi-user JWT auth settings (override AUTH_SECRET_KEY in production)
    auth_secret_key: str = "dev-only-insecure-secret-change-in-production"
    access_token_expire_minutes: int = Field(default=60, ge=5, le=1440)
    jwt_issuer: str = "trading-intelligence-system"
    jwt_audience: str = "tis-api"
    enforce_user_auth: bool = False
    rate_limit_per_minute: int = Field(default=120, ge=10, le=10000)
    rate_limit_fail_closed: bool = True
    # Phase 10.3 Infrastructure settings
    redis_url: str | None = None
    trusted_hosts: str = "localhost,127.0.0.1,testserver"
    db_pool_size: int = Field(default=10, ge=1, le=100)
    db_max_overflow: int = Field(default=20, ge=0, le=200)
    db_pool_timeout: int = Field(default=30, ge=1, le=120)

    @field_validator("database_url")
    @classmethod
    def normalize_postgres_url(cls, value: str | None) -> str | None:
        """Normalize Render postgres:// / postgresql:// URLs to psycopg v3 dialect."""
        if not value:
            return value
        trimmed = value.strip()
        if trimmed.startswith("postgres://"):
            return "postgresql+psycopg://" + trimmed[len("postgres://"):]
        if trimmed.startswith("postgresql://"):
            return "postgresql+psycopg://" + trimmed[len("postgresql://"):]
        return trimmed

    @field_validator("enforce_user_auth")
    @classmethod
    def require_auth_in_production(cls, value: bool, info) -> bool:
        if info.data.get("app_env") in ("staging", "production") and not value:
            raise ValueError("enforce_user_auth must be True in staging and production.")
        return value

    @field_validator("auth_secret_key")
    @classmethod
    def validate_secret_in_production(cls, value: str, info) -> str:
        if info.data.get("app_env") in ("staging", "production") and (
            not value or value == "dev-only-insecure-secret-change-in-production" or len(value) < 32
        ):
            raise ValueError(
                "Staging/production requires AUTH_SECRET_KEY >= 32 characters set via environment."
            )
        return value

    @field_validator("api_v1_prefix")
    @classmethod
    def validate_prefix(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized.startswith("/"):
            raise ValueError("api_v1_prefix must start with '/'")
        return normalized.rstrip("/") or "/api/v1"

    @field_validator("live_trading_enabled")
    @classmethod
    def disallow_live_trading(cls, value: bool) -> bool:
        if value:
            raise ValueError(
                "Live trading is disabled by architecture policy in Phase 0."
            )
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def trusted_host_list(self) -> list[str]:
        """Parse comma-separated trusted hostnames into a clean list."""
        return [
            host.strip()
            for host in self.trusted_hosts.split(",")
            if host.strip()
        ]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
