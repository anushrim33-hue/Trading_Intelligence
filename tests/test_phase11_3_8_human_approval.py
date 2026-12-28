"""Phase 11.3.8 controlled human approval & historical universe reconstruction tests (SYNTHETIC)."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from app.shared.security_master.evidence_ingestion import (
    EvidenceReviewStatus,
    UniverseEvidencePipeline,
)
from app.shared.security_master.historical_universe import MembershipChangeType


def _setup_pipeline(tmp_path: Path) -> tuple[UniverseEvidencePipeline, Path]:
    archive = tmp_path / "archive"
    pipe = UniverseEvidencePipeline(archive)
    d1 = tmp_path / "pr1.txt"
    d1.write_text("SYNTHETIC OFFICIAL PRESS RELEASE", encoding="utf-8")
    pipe.register_source_document(
        source_id="SRC_SYN_1",
        source_file=d1,
        publisher="NSE Indices Limited",
        document_title="Synthetic Review",
        original_url="https://example.invalid/pr1",
        publication_date=date(2026, 2, 23),
        retrieval_date=datetime(2026, 2, 24, tzinfo=timezone.utc),
        document_type="press_release_pdf",
    )
    return pipe, d1


def test_human_approval_rejection_pending_and_append_only_history(tmp_path: Path) -> None:
    pipe, src = _setup_pipeline(tmp_path)
    original_bytes = src.read_bytes()

    ev_add = pipe.submit_extracted_event(
        source_id="SRC_SYN_1",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.ADDITION,
        symbol="SYNADD",
        isin="INE999A01001",
        effective_date=date(2026, 3, 30),
    )
    ev_rem = pipe.submit_extracted_event(
        source_id="SRC_SYN_1",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.REMOVAL,
        symbol="SYNADD",
        isin="INE999A01001",
        effective_date=date(2026, 9, 30),
    )
    ev_rej = pipe.submit_extracted_event(
        source_id="SRC_SYN_1",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.ADDITION,
        symbol="SYNREJ",
        isin="INE999A01002",
        effective_date=date(2026, 3, 30),
    )

    # Unauthorized / missing reviewer / missing rationale blocked
    for bad_rev in ("", "auto", "system", "model", "script", "bot"):
        with pytest.raises(PermissionError):
            pipe.review_event(ev_add.event_id, EvidenceReviewStatus.VERIFIED, reviewer=bad_rev, rationale="Valid")
    with pytest.raises(ValueError, match="rationale"):
        pipe.review_event(ev_add.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Alice", rationale="  ")

    # REMAIN_PENDING logged cleanly
    p = pipe.review_event(
        ev_add.event_id,
        EvidenceReviewStatus.REMAIN_PENDING,
        reviewer="Alice",
        rationale="Awaiting secondary check",
    )
    assert p.review_status == EvidenceReviewStatus.REMAIN_PENDING

    # Explicit approval & duplicate prevention
    v = pipe.review_event(
        ev_add.event_id,
        EvidenceReviewStatus.VERIFIED,
        reviewer="Alice",
        rationale="Confirmed against PDF and bhavcopy",
        approval_reference="APR-001",
    )
    assert v.review_status == EvidenceReviewStatus.VERIFIED
    with pytest.raises(ValueError, match="Duplicate approval"):
        pipe.review_event(ev_add.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Bob", rationale="Second")

    # Rejection blocks subsequent direct VERIFIED transition
    pipe.review_event(ev_rej.event_id, EvidenceReviewStatus.REJECTED, reviewer="Alice", rationale="Incorrect entry")
    with pytest.raises(ValueError, match="REJECTED"):
        pipe.review_event(ev_rej.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Bob", rationale="Override")

    # Approve removal -> verify half-open interval & PIT lookup & reproducibility
    pipe.review_event(ev_rem.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Alice", rationale="Confirmed removal")
    reg1 = pipe.build_verified_universe_registry("NIFTY 500")
    reg2 = pipe.build_verified_universe_registry("NIFTY 500")
    assert reg1.records == reg2.records
    assert reg1.get_members("NIFTY 500", date(2026, 6, 1)) == ["INE999A01001"]
    assert reg1.get_members("NIFTY 500", date(2026, 9, 30)) == []
    assert "INE999A01002" not in reg1.get_members("NIFTY 500", date(2026, 6, 1))

    # Append-only review history preserved (4 valid transitions logged)
    assert len(pipe.review_history) == 4
    # Original evidence file untouched
    assert src.read_bytes() == original_bytes
