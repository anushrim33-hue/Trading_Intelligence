"""Phase 10.3 PostgreSQL driver & pooling verification (live server skipped when unavailable)."""

from __future__ import annotations

import os

import pytest

from app.shared.db.engine import create_app_engine


def test_psycopg_driver_is_installed_and_engine_pool_configured() -> None:
    import psycopg  # noqa: F401 — verify binary driver imports cleanly

    engine = create_app_engine(
        "postgresql+psycopg://user:pass@localhost:5432/nonexistent_db",
        pool_size=7,
        max_overflow=14,
        pool_timeout=15,
    )
    assert engine.dialect.name == "postgresql"
    assert engine.pool.size() == 7
    assert engine.pool._timeout == 15


@pytest.mark.skipif(
    not os.getenv("TEST_POSTGRES_URL"),
    reason="BLOCKED: No live PostgreSQL instance configured (set TEST_POSTGRES_URL to execute).",
)
def test_live_postgresql_round_trip() -> None:
    from sqlalchemy import text

    engine = create_app_engine(os.environ["TEST_POSTGRES_URL"])
    with engine.connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar() == 1
