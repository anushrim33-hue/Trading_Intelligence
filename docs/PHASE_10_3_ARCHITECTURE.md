# Phase 10.3 — Architecture
- **Alembic Migrations:** `alembic.ini`, `backend/alembic/env.py`, `backend/alembic/versions/0001_baseline_phase10_3.py` (non-destructive baseline preserving existing data).
- **PostgreSQL Driver & Pooling:** `psycopg[binary]` installed; centralized factory in `backend/app/shared/db/engine.py`; compose file `docker-compose.postgres.yml`.
- **Redis Rate Limiting:** `redis` package installed; `RedisRateLimiter` in `backend/app/core/rate_limit.py` with atomic pipeline, `Retry-After`, and configurable `fail_closed`; compose file `docker-compose.redis.yml`.
- **JWT Hardening:** Strict `HS256` algorithm lock plus `iss`, `aud`, `iat`, `exp`, `jti`, `sub` validation in `backend/app/shared/auth.py`.
- **Production Config Guard:** `backend/app/core/production_checks.py` fails closed on unsafe production settings.
- **Backup & Recovery:** `backend/app/core/backup.py` (verified SQLite native backup + SHA-256; parameterized `pg_dump` / `pg_restore` builders).
- **Observability:** `/api/v1/health/live` and `/api/v1/health/ready` in `backend/app/api/routes/health.py` (no secrets leaked).
