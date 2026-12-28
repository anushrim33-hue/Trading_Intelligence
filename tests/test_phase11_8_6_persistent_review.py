"""Phase 11.8.6 tests for persistent SQLAlchemy membership review repository & safeguards."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.shared.db.membership_review_repo import MembershipReviewRepository
from app.shared.security_master.human_review_queue import (
    HumanReviewItemStatus,
    HumanReviewQueue,
    ReviewDecisionAction,
)

ROOT = Path(__file__).resolve().parents[1]


def _repo(tmp_path: Path) -> MembershipReviewRepository:
    r = MembershipReviewRepository(f"sqlite:///{(tmp_path / 'rev.sqlite').as_posix()}")
    r.create_schema()
    return r


def test_persistent_approval_idempotency_optimistic_lock_and_audit(tmp_path: Path):
    repo = _repo(tmp_path)

    # Require evidence_inspected before APPROVE
    with pytest.raises(ValueError, match="Evidence inspection confirmation"):
        repo.submit_decision(
            event_id="SYNTH_EV_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_user_id="user-1",
            reviewer_role="researcher",
            reason="Verified notice",
            evidence_inspected=False,
        )

    # Valid synthetic approval
    res1 = repo.submit_decision(
        event_id="SYNTH_EV_1",
        action=ReviewDecisionAction.APPROVE,
        reviewer_user_id="user-1",
        reviewer_role="researcher",
        reason="Verified against official notice",
        evidence_inspected=True,
        request_id="req-abc-123",
        expected_version=0,
    )
    assert res1["idempotent_replay"] is False
    assert res1["new_status"] == HumanReviewItemStatus.APPROVED.value
    assert res1["decision_version"] == 1

    # Idempotent replay on same request_id
    res_replay = repo.submit_decision(
        event_id="SYNTH_EV_1",
        action=ReviewDecisionAction.APPROVE,
        reviewer_user_id="user-1",
        reviewer_role="researcher",
        reason="Verified against official notice",
        evidence_inspected=True,
        request_id="req-abc-123",
    )
    assert res_replay["idempotent_replay"] is True
    assert res_replay["decision_id"] == res1["decision_id"]

    # Duplicate approval with different request_id blocked
    with pytest.raises(ValueError, match="Duplicate approval blocked"):
        repo.submit_decision(
            event_id="SYNTH_EV_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_user_id="user-2",
            reviewer_role="admin",
            reason="Second approval attempt",
            evidence_inspected=True,
        )

    # Optimistic concurrency conflict blocked
    with pytest.raises(RuntimeError, match="Optimistic concurrency conflict"):
        repo.submit_decision(
            event_id="SYNTH_EV_1",
            action=ReviewDecisionAction.REJECT,
            reviewer_user_id="user-2",
            reviewer_role="admin",
            reason="Stale version attempt",
            expected_version=0,
        )

    assert len(repo.get_history("SYNTH_EV_1")) == 1
    assert len(repo.get_audit_log("SYNTH_EV_1")) == 1
    assert repo.get_state("SYNTH_EV_1")["version"] == 1


def test_revoked_superseded_conflicted_and_correction_flow(tmp_path: Path):
    repo = _repo(tmp_path)

    with pytest.raises(ValueError, match="REVOKED"):
        repo.submit_decision(
            event_id="REV_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_user_id="user-1",
            reviewer_role="admin",
            reason="Attempt",
            evidence_inspected=True,
            is_revoked=True,
        )
    with pytest.raises(ValueError, match="SUPERSEDED"):
        repo.submit_decision(
            event_id="SUP_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_user_id="user-1",
            reviewer_role="admin",
            reason="Attempt",
            evidence_inspected=True,
            is_superseded=True,
        )
    with pytest.raises(ValueError, match="CONFLICTED"):
        repo.submit_decision(
            event_id="CONF_1",
            action=ReviewDecisionAction.APPROVE,
            reviewer_user_id="user-1",
            reviewer_role="admin",
            reason="Attempt",
            evidence_inspected=True,
            is_conflicted=True,
        )

    # Request evidence & correction proposal preserve append-only history
    repo.submit_decision(
        event_id="EV_2",
        action=ReviewDecisionAction.REQUEST_MORE_EVIDENCE,
        reviewer_user_id="user-1",
        reviewer_role="researcher",
        reason="Missing page reference in PDF",
    )
    repo.submit_decision(
        event_id="EV_2",
        action=ReviewDecisionAction.REQUEST_CORRECTION,
        reviewer_user_id="user-1",
        reviewer_role="researcher",
        reason="Effective date off by 1 day",
        correction_proposal={"supersedes_event_id": "EV_2", "effective_date": "2024-03-29"},
    )
    hist = repo.get_history("EV_2")
    assert len(hist) == 2
    assert hist[1]["correction_proposal"]["supersedes_event_id"] == "EV_2"


def test_merged_stats_reflects_real_db_plus_1125_ledger(tmp_path: Path):
    repo = _repo(tmp_path)
    q = HumanReviewQueue.from_review_status_csv(ROOT / "docs" / "PHASE_11_8_EVENT_REVIEW_STATUS.csv")
    stats = repo.get_merged_stats(q)
    assert stats["total_events"] == 1125
    assert stats["by_review_status"] == {"PENDING_REVIEW": 1125}
    assert stats["persisted_event_states_count"] == 0
