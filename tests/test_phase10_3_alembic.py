"""Phase 10.3 real Alembic migration tests (fresh upgrade, existing DB preservation, downgrade)."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text


def _alembic_cfg(db_url: str) -> Config:
    root = Path(__file__).resolve().parent.parent
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def test_alembic_upgrade_head_fresh_and_downgrade(tmp_path: Path) -> None:
    db_url = f"sqlite:///{(tmp_path / 'alembic_fresh.sqlite').as_posix()}"
    cfg = _alembic_cfg(db_url)

    command.upgrade(cfg, "head")
    engine = create_engine(db_url, future=True)
    tables = set(inspect(engine).get_table_names())
    for required in (
        "users",
        "revoked_tokens",
        "paper_accounts",
        "paper_orders",
        "paper_fills",
        "paper_positions",
        "cash_ledger",
        "portfolio_snapshots",
        "governed_models",
        "governance_decisions",
        "audit_events",
        "research_experiments",
        "backtest_runs",
        "user_preferences",
        "alembic_version",
    ):
        assert required in tables

    # Downgrade removes only auxiliary revoked_tokens table (non-destructive)
    command.downgrade(cfg, "base")
    tables_after = set(inspect(engine).get_table_names())
    assert "revoked_tokens" not in tables_after
    assert "paper_accounts" in tables_after
    assert "cash_ledger" in tables_after


def test_alembic_upgrade_preserves_existing_records(tmp_path: Path) -> None:
    db_url = f"sqlite:///{(tmp_path / 'alembic_existing.sqlite').as_posix()}"
    engine = create_engine(db_url, future=True)
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE paper_accounts (account_id VARCHAR(64) PRIMARY KEY, name VARCHAR(128) NOT NULL)"
            )
        )
        conn.execute(text("INSERT INTO paper_accounts (account_id, name) VALUES ('pa_keep', 'Existing')"))

    command.upgrade(_alembic_cfg(db_url), "head")
    with engine.connect() as conn:
        row = conn.execute(text("SELECT name FROM paper_accounts WHERE account_id = 'pa_keep'")).fetchone()
    assert row is not None and row[0] == "Existing"
    cols = {c["name"] for c in inspect(engine).get_columns("paper_accounts")}
    assert "owner_id" in cols
