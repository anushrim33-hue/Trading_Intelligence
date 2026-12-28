"""Phase 11.3.3 evidence ingestion pipeline tests (SYNTHETIC FIXTURES ONLY)."""

from __future__ import annotations

import hashlib
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from app.shared.security_master.evidence_ingestion import (
    EvidenceReviewStatus,
    UniverseEvidencePipeline,
)
from app.shared.security_master.historical_universe import MembershipChangeType


def _write_doc(path: Path, text: str) -> str:
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_checksum_duplicates_and_immutability(tmp_path: Path) -> None:
    pipe = UniverseEvidencePipeline(tmp_path / "archive")
    doc_file = tmp_path / "circular_1.txt"
    good_sha = _write_doc(doc_file, "SYNTHETIC NSE INDICES CIRCULAR 1")

    with pytest.raises(ValueError, match="checksum mismatch"):
        pipe.register_source_document(
            source_id="SRC_BAD",
            source_file=doc_file,
            publisher="NSE Indices Limited",
            document_title="Synthetic Circular",
            original_url="https://example.invalid/c1",
            publication_date=date(2025, 1, 1),
            retrieval_date=datetime(2025, 1, 2, tzinfo=timezone.utc),
            document_type="press_release",
            expected_sha256="deadbeef",
        )

    rec = pipe.register_source_document(
        source_id="SRC_01",
        source_file=doc_file,
        publisher="NSE Indices Limited",
        document_title="Synthetic Circular 1",
        original_url="https://example.invalid/c1",
        publication_date=date(2025, 1, 1),
        retrieval_date=datetime(2025, 1, 2, tzinfo=timezone.utc),
        document_type="press_release",
        expected_sha256=good_sha,
    )
    assert Path(rec.raw_archive_path).exists()

    # Duplicate source_id rejected
    with pytest.raises(ValueError, match="Duplicate source_id"):
        pipe.register_source_document(
            source_id="SRC_01",
            source_file=doc_file,
            publisher="NSE Indices Limited",
            document_title="Dup ID",
            original_url="https://example.invalid/c1",
            publication_date=date(2025, 1, 1),
            retrieval_date=datetime(2025, 1, 2, tzinfo=timezone.utc),
            document_type="press_release",
        )

    # Duplicate content SHA-256 rejected
    with pytest.raises(ValueError, match="Duplicate document content"):
        pipe.register_source_document(
            source_id="SRC_02",
            source_file=doc_file,
            publisher="NSE Indices Limited",
            document_title="Dup Hash",
            original_url="https://example.invalid/c1_copy",
            publication_date=date(2025, 1, 1),
            retrieval_date=datetime(2025, 1, 2, tzinfo=timezone.utc),
            document_type="press_release",
        )


def test_missing_isin_invalid_date_conflict_and_manual_review_workflow(tmp_path: Path) -> None:
    pipe = UniverseEvidencePipeline(tmp_path / "archive")
    d1 = tmp_path / "doc1.txt"
    d2 = tmp_path / "doc2.txt"
    _write_doc(d1, "SYNTHETIC DOC 1")
    _write_doc(d2, "SYNTHETIC DOC 2")

    pipe.register_source_document(
        source_id="S1",
        source_file=d1,
        publisher="NSE Indices Limited",
        document_title="Doc 1",
        original_url="https://example.invalid/d1",
        publication_date=date(2025, 3, 1),
        retrieval_date=datetime(2025, 3, 1, tzinfo=timezone.utc),
        document_type="press_release",
    )
    pipe.register_source_document(
        source_id="S2",
        source_file=d2,
        publisher="NSE Indices Limited",
        document_title="Doc 2",
        original_url="https://example.invalid/d2",
        publication_date=date(2025, 3, 2),
        retrieval_date=datetime(2025, 3, 2, tzinfo=timezone.utc),
        document_type="press_release",
    )

    # Missing ISIN quarantined and cannot be verified
    miss_isin = pipe.submit_extracted_event(
        source_id="S1",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.ADDITION,
        symbol="MYSTERY",
        isin=None,
        effective_date=date(2025, 3, 31),
    )
    assert miss_isin.quarantine_reason is not None
    with pytest.raises(ValueError, match="quarantined"):
        pipe.review_event(miss_isin.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Lead", rationale="Try verify")

    # Invalid effective date (precedes publication date) quarantined
    bad_dt = pipe.submit_extracted_event(
        source_id="S1",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.ADDITION,
        symbol="EARLYCO",
        isin="INE000A01088",
        effective_date=date(2025, 1, 1),
    )
    assert "INVALID_EFFECTIVE_DATE" in (bad_dt.quarantine_reason or "")

    # Conflicting events detected & blocked from verification
    ev_a = pipe.submit_extracted_event(
        source_id="S1",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.ADDITION,
        symbol="CONFCO",
        isin="INE000A01055",
        effective_date=date(2025, 3, 31),
    )
    ev_b = pipe.submit_extracted_event(
        source_id="S2",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.REMOVAL,
        symbol="CONFCO",
        isin="INE000A01055",
        effective_date=date(2025, 3, 31),
    )
    assert ev_b.review_status == EvidenceReviewStatus.CONFLICTED
    assert len(pipe.conflicts) == 1
    with pytest.raises(ValueError, match="conflicted"):
        pipe.review_event(ev_a.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Lead", rationale="Force")

    # Verified addition + removal connects cleanly into HistoricalUniverseRegistry
    add_ev = pipe.submit_extracted_event(
        source_id="S1",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.ADDITION,
        symbol="GOODCO",
        isin="INE000A01001",
        effective_date=date(2025, 3, 31),
    )
    rem_ev = pipe.submit_extracted_event(
        source_id="S2",
        index_name="NIFTY 500",
        change_type=MembershipChangeType.REMOVAL,
        symbol="GOODCO",
        isin="INE000A01001",
        effective_date=date(2025, 9, 30),
    )
    assert add_ev.review_status == EvidenceReviewStatus.PENDING_REVIEW

    # Auto reviewer blocked
    with pytest.raises(PermissionError, match="human reviewer"):
        pipe.review_event(add_ev.event_id, EvidenceReviewStatus.VERIFIED, reviewer="auto", rationale="No")

    pipe.review_event(add_ev.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Lead Researcher", rationale="Matches PDF")
    pipe.review_event(rem_ev.event_id, EvidenceReviewStatus.VERIFIED, reviewer="Lead Researcher", rationale="Matches PDF")

    reg = pipe.build_verified_universe_registry("NIFTY 500")
    assert reg.get_members("NIFTY 500", date(2025, 6, 1)) == ["INE000A01001"]
    assert reg.get_members("NIFTY 500", date(2025, 9, 30)) == []

    report = pipe.coverage_report()
    assert report["documents_registered"] == 2
    assert report["quarantined_events"] == 2
    assert report["conflict_records"] == 1
    assert report["events_by_status"]["VERIFIED"] == 2
