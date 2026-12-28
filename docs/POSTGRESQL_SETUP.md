# PostgreSQL Setup
1. Start local PostgreSQL via `docker compose -f docker-compose.postgres.yml up -d` (requires `POSTGRES_PASSWORD` in `.env` or environment).
2. Set `DATABASE_URL=postgresql+psycopg://tis_user:<password>@127.0.0.1:5432/trading_intelligence`.
3. Run `alembic upgrade head`.
4. To execute the live integration test: set `TEST_POSTGRES_URL` and run `pytest tests/test_phase10_3_postgres.py`.
- **Current Environment Status:** `psycopg[binary]` is installed and pooling config is unit-tested; **no live PostgreSQL server or Docker daemon is available here**, so live PostgreSQL round-trip testing is **NOT RUN / BLOCKED**.
