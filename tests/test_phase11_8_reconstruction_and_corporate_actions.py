"""Phase 11.8 tests for hardened reconstruction engine & Track A corporate-action integrity."""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from app.shared.security_master.corporate_actions import (
    CorporateActionRecord,
    CorporateActionRegistry,
    CorporateActionReviewStatus,
    CorporateActionType,
)
from app.shared.security_master.historical_universe import MembershipVerificationStatus
from app.shared.security_master.reconstruction import (
    AnchorConstituent,
    AnchorSnapshot,
    EventReviewStatus,
    ReconstructionCoverageStatus,
    ReconstructionEvent,
    ReconstructionEventType,
    reconstruct_historical_universe,
)


def _anchor(is_synthetic: bool = True) -> AnchorSnapshot:
    return AnchorSnapshot(
        index_name="SYNTH_N500",
        snapshot_date=date(2024, 1, 1),
        publication_date=date(2024, 1, 2),
        source_id="SYNTH_ANCHOR",
        sha256="b" * 64,
        verification_status=MembershipVerificationStatus.VERIFIED,
        is_synthetic=is_synthetic,
        constituents=[
            AnchorConstituent(isin="INE000A01001", symbol="ALPHA"),
            AnchorConstituent(isin="INE000B01002", symbol="BETA"),
        ],
    )


def test_deterministic_replay_and_coverage_status():
    anchor = _anchor(is_synthetic=True)
    events = [
        ReconstructionEvent(
            event_id="E1",
            index_name="SYNTH_N500",
            isin="INE000C01003",
            symbol="GAMMA",
            event_type=ReconstructionEventType.ADDITION,
            effective_date=date(2024, 3, 28),
            source_id="SRC1",
            review_status=EventReviewStatus.VERIFIED,
        ),
        ReconstructionEvent(
            event_id="E2_PENDING",
            index_name="SYNTH_N500",
            isin="INE000D01004",
            symbol="DELTA",
            event_type=ReconstructionEventType.ADDITION,
            effective_date=date(2024, 3, 28),
            source_id="SRC1",
            review_status=EventReviewStatus.PENDING_REVIEW,
        ),
        ReconstructionEvent(
            event_id="E3_CONFLICTED",
            index_name="SYNTH_N500",
            isin="INE000E01005",
            symbol="EPS",
            event_type=ReconstructionEventType.ADDITION,
            effective_date=date(2024, 3, 28),
            source_id="SRC1",
            review_status=EventReviewStatus.CONFLICTED,
        ),
    ]
    _, r1 = reconstruct_historical_universe(anchor, events, allow_synthetic=True)
    _, r2 = reconstruct_historical_universe(anchor, list(reversed(events)), allow_synthetic=True)

    assert r1.applied_event_ids == r2.applied_event_ids == ["E1"]
    assert set(r1.skipped_unapproved_event_ids) == {"E2_PENDING", "E3_CONFLICTED"}
    assert r1.coverage_status == ReconstructionCoverageStatus.VERIFIED_PARTIAL
    assert r1.training_eligible is False


def test_non_synthetic_complete_vs_partial_training_eligibility():
    anchor = _anchor(is_synthetic=False)
    _, r_complete = reconstruct_historical_universe(anchor, [])
    assert r_complete.coverage_status == ReconstructionCoverageStatus.VERIFIED_COMPLETE
    assert r_complete.training_eligible is True


def test_corporate_action_registry_pit_and_reviewer_guard():
    reg = CorporateActionRegistry()
    # Unverified / missing reviewer guard
    with pytest.raises(ValueError, match="requires an explicit reviewer_identity"):
        reg.add(
            CorporateActionRecord(
                action_id="CA_BAD",
                isin="INE493A01027",
                action_type=CorporateActionType.SUSPENSION,
                source_doc_id="NSE/CML/60172",
                source_sha256="d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e",
                review_status=CorporateActionReviewStatus.VERIFIED,
                reviewer_identity="",
            )
        )

    # Valid pending record (TATACOFFEE suspension circular archived locally)
    reg.add(
        CorporateActionRecord(
            action_id="CA_TATACOFFEE_60172",
            isin="INE493A01027",
            symbol_at_event="TATACOFFEE",
            action_type=CorporateActionType.SUSPENSION,
            announcement_date=date(2024, 1, 9),
            available_at=datetime(2024, 1, 9, 12, 0, tzinfo=timezone.utc),
            effective_date=date(2024, 1, 15),
            source_doc_id="NSE/CML/60172",
            source_url="https://nsearchives.nseindia.com/content/circulars/CML60172.pdf",
            source_sha256="d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e",
            review_status=CorporateActionReviewStatus.PENDING_REVIEW,
        )
    )
    # Not returned when verified_only=True
    assert reg.get_for_isin_as_of("INE493A01027", datetime(2024, 2, 1, tzinfo=timezone.utc), verified_only=True) == []
    # Returned when verified_only=False and available_at <= as_of
    assert len(reg.get_for_isin_as_of("INE493A01027", datetime(2024, 2, 1, tzinfo=timezone.utc), verified_only=False)) == 1
    # Hidden before available_at (PIT protection)
    assert reg.get_for_isin_as_of("INE493A01027", datetime(2024, 1, 8, tzinfo=timezone.utc), verified_only=False) == []
