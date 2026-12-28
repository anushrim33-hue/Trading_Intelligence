# Database Migrations

- **Status:** Versioned SQLAlchemy migration runner implemented in `backend/app/shared/db/migrations.py` tracked via `schema_migrations`.
- **Environment Limitation:** `alembic` and `psycopg`/`psycopg2` are **NOT installed** in this environment.
  - SQLite upgrades and downgrades are **verified** by `tests/test_phase10_2_migrations.py`.
  - PostgreSQL execution remains **UNVERIFIED** until tested against a live PostgreSQL instance.
- **Registered Migrations:**
  - `0001_initial_phase10_2_schema` — Creates Phase 0–10.2 tables including `users`, `revoked_tokens`, `governed_models`, `schema_migrations`.
  - `0002_ownership_and_idempotency_columns` — Ensures `owner_id` on `paper_accounts` and `client_order_id`/`payload_hash` on `paper_orders`.
