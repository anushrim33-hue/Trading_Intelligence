"""Phase 11.10 Part A — Alembic 0004, CA queue & evidence acquisition tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.shared.db.ca_evidence_repo import (
    CAEvidenceRepository,
    EvidenceClassification,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
AUDIT_JSON = REPO_ROOT / "data" / "manifests" / "phase_11_8_16_isin_transitions_audit.json"


def _alembic_cfg(db_url: str) -> Config:
    cfg = Config(str(REPO_ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(REPO_ROOT / "backend" / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def test_alembic_0004_upgrade_and_reversible_downgrade(tmp_path: Path) -> None:
    db_file = tmp_path / "test_mig_0004.sqlite"
    url = f"sqlite:///{db_file.as_posix()}"
    cfg = _alembic_cfg(url)

    command.upgrade(cfg, "0004_phase11_10_ca_queue")
    engine = create_engine(url, future=True)
    tables = set(inspect(engine).get_table_names())
    assert "ca_investigation_queue" in tables
    assert "evidence_acquisition_record" in tables
    engine.dispose()

    # Reversible downgrade back to 0003 removes ONLY the two new tables
    command.downgrade(cfg, "0003_phase11_8_13_ai_review")
    engine2 = create_engine(url, future=True)
    tables_after = set(inspect(engine2).get_table_names())
    assert "ca_investigation_queue" not in tables_after
    assert "evidence_acquisition_record" not in tables_after
    assert "ai_evidence_recommendation" in tables_after
    engine2.dispose()


def test_ca_queue_idempotent_seeding_41_transition_pairs(tmp_path: Path) -> None:
    url = f"sqlite:///{(tmp_path / 'ca_q.sqlite').as_posix()}"
    repo = CAEvidenceRepository(url)

    r1 = repo.seed_transition_pairs_from_audit_json(AUDIT_JSON)
    assert r1["inserted"] == 41
    assert r1["skipped_existing"] == 0

    # Re-run must be resumable / idempotent
    r2 = repo.seed_transition_pairs_from_audit_json(AUDIT_JSON)
    assert r2["inserted"] == 0
    assert r2["skipped_existing"] == 41

    items = repo.list_queue(limit=100)
    assert len(items) == 41
    assert all(i["status"] == "INSUFFICIENT_EVIDENCE" for i in items)
    assert all(i["priority_tier"] == "TIER_1_CRITICAL" for i in items)
    repo.engine.dispose()


def test_evidence_registration_duplicate_hash_and_conflict_detection(tmp_path: Path) -> None:
    url = f"sqlite:///{(tmp_path / 'ev.sqlite').as_posix()}"
    repo = CAEvidenceRepository(url)

    rec1 = repo.register_evidence(
        transition_id="TR_001_JSWSTEEL",
        isin="INE019A01020",
        authority_tier="NSE_CIRCULAR",
        source_institution="NSE",
        source_url="https://www.nseindia.com/circular-1.pdf",
        file_name="circ1.pdf",
        relative_path="data/raw/nse/corporate_actions/circ1.pdf",
        file_size_bytes=12345,
        sha256="a" * 64,
        is_primary=True,
        retrieval_date="2026-12-28",
        classification=EvidenceClassification.SECONDARY_REFERENCE_ONLY,
    )
    assert rec1["verification_status"] == "DOWNLOADED_PENDING_REVIEW"

    # Duplicate (file_name, sha256) rejected
    with pytest.raises(ValueError, match="Duplicate"):
        repo.register_evidence(
            transition_id="TR_001_JSWSTEEL",
            isin="INE019A01020",
            authority_tier="NSE_CIRCULAR",
            source_institution="NSE",
            source_url="https://www.nseindia.com/circular-1.pdf",
            file_name="circ1.pdf",
            relative_path="data/raw/nse/corporate_actions/circ1.pdf",
            file_size_bytes=12345,
            sha256="a" * 64,
            is_primary=True,
            retrieval_date="2026-12-28",
        )

    # Non-primary document cannot be VERIFIED_PRIMARY_EVIDENCE
    with pytest.raises(ValueError, match="Non-primary"):
        repo.register_evidence(
            transition_id="TR_002_NAVINFLUOR",
            isin="INE048G01018",
            authority_tier="OTHER",
            source_institution="Blog",
            source_url="https://example.com/post",
            file_name="blog.html",
            relative_path="tmp/blog.html",
            file_size_bytes=1000,
            sha256="b" * 64,
            is_primary=False,
            retrieval_date="2026-12-28",
            classification=EvidenceClassification.VERIFIED_PRIMARY_EVIDENCE,
        )

    # Distinct SHA-256 on same transition triggers CONFLICTING_EVIDENCE
    rec2 = repo.register_evidence(
        transition_id="TR_001_JSWSTEEL",
        isin="INE019A01020",
        authority_tier="COMPANY_ANNOUNCEMENT",
        source_institution="Issuer",
        source_url="https://www.bseindia.com/circ2.pdf",
        file_name="circ2.pdf",
        relative_path="data/raw/nse/corporate_actions/circ2.pdf",
        file_size_bytes=54321,
        sha256="c" * 64,
        is_primary=True,
        retrieval_date="2026-12-28",
    )
    assert rec2["classification"] == "CONFLICTING_EVIDENCE"
    assert rec2["conflict_group_id"] == "CONFLICT_TR_001_JSWSTEEL"
    repo.engine.dispose()
