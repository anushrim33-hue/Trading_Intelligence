"""Phase 11.8.13 test: Alembic 0003 creates ai_evidence_recommendation non-destructively."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

ROOT = Path(__file__).resolve().parents[1]


def test_alembic_0003_creates_ai_recommendation_table(tmp_path: Path):
    db_url = f"sqlite:///{(tmp_path / 'ai_mig.sqlite').as_posix()}"
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "backend" / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    command.upgrade(cfg, "head")
    command.upgrade(cfg, "head")
    eng = create_engine(db_url)
    try:
        tables = set(inspect(eng).get_table_names())
        assert "ai_evidence_recommendation" in tables
        assert "membership_review_event_state" in tables
        assert "membership_review_decision" in tables
        assert "membership_review_audit" in tables
    finally:
        eng.dispose()
