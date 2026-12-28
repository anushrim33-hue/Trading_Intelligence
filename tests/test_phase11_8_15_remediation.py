"""Phase 11.8.15 — Remediation inventory, priority engine, acquisition workflow & API tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.shared.security_master.remediation_engine import (
    EvidenceVerificationStatus,
    PriorityTier,
    SourceAuthorityTier,
    build_master_remediation_inventory,
    check_event_evidence_on_disk,
    compute_priority_score,
    register_acquired_document,
)

client = TestClient(app)


def test_priority_score_breakdown_and_tiers() -> None:
    high = compute_priority_score(
        research_impact=30,
        affected_events=16,
        evidence_availability=18,
        corporate_action_relevance=15,
        data_integrity_risk=12,
        reasons=["Revocation + missing primary circular"],
    )
    assert high.total_score == 91
    assert high.tier == PriorityTier.CRITICAL
    assert "Revocation" in high.explanation

    low = compute_priority_score(
        research_impact=5,
        affected_events=5,
        evidence_availability=4,
        corporate_action_relevance=2,
        data_integrity_risk=2,
        reasons=["Baseline"],
    )
    assert low.total_score == 18
    assert low.tier == PriorityTier.LOW


def test_master_remediation_inventory_preserves_pending_counts_and_matches_disk() -> None:
    inv = build_master_remediation_inventory()
    assert inv["auto_approvals_performed"] == 0

    a = inv["domain_a_membership_review"]
    assert a["total_events"] == 1125
    assert a["pending_human_review"] == 1125
    assert a["pilot_events"] == 25
    assert a["valid_sha256_count"] == 1125
    assert a["disk_match_by_filename"] + a["disk_match_by_sha256"] == 1125
    assert a["missing_on_disk"] == 0

    b = inv["domain_b_isin_transitions"]
    assert b["total_pairs"] == 41
    assert b["resolved_pairs"] == 0
    assert b["unresolved_pairs"] == 41

    c = inv["domain_c_corporate_action_coverage"]
    assert c["total_observed_isins"] == 8087
    assert c["not_yet_investigated"] == 8005
    assert len(c["archived_ca_pdfs"]) >= 1


def test_disk_evidence_check_verifies_both_filename_and_sha_content_match() -> None:
    chk = check_event_evidence_on_disk("N500_202403_REV_01_IREDA")
    assert chk["evidence_on_disk"] is True
    assert chk["sha256_verified"] is True
    assert chk["match_method"] == "EXACT_FILENAME"

    chk_sha = check_event_evidence_on_disk("ev2025_001")
    assert chk_sha["evidence_on_disk"] is True
    assert chk_sha["sha256_verified"] is True
    assert chk_sha["match_method"] == "EXACT_SHA256_CONTENT_MATCH"


def test_acquisition_workflow_never_auto_verifies_and_rejects_duplicates(tmp_path: Path) -> None:
    sample_pdf = tmp_path / "sample_nse_circular.pdf"
    sample_pdf.write_bytes(b"%PDF-1.4 sample test circular bytes")
    ledger = tmp_path / "ledger.json"

    rec = register_acquired_document(
        file_path=sample_pdf,
        authority_tier=SourceAuthorityTier.NSE_CIRCULAR,
        source_url="https://www.nseindia.com/example-circular.pdf",
        publication_date="2026-12-01",
        linked_security="INE000A01010",
        ledger_path=ledger,
    )
    assert rec.verification_status == EvidenceVerificationStatus.DOWNLOADED_PENDING_REVIEW
    assert len(rec.sha256) == 64

    with pytest.raises(ValueError, match="Duplicate"):
        register_acquired_document(
            file_path=sample_pdf,
            authority_tier=SourceAuthorityTier.NSE_CIRCULAR,
            source_url="https://www.nseindia.com/example-circular.pdf",
            ledger_path=ledger,
        )


def test_remediation_api_endpoints() -> None:
    r_inv = client.get("/api/v1/remediation/inventory")
    assert r_inv.status_code == 200
    assert r_inv.json()["domain_a_membership_review"]["total_events"] == 1125

    r_chk = client.get("/api/v1/remediation/events/N500_202403_REV_01_IREDA/evidence-check")
    assert r_chk.status_code == 200
    assert r_chk.json()["sha256_verified"] is True

    r_404 = client.get("/api/v1/remediation/events/NONEXISTENT_EVENT/evidence-check")
    assert r_404.status_code == 404
