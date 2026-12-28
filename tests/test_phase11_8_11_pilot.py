"""Phase 11.8.11 tests for controlled 25-event human-review pilot manifest integrity."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_pilot_manifest_integrity_and_coverage():
    p = ROOT / "docs" / "PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv"
    rows = list(csv.DictReader(p.open(encoding="utf-8-sig")))
    assert len(rows) == 25
    assert len({r["event_id"] for r in rows}) == 25
    # All 10 years 2017-2026 represented
    assert {r["year"] for r in rows} == {str(y) for y in range(2017, 2027)}
    # Both revocations included
    rev_ids = {r["event_id"] for r in rows if r["event_type"] == "REVOCATION"}
    assert rev_ids == {"N500_202403_REV_01_IREDA", "N500_202403_REV_02_VGUARD"}
    # Valid 64-char hex SHA-256 and strictly PENDING_REVIEW
    for r in rows:
        sha = r["source_sha256"].strip().lower()
        assert len(sha) == 64 and all(ch in "0123456789abcdef" for ch in sha)
        assert r["review_status"] == "PENDING_REVIEW"


def test_non_pilot_events_preserved_pending():
    full_rows = list(csv.DictReader((ROOT / "docs" / "PHASE_11_8_10_EVENT_REVIEW_STATUS_WITH_SHA256.csv").open(encoding="utf-8-sig")))
    pilot_ids = {r["event_id"] for r in csv.DictReader((ROOT / "docs" / "PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv").open(encoding="utf-8-sig"))}
    assert len(full_rows) == 1125
    non_pilot = [r for r in full_rows if r["event_id"] not in pilot_ids]
    assert len(non_pilot) == 1100
    assert all(r["membership_verification"] == "PENDING_REVIEW" for r in non_pilot)
