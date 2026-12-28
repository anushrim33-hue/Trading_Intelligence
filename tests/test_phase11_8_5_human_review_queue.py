"""Phase 11.8.5 tests for controlled human membership review queue & safeguards (SYNTHETIC fixtures)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.shared.security_master.human_review_queue import (
    HumanReviewItemStatus,
    HumanReviewPriority,
    HumanReviewQueue,
    ReviewDecisionAction,
    ReviewQueueEvent,
)

ROOT = Path(__file__).resolve().parents[1]


def _synthetic_queue() -> HumanReviewQueue:
    return HumanReviewQueue(
        [
            ReviewQueueEvent(
                event_id="SYNTH_ADD_1",
                year=2024,
                event_type="ADDITION",
                symbol="ALPHA",
                isin="INE000A01001",
                effective_date="2024-03-28",
                source_document="SYNTH_PR",
                sha256="a" * 64,
                priority=HumanReviewPriority.NORMAL,
            ),
            ReviewQueueEvent(
                event_id="SYNTH_REV_1",
                year=2024,
                event_type="REVOCATION",
                symbol="BETA",
                isin="INE000B01002",
                effective_date="2024-03-28",
                is_revoked=True,
                priority=HumanReviewPriority.HIGH,
            ),
            ReviewQueueEvent(
                event_id="SYNTH_CONFLICT_1",
                year=2024,
                event_type="REMOVAL",
                symbol="GAMMA",
                isin="INE000C01003",
                effective_date="2024-03-28",
                conflict_status="DATE_CONFLICT",
                priority=HumanReviewPriority.HIGH,
            ),
        ]
    )


def test_real_1125_csv_loads_with_zero_auto_approvals():
    csv_path = ROOT / "docs" / "PHASE_11_8_EVENT_REVIEW_STATUS.csv"
    q = HumanReviewQueue.from_review_status_csv(csv_path)
    stats = q.get_stats()
    assert stats["total_events"] == 1125
    assert stats["by_review_status"] == {"PENDING_REVIEW": 1125}
    assert stats["decision_history_count"] == 0
    assert len(q.get_batch_progress()) == 10


def test_blocks_automated_reviewer_and_unauthorized_role():
    q = _synthetic_queue()
    for bad in ("", "auto", "bot", "system", "script"):
        with pytest.raises(ValueError, match="disallowed automated reviewer_id"):
            q.submit_decision(
                event_id="SYNTH_ADD_1",
                action=ReviewDecisionAction.APPROVE,
                reviewer_id=bad,
                reviewer_role="reviewer",
                reason="attempt",
            )
    with pytest.raises(PermissionError, match="Unauthorized reviewer_role"):
        q.submit_decision(
            event_id="SYNTH_ADD_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_id="alice.human",
            reviewer_role="intern",
            reason="attempt",
        )


def test_blocks_duplicate_revoked_and_conflicted_approvals():
    q = _synthetic_queue()
    # Valid explicit synthetic approval
    d1 = q.submit_decision(
        event_id="SYNTH_ADD_1",
        action=ReviewDecisionAction.APPROVE,
        reviewer_id="alice.human",
        reviewer_role="reviewer",
        reason="Verified against official synthetic notice",
    )
    assert d1.to_status == HumanReviewItemStatus.APPROVED
    # Duplicate blocked
    with pytest.raises(ValueError, match="Duplicate approval blocked"):
        q.submit_decision(
            event_id="SYNTH_ADD_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_id="bob.human",
            reviewer_role="reviewer",
            reason="second",
        )
    # Revoked blocked
    with pytest.raises(ValueError, match="REVOKED"):
        q.submit_decision(
            event_id="SYNTH_REV_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_id="alice.human",
            reviewer_role="reviewer",
            reason="attempt",
        )
    # Conflicted blocked
    with pytest.raises(ValueError, match="CONFLICTED"):
        q.submit_decision(
            event_id="SYNTH_CONFLICT_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_id="alice.human",
            reviewer_role="reviewer",
            reason="attempt",
        )


def test_reject_more_evidence_conflict_correction_and_append_only_history():
    q = _synthetic_queue()
    q.submit_decision(
        event_id="SYNTH_ADD_1",
        action=ReviewDecisionAction.REQUEST_MORE_EVIDENCE,
        reviewer_id="alice.human",
        reviewer_role="reviewer",
        reason="Need page ref",
    )
    d_corr = q.submit_decision(
        event_id="SYNTH_ADD_1",
        action=ReviewDecisionAction.REQUEST_CORRECTION,
        reviewer_id="alice.human",
        reviewer_role="lead_researcher",
        reason="Effective date correction needed",
        proposed_changes={"effective_date": "2024-03-29"},
    )
    assert d_corr.correction_proposal_id is not None
    assert len(q.get_history("SYNTH_ADD_1")) == 2
    # Original event identity immutable
    assert q.get_event("SYNTH_ADD_1").isin == "INE000A01001"
