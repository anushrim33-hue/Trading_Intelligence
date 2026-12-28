"""Synthetic-fixture tests for Phase 11.5 historical universe reconstruction workflow.

NOTE: ALL test fixtures below are strictly SYNTHETIC and clearly labeled.
No real historical Nifty 500 constituent snapshot is fabricated here.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from app.shared.security_master.historical_universe import MembershipVerificationStatus
from app.shared.security_master.reconstruction import (
    AnchorConstituent,
    AnchorSnapshot,
    EventReviewStatus,
    ReconstructionEvent,
    ReconstructionEventType,
    reconstruct_historical_universe,
)


def _synthetic_anchor(
    status: MembershipVerificationStatus = MembershipVerificationStatus.VERIFIED,
    is_synthetic: bool = True,
) -> AnchorSnapshot:
    return AnchorSnapshot(
        index_name="SYNTHETIC_NIFTY500",
        snapshot_date=date(2024, 1, 1),
        publication_date=date(2024, 1, 2),
        source_id="SYNTHETIC_TEST_ANCHOR",
        sha256="a" * 64,
        verification_status=status,
        is_synthetic=is_synthetic,
        constituents=[
            AnchorConstituent(isin="INE000A01001", symbol="ALPHA", company_name="Alpha Ltd (SYNTH)"),
            AnchorConstituent(isin="INE000B01002", symbol="BETA", company_name="Beta Ltd (SYNTH)"),
        ],
    )


def test_anchor_blocks_synthetic_by_default_and_unverified_anchors():
    with pytest.raises(ValueError, match="Synthetic anchor snapshots are blocked"):
        reconstruct_historical_universe(_synthetic_anchor(), [], allow_synthetic=False)

    with pytest.raises(ValueError, match="must be VERIFIED"):
        reconstruct_historical_universe(
            _synthetic_anchor(status=MembershipVerificationStatus.UNVERIFIED),
            [],
            allow_synthetic=True,
        )


def test_additions_removals_revocations_and_half_open_intervals():
    anchor = _synthetic_anchor()
    events = [
        # Verified addition & removal
        ReconstructionEvent(
            event_id="EV_REM_BETA",
            index_name="SYNTHETIC_NIFTY500",
            isin="INE000B01002",
            symbol="BETA",
            event_type=ReconstructionEventType.REMOVAL,
            effective_date=date(2024, 3, 28),
            available_at=datetime(2024, 2, 28, 12, 0, tzinfo=timezone.utc),
            source_id="SYNTH_PR_MAR",
            review_status=EventReviewStatus.VERIFIED,
        ),
        ReconstructionEvent(
            event_id="EV_ADD_GAMMA",
            index_name="SYNTHETIC_NIFTY500",
            isin="INE000C01003",
            symbol="GAMMA",
            event_type=ReconstructionEventType.ADDITION,
            effective_date=date(2024, 3, 28),
            available_at=datetime(2024, 2, 28, 12, 0, tzinfo=timezone.utc),
            source_id="SYNTH_PR_MAR",
            review_status=EventReviewStatus.VERIFIED,
        ),
        # Proposed addition revoked BEFORE effective date (models IREDA pattern!)
        ReconstructionEvent(
            event_id="EV_ADD_DELTA_PROPOSED",
            index_name="SYNTHETIC_NIFTY500",
            isin="INE000D01004",
            symbol="DELTA",
            event_type=ReconstructionEventType.ADDITION,
            effective_date=date(2024, 3, 28),
            source_id="SYNTH_PR_MAR",
            review_status=EventReviewStatus.VERIFIED,
        ),
        ReconstructionEvent(
            event_id="EV_REV_DELTA",
            index_name="SYNTHETIC_NIFTY500",
            isin="INE000D01004",
            symbol="DELTA",
            event_type=ReconstructionEventType.REVOCATION,
            effective_date=date(2024, 3, 28),
            supersedes_event_id="EV_ADD_DELTA_PROPOSED",
            source_id="SYNTH_PR_REV",
            review_status=EventReviewStatus.VERIFIED,
        ),
        # Pending event MUST be skipped (never auto-approved!)
        ReconstructionEvent(
            event_id="EV_ADD_EPSILON_PENDING",
            index_name="SYNTHETIC_NIFTY500",
            isin="INE000E01005",
            symbol="EPSILON",
            event_type=ReconstructionEventType.ADDITION,
            effective_date=date(2024, 3, 28),
            source_id="SYNTH_PR_MAR",
            review_status=EventReviewStatus.PENDING_REVIEW,
        ),
    ]

    registry, result = reconstruct_historical_universe(anchor, events, allow_synthetic=True)

    assert result.is_synthetic is True
    assert result.active_constituents_count == 2
    assert result.applied_event_ids == ["EV_REM_BETA", "EV_ADD_GAMMA"]
    assert result.revoked_event_ids == ["EV_REV_DELTA"]
    assert result.skipped_unapproved_event_ids == ["EV_ADD_EPSILON_PENDING"]

    # Half-open interval [effective_from, effective_to) point-in-time checks
    pre = set(registry.get_members("SYNTHETIC_NIFTY500", date(2024, 3, 27)))
    post = set(registry.get_members("SYNTHETIC_NIFTY500", date(2024, 3, 28)))
    assert pre == {"INE000A01001", "INE000B01002"}
    assert post == {"INE000A01001", "INE000C01003"}
    assert "INE000D01004" not in post  # revoked
    assert "INE000E01005" not in post  # pending review


def test_duplicate_event_id_rejected():
    anchor = _synthetic_anchor()
    dup = ReconstructionEvent(
        event_id="EV_DUP",
        index_name="SYNTHETIC_NIFTY500",
        isin="INE000C01003",
        symbol="GAMMA",
        event_type=ReconstructionEventType.ADDITION,
        effective_date=date(2024, 3, 28),
        source_id="SYNTH",
        review_status=EventReviewStatus.VERIFIED,
    )
    with pytest.raises(ValueError, match="Duplicate event_id"):
        reconstruct_historical_universe(anchor, [dup, dup], allow_synthetic=True)
