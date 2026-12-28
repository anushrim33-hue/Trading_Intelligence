"""Phase 11.8.16–11.8.19 — Corporate-Action, Eligibility, PIT Leakage & Reproducibility Tests."""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from app.shared.data.price_adjustments import RawPriceBar, adjust_price_series
from app.shared.security_master.corporate_actions import (
    CorporateActionRecord,
    CorporateActionReviewStatus,
    CorporateActionType,
)
from app.shared.security_master.eligibility import (
    CoverageClassification,
    DatasetEligibilityStatus,
    classify_security_eligibility,
    compute_dataset_fingerprint,
    evaluate_dataset_eligibility,
)
from app.shared.security_master.remediation_engine import build_master_remediation_inventory

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_phase11_8_16_transition_audit_ledger_exists_and_honest() -> None:
    p = REPO_ROOT / "data" / "manifests" / "phase_11_8_16_isin_transitions_audit.json"
    assert p.exists(), "Run scripts/audit_phase11_8_16_transitions.py first."
    rows = json.loads(p.read_text(encoding="utf-8"))
    assert len(rows) == 41
    # Must never falsely promote exchange-only observations to PRIMARY_SOURCE_CONFIRMED
    assert all(r["acquisition_status"] == "INSUFFICIENT_EVIDENCE" for r in rows)
    assert all(r["evidence_confidence"] == "EXCHANGE_OBSERVED_ONLY" for r in rows)


def test_phase11_8_17_eligibility_quarantines_unverified_and_unresolved_isins() -> None:
    q_tr = classify_security_eligibility(
        isin="INE019A01020",
        coverage=CoverageClassification.ACTION_FOUND_PENDING_VERIFICATION,
        has_unresolved_isin_transition=True,
    )
    assert q_tr.eligibility == DatasetEligibilityStatus.QUARANTINED
    assert q_tr.allowed_for_adjusted_return_modeling is False
    assert q_tr.quarantine_reason is not None

    q_un = classify_security_eligibility(
        isin="INE999A01010",
        coverage=CoverageClassification.NOT_YET_INVESTIGATED,
    )
    assert q_un.eligibility == DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS
    assert q_un.allowed_for_adjusted_return_modeling is False

    ok = classify_security_eligibility(
        isin="INE001A01010",
        coverage=CoverageClassification.VERIFIED_ACTION,
    )
    assert ok.eligibility == DatasetEligibilityStatus.RESEARCH_READY
    assert ok.allowed_for_adjusted_return_modeling is True


def test_phase11_8_18_pit_corporate_action_not_applied_before_available_at() -> None:
    raw = [
        RawPriceBar(isin="INE000T01010", trade_date=date(2024, 1, 10), open=100, high=105, low=99, close=100, volume=1000),
        RawPriceBar(isin="INE000T01010", trade_date=date(2024, 1, 15), open=50, high=52, low=49, close=51, volume=2000),
    ]
    split = CorporateActionRecord(
        action_id="ACT_SPLIT_01",
        isin="INE000T01010",
        symbol_at_event="TESTCO",
        action_type=CorporateActionType.SPLIT,
        announcement_date=date(2024, 1, 5),
        available_at=datetime(2024, 1, 12, 10, 0, tzinfo=timezone.utc),
        ex_date=date(2024, 1, 15),
        ratio_numerator=2.0,
        ratio_denominator=1.0,
        source_doc_id="TEST_CIRCULAR",
        source_sha256="a" * 64,
        review_status=CorporateActionReviewStatus.VERIFIED,
        reviewer_identity="human_qa_test",
    )

    # Query strictly BEFORE available_at -> split MUST NOT leak into adjustment!
    pre = adjust_price_series(raw, [split], as_of=datetime(2024, 1, 11, 0, 0, tzinfo=timezone.utc))
    assert pre[0].adjusted_close == 100.0
    assert pre[0].applied_action_ids == []

    # Query AFTER available_at -> split applied once, raw bar untouched!
    post = adjust_price_series(raw, [split, split], as_of=datetime(2024, 1, 20, 0, 0, tzinfo=timezone.utc))
    assert post[0].adjusted_close == pytest.approx(50.0)
    assert post[0].raw_close == 100.0
    assert post[0].applied_action_ids == ["ACT_SPLIT_01"]  # no double adjustment
    assert raw[0].close == 100.0  # raw immutable


def test_phase11_8_18_unverified_corporate_action_never_adjusts_prices() -> None:
    raw = [
        RawPriceBar(isin="INE000U01010", trade_date=date(2024, 1, 10), open=100, high=105, low=99, close=100, volume=1000),
    ]
    pending_split = CorporateActionRecord(
        action_id="ACT_PENDING_01",
        isin="INE000U01010",
        action_type=CorporateActionType.SPLIT,
        available_at=datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc),
        ex_date=date(2024, 1, 15),
        ratio_numerator=2.0,
        ratio_denominator=1.0,
        source_doc_id="PENDING_DOC",
        source_sha256="b" * 64,
        review_status=CorporateActionReviewStatus.PENDING_REVIEW,
    )
    out = adjust_price_series(raw, [pending_split], as_of=datetime(2024, 2, 1, 0, 0, tzinfo=timezone.utc))
    assert out[0].adjusted_close == 100.0
    assert out[0].applied_action_ids == []


def test_phase11_8_18_dataset_eligibility_blocks_unreviewed_model_training() -> None:
    inv = build_master_remediation_inventory()
    blocked = evaluate_dataset_eligibility(
        dataset_name="nifty500_ml_training_v1",
        total_membership_events=inv["domain_a_membership_review"]["total_events"],
        pending_human_review=inv["domain_a_membership_review"]["pending_human_review"],
        unresolved_isin_transitions=inv["domain_b_isin_transitions"]["unresolved_pairs"],
        uninvestigated_isins=inv["domain_c_corporate_action_coverage"]["not_yet_investigated"],
        bhavcopy_sessions=2474,
        require_human_approved_universe=True,
        require_verified_corporate_actions=True,
    )
    assert blocked.status == DatasetEligibilityStatus.BLOCKED
    assert len(blocked.blockers) == 2

    limited = evaluate_dataset_eligibility(
        dataset_name="nse_eod_exploratory_v1",
        total_membership_events=inv["domain_a_membership_review"]["total_events"],
        pending_human_review=inv["domain_a_membership_review"]["pending_human_review"],
        unresolved_isin_transitions=inv["domain_b_isin_transitions"]["unresolved_pairs"],
        uninvestigated_isins=inv["domain_c_corporate_action_coverage"]["not_yet_investigated"],
        bhavcopy_sessions=2474,
        require_human_approved_universe=False,
        require_verified_corporate_actions=False,
    )
    assert limited.status == DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS


def test_phase11_8_18_reproducibility_fingerprint_deterministic() -> None:
    fp1 = compute_dataset_fingerprint(
        raw_manifest_version="phase_11_7_v1",
        code_version="phase_11_8_19",
        security_master_version="phase_11_8_19",
        corporate_action_manifest_sha256="c" * 64,
        bhavcopy_session_count=2474,
        config_params={"series": "EQ", "adjustment": "UNADJUSTED"},
    )
    fp2 = compute_dataset_fingerprint(
        raw_manifest_version="phase_11_7_v1",
        code_version="phase_11_8_19",
        security_master_version="phase_11_8_19",
        corporate_action_manifest_sha256="c" * 64,
        bhavcopy_session_count=2474,
        config_params={"adjustment": "UNADJUSTED", "series": "EQ"},
    )
    assert fp1 == fp2
    assert len(fp1) == 64
