"""Phase 11.8.12 tests for rule-based AI-assisted evidence reviewer & separate DB repo."""

from __future__ import annotations

from pathlib import Path

from app.shared.db.ai_review_repo import AIReviewRepository
from app.shared.security_master.ai_evidence_reviewer import (
    AIRecommendationCategory,
    evaluate_event,
)
from app.shared.security_master.human_review_queue import (
    HumanReviewItemStatus,
    HumanReviewQueue,
    ReviewQueueEvent,
)

ROOT = Path(__file__).resolve().parents[1]


def test_rule_based_reviewer_categories_and_non_mutation():
    ok_ev = ReviewQueueEvent(
        event_id="E_OK", year=2024, event_type="ADDITION", symbol="ALPHA",
        isin="INE000A01001", effective_date="2024-03-28",
        source_document="PR.pdf", sha256="a" * 64,
    )
    r_ok = evaluate_event(ok_ev)
    assert r_ok.recommendation == AIRecommendationCategory.SUPPORTED
    assert r_ok.evaluator_mode == "RULE_BASED_BASELINE"
    assert r_ok.human_decision_altered is False

    bad_isin = ok_ev.model_copy(update={"event_id": "E_BAD", "isin": "INVALID"})
    assert evaluate_event(bad_isin).recommendation == AIRecommendationCategory.CONTRADICTED

    missing_sha = ok_ev.model_copy(update={"event_id": "E_MISS", "sha256": ""})
    assert evaluate_event(missing_sha).recommendation == AIRecommendationCategory.INSUFFICIENT_EVIDENCE

    rev_ev = ok_ev.model_copy(update={"event_id": "E_REV", "event_type": "REVOCATION", "is_revoked": True})
    assert evaluate_event(rev_ev).recommendation == AIRecommendationCategory.POTENTIAL_CONFLICT


def test_separate_ai_repo_append_only_and_real_1125_summary(tmp_path: Path):
    repo = AIReviewRepository(f"sqlite:///{(tmp_path / 'ai.sqlite').as_posix()}")
    repo.create_schema()

    q = HumanReviewQueue.from_review_status_csv(ROOT / "docs" / "PHASE_11_8_10_EVENT_REVIEW_STATUS_WITH_SHA256.csv")
    evs = q.list_events()
    assert len(evs) == 1125

    recs = [evaluate_event(e) for e in evs]
    supported = sum(1 for r in recs if r.recommendation == AIRecommendationCategory.SUPPORTED)
    conflicts = sum(1 for r in recs if r.recommendation == AIRecommendationCategory.POTENTIAL_CONFLICT)
    assert supported == 1123
    assert conflicts == 2  # the 2 revocation events!

    # Persist append-only AI check
    repo.append(recs[0])
    assert len(repo.list_for_event(evs[0].event_id)) == 1
    # Original human review status untouched
    assert evs[0].review_status == HumanReviewItemStatus.PENDING_REVIEW
