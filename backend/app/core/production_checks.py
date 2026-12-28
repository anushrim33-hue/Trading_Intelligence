"""Production startup configuration validator (fails closed on unsafe deployment config)."""

from __future__ import annotations

from app.core.config import Settings


def validate_production_settings(settings: Settings) -> list[str]:
    """Return a list of configuration violations. Empty list means all checks passed."""
    errors: list[str] = []

    if settings.live_trading_enabled:
        errors.append("LIVE_TRADING_ENABLED must be False.")
    if settings.broker_adapter != "none":
        errors.append("BROKER_ADAPTER must be 'none'.")

    if settings.app_env not in ("staging", "production"):
        return errors

    is_prod = settings.app_env == "production"
    env_label = settings.app_env

    if settings.debug:
        errors.append(f"DEBUG must be False in {env_label}.")
    if not settings.enforce_user_auth:
        errors.append(f"ENFORCE_USER_AUTH must be True in {env_label}.")
    if (
        not settings.auth_secret_key
        or settings.auth_secret_key == "dev-only-insecure-secret-change-in-production"
        or len(settings.auth_secret_key) < 32
    ):
        errors.append(f"AUTH_SECRET_KEY must be >= 32 characters in {env_label}.")
    if not settings.database_url or not settings.database_url.startswith("postgresql"):
        errors.append(f"DATABASE_URL must point to PostgreSQL in {env_label}.")
    if is_prod and not settings.redis_url:
        errors.append("REDIS_URL must be configured for shared rate limiting in production.")
    if is_prod and not settings.rate_limit_fail_closed:
        errors.append("RATE_LIMIT_FAIL_CLOSED should be True in production.")
    if "*" in settings.cors_origin_list or not settings.cors_origin_list:
        errors.append(f"CORS_ORIGINS must be an explicit non-wildcard allowlist in {env_label}.")
    if not settings.trusted_hosts.strip() or settings.trusted_hosts.strip() == "*":
        errors.append(f"TRUSTED_HOSTS must be configured explicitly in {env_label}.")
    if settings.postgres_password == "change_me":
        errors.append("POSTGRES_PASSWORD must not use the default 'change_me' placeholder.")
    return errors


def assert_production_settings(settings: Settings) -> None:
    """Raise ``RuntimeError`` when production validation detects any unsafe setting."""
    violations = validate_production_settings(settings)
    if violations:
        raise RuntimeError(
            "Production configuration validation failed: " + "; ".join(violations)
        )
