"""FastAPI routes for AI-assisted (rule-based baseline) evidence review (Phase 11.8.12).

Strictly separate from human review decision endpoints — never mutates human review status.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_ai_review_repo
from app.api.routes.membership_review import _load_queue
from app.shared.db.ai_review_repo import AIReviewRepository
from app.shared.security_master.ai_evidence_reviewer import evaluate_event

router = APIRouter(prefix="/ai-review", tags=["ai-review"])


@router.get("/summary")
def get_ai_review_summary() -> dict[str, Any]:
    q = _load_queue()
    counts: Counter[str] = Counter()
    for ev in q.list_events():
        rec = evaluate_event(ev)
        counts[rec.recommendation.value] += 1
    return {
        "evaluator_mode": "RULE_BASED_BASELINE",
        "llm_configured": False,
        "total_events": len(q.list_events()),
        "by_recommendation": dict(counts),
        "human_decisions_altered": 0,
    }


@router.get("/events/{event_id}")
def get_ai_event_history(
    event_id: str,
    repo: AIReviewRepository = Depends(get_ai_review_repo),
) -> dict[str, Any]:
    return {
        "event_id": event_id,
        "evaluator_mode": "RULE_BASED_BASELINE",
        "recommendations": repo.list_for_event(event_id),
    }


@router.post("/events/{event_id}/evaluate")
def evaluate_single_event(
    event_id: str,
    repo: AIReviewRepository = Depends(get_ai_review_repo),
) -> dict[str, Any]:
    q = _load_queue()
    try:
        ev = q.get_event(event_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    rec = evaluate_event(ev)
    return repo.append(rec)
