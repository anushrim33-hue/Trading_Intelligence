# Production Deployment Guide
Required environment variables when `APP_ENV=production`:
- `DEBUG=false`
- `ENFORCE_USER_AUTH=true`
- `AUTH_SECRET_KEY` (>= 32 random characters)
- `DATABASE_URL` (`postgresql+psycopg://...`)
- `REDIS_URL` (`redis://...`)
- `RATE_LIMIT_FAIL_CLOSED=true`
- `CORS_ORIGINS` (explicit non-wildcard origins)
- `TRUSTED_HOSTS` (explicit hostnames)
- `POSTGRES_PASSWORD` (not `change_me`)
- `LIVE_TRADING_ENABLED=false`, `BROKER_ADAPTER=none` (permanently enforced)

Verify readiness after startup via `GET /api/v1/health/ready` (`200 ready` vs `503 degraded`).
