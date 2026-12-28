"""Phase 11.8.7 tests: formal Alembic migration 0002 + authenticated end-to-end review API."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.shared.db.membership_review_repo import MembershipReviewRepository
from app.shared.security_master.human_review_queue import ReviewDecisionAction

ROOT = Path(__file__).resolve().parents[1]


def _alembic_cfg(db_url: str) -> Config:
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "backend" / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def test_alembic_0002_creates_all_three_review_tables_and_is_idempotent(tmp_path: Path):
    db_url = f"sqlite:///{(tmp_path / 'mig_test.sqlite').as_posix()}"
    cfg = _alembic_cfg(db_url)
    command.upgrade(cfg, "head")
    # Repeated upgrade must be idempotent
    command.upgrade(cfg, "head")

    eng = create_engine(db_url)
    tables = set(inspect(eng).get_table_names())
    assert "membership_review_event_state" in tables
    assert "membership_review_decision" in tables
    assert "membership_review_audit" in tables

    # Downgrade must NOT delete persisted review decisions
    repo = MembershipReviewRepository(db_url)
    repo.submit_decision(
        event_id="SYNTH_PRESERVE_1",
        action=ReviewDecisionAction.REQUEST_MORE_EVIDENCE,
        reviewer_user_id="alice.human",
        reviewer_role="researcher",
        reason="Need page ref",
    )
    command.downgrade(cfg, "0001_baseline_phase10_3")
    assert len(repo.get_history("SYNTH_PRESERVE_1")) == 1
    assert len(repo.get_audit_log("SYNTH_PRESERVE_1")) == 1
