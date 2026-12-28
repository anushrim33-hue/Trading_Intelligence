"""Phase 11.8.10 tests for 1,125/1,125 exact SHA-256 evidence traceability."""

from __future__ import annotations

import csv
from pathlib import Path

from app.shared.security_master.human_review_queue import HumanReviewQueue

ROOT = Path(__file__).resolve().parents[1]


def test_enriched_csv_has_exact_64_char_sha256_for_all_1125_events():
    p = ROOT / "docs" / "PHASE_11_8_10_EVENT_REVIEW_STATUS_WITH_SHA256.csv"
    rows = list(csv.DictReader(p.open(encoding="utf-8-sig")))
    assert len(rows) == 1125
    assert len({r["event_id"] for r in rows}) == 1125
    for r in rows:
        sha = r["sha256"].strip().lower()
        assert len(sha) == 64 and all(ch in "0123456789abcdef" for ch in sha)
        assert r["membership_verification"] == "PENDING_REVIEW"


def test_queue_loads_enriched_csv_with_primary_evidence_verified():
    p = ROOT / "docs" / "PHASE_11_8_10_EVENT_REVIEW_STATUS_WITH_SHA256.csv"
    q = HumanReviewQueue.from_review_status_csv(p)
    stats = q.get_stats()
    assert stats["total_events"] == 1125
    assert stats["by_review_status"] == {"PENDING_REVIEW": 1125}
    assert all(e.evidence_status == "PRIMARY_EVIDENCE_VERIFIED" for e in q.list_events())
