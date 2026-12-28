# Alembic Migration Guide
- Config: `alembic.ini` (`script_location = backend/alembic`).
- Override URL without committing secrets: set `DATABASE_URL` env variable.
- Upgrade: `alembic upgrade head`
- Status: `alembic current`
- Offline SQL: `alembic upgrade head --sql`
- Downgrade note: `0001_baseline_phase10_3` intentionally drops only `revoked_tokens` on downgrade to protect historical paper accounts, ledgers, governance, and audit logs.
