# Phase 10.3 — Implementation Plan

**Project:** Trading Intelligence System  
**Scope:** Real Alembic migrations, PostgreSQL integration & pooling, Redis shared rate limiting, JWT iss/aud hardening, production config validation, backup/recovery, operational health checks.

## Infrastructure Availability (Verified Pre-Implementation)
- `docker`: **MISSING** (Docker Compose files created for deployment; live container tests marked **NOT RUN / BLOCKED**).
- `psql` / `pg_dump`: **MISSING** (backup/restore scripts & SQLite disposable-DB tests implemented; live PostgreSQL backup/restore marked **NOT RUN / BLOCKED**).
- `redis-server`: **MISSING** (Redis client + atomic Lua/pipeline sliding-window limiter implemented; live Redis tests marked **NOT RUN / BLOCKED**; unit tests use mock Redis + dev fallback).
- `alembic`, `psycopg[binary]`, `redis`: Installing via `pip` so Alembic migrations, PostgreSQL driver pooling config, and Redis client code are real and verifiable.

## Migration Risks
- Existing SQLite databases created by Phase 10.2 use `schema_migrations` (`0001`, `0002`).
- Baseline Alembic migration checks `inspector.has_table(...)` before creating tables so existing records are never destroyed or blindly dropped/recreated.
- Downgrade is documented as non-destructive by default for core ledger/audit tables.
