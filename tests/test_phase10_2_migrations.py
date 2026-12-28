"""Phase 10.2 versioned migration tests (SQLite verified; PostgreSQL unverified)."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, inspect

from app.shared.db.migrations import (
    MIGRATIONS,
    get_applied_migrations,
    run_downgrade_last,
    run_upgrades,
)


def test_migrations_upgrade_idempotent_and_downgrade(tmp_path: Path) -> None:
    db_url = f"sqlite:///{(tmp_path / 'mig.sqlite').as_posix()}"

    first = run_upgrades(db_url)
    assert first == [m.version for m in MIGRATIONS]

    # Second run is idempotent no-op
    assert run_upgrades(db_url) == []
    assert get_applied_migrations(db_url) == [m.version for m in MIGRATIONS]

    insp = inspect(create_engine(db_url, future=True))
    tables = set(insp.get_table_names())
    for required in ("users", "revoked_tokens", "governed_models", "paper_accounts", "paper_orders", "schema_migrations"):
        assert required in tables

    acct_cols = {c["name"] for c in insp.get_columns("paper_accounts")}
    assert "owner_id" in acct_cols
    order_cols = {c["name"] for c in insp.get_columns("paper_orders")}
    assert "client_order_id" in order_cols
    assert "payload_hash" in order_cols

    dropped = run_downgrade_last(db_url)
    assert dropped == MIGRATIONS[-1].version
    assert len(get_applied_migrations(db_url)) == len(MIGRATIONS) - 1
