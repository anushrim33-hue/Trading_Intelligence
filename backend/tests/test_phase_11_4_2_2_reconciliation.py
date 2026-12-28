"""Reproducibility & safety tests for Phase 11.4.2.2 (2024 event ledger reconciliation)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from reconcile_2024_event_ledger import (  # noqa: E402
    EXPECTED_REVOCATION_PDF_SHA256,
    reconcile_2024_ledger,
)


def test_reconciliation_preserves_originals_and_links_revocations():
    result = reconcile_2024_ledger(repo_root=REPO_ROOT, write_outputs=False)

    assert result["all_source_hashes_verified"] is True
    assert result["revocation_source_pdf"]["sha256"] == EXPECTED_REVOCATION_PDF_SHA256

    assert result["original_event_count"] == 122
    assert result["new_revocation_event_count"] == 2
    assert result["total_event_count"] == 124
    assert result["human_approved_count"] == 0
    assert result["registry_accepted_count"] == 0

    events = result["events"]
    ids = [e["event_id"] for e in events]
    assert len(ids) == len(set(ids)), "Duplicate event_id found"

    by_id = {e["event_id"]: e for e in events}

    # Original March proposals preserved and linked to revocations
    assert by_id["N500_202403_ADD_15_IREDA"]["event_type"] == "ADDITION"
    assert by_id["N500_202403_ADD_15_IREDA"]["superseded_by_event_id"] == "N500_202403_REV_01_IREDA"

    assert by_id["N500_202403_REM_31_VGUARD"]["event_type"] == "REMOVAL"
    assert by_id["N500_202403_REM_31_VGUARD"]["superseded_by_event_id"] == "N500_202403_REV_02_VGUARD"

    # Two revocation events explicitly linked back to originals
    rev_ireda = by_id["N500_202403_REV_01_IREDA"]
    assert rev_ireda["event_type"] == "REVOCATION"
    assert rev_ireda["revocation_action"] == "INCLUSION_REVOKED"
    assert rev_ireda["supersedes_event_id"] == "N500_202403_ADD_15_IREDA"
    assert rev_ireda["source_pdf"] == "ind_prs19032024.pdf"

    rev_vguard = by_id["N500_202403_REV_02_VGUARD"]
    assert rev_vguard["event_type"] == "REVOCATION"
    assert rev_vguard["revocation_action"] == "EXCLUSION_REVOKED"
    assert rev_vguard["supersedes_event_id"] == "N500_202403_REM_31_VGUARD"
    assert rev_vguard["source_pdf"] == "ind_prs19032024.pdf"

    # September IREDA inclusion remains a separate event
    sep_ireda = by_id["N500_202409_ADD_12_IREDA"]
    assert sep_ireda["event_type"] == "ADDITION"
    assert sep_ireda["effective_date"] == "2024-09-30"
    assert sep_ireda["superseded_by_event_id"] == ""
    assert sep_ireda["source_pdf"] == "ind_prs23082024.pdf"

    # Every single event remains strictly PENDING_REVIEW with no auto-approval or registry entry
    assert result["review_status_counts"] == {"PENDING_REVIEW": 124}
    assert all(e["review_status"] == "PENDING_REVIEW" for e in events)
    assert all(e["human_approved"] is False for e in events)
    assert all(e["registry_accepted"] is False for e in events)


def test_reconciliation_is_deterministic():
    run1 = reconcile_2024_ledger(repo_root=REPO_ROOT, write_outputs=False)
    run2 = reconcile_2024_ledger(repo_root=REPO_ROOT, write_outputs=False)
    assert json.dumps(run1, sort_keys=True) == json.dumps(run2, sort_keys=True)
