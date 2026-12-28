"""Phase 11.10 Part B — Authenticated, Isolated Reviewer Enablement & Practice API routes.

Prefix: /api/v1/practice/*
Strictly isolated from all production review, AI, CA, and evidence repositories.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.core.security import require_roles
from app.shared.auth import TokenPayload, UserRole
from app.shared.security_master.reviewer_enablement import (
    EVIDENCE_GUIDE,
    LESSONS,
    PracticeClassification,
    PracticeRepository,
    list_practice_cases_public,
)

router = APIRouter(prefix="/practice", tags=["practice-enablement"])


@lru_cache(maxsize=1)
def get_practice_repo() -> PracticeRepository:
    return PracticeRepository()


class PracticeDecisionRequest(BaseModel):
    selected_classification: PracticeClassification
    rationale: str = Field(min_length=10, max_length=2000)
    evidence_refs_inspected: list[str] = Field(min_length=1)


def _require_authenticated_learner(
    user: TokenPayload | None = Depends(require_roles(UserRole.ADMIN, UserRole.RESEARCHER)),
) -> TokenPayload:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated JWT required for practice submissions.",
        )
    return user


@router.get("/lessons", summary="List beginner-friendly reviewer training lessons")
def get_lessons() -> dict[str, Any]:
    return {"namespace": "PRACTICE_SANDBOX_ONLY", "total": len(LESSONS), "items": LESSONS}


@router.get("/evidence-guide", summary="Evidence Proves vs Does Not Prove reference table")
def get_evidence_guide() -> dict[str, Any]:
    return {"namespace": "PRACTICE_SANDBOX_ONLY", "total": len(EVIDENCE_GUIDE), "items": EVIDENCE_GUIDE}


@router.get("/cases", summary="List 5 illustrative practice cases (reference answers hidden)")
def get_practice_cases() -> dict[str, Any]:
    items = list_practice_cases_public()
    return {
        "namespace": "PRACTICE_SANDBOX_ONLY",
        "label": "PRACTICE DATA — NOT PRODUCTION EVIDENCE",
        "total": len(items),
        "items": items,
    }


@router.post("/cases/{case_id}/submit", summary="Submit an isolated practice classification (JWT required)")
def submit_practice_case(
    case_id: str,
    payload: PracticeDecisionRequest,
    user: TokenPayload = Depends(_require_authenticated_learner),
    repo: PracticeRepository = Depends(get_practice_repo),
) -> dict[str, Any]:
    try:
        return repo.submit_practice_decision(
            case_id=case_id,
            learner_user_id=user.user_id,
            selected_classification=payload.selected_classification,
            rationale=payload.rationale,
            evidence_refs_inspected=payload.evidence_refs_inspected,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/history", summary="List authenticated learner's own append-only practice history")
def get_practice_history(
    limit: int = Query(default=100, ge=1, le=500),
    user: TokenPayload = Depends(_require_authenticated_learner),
    repo: PracticeRepository = Depends(get_practice_repo),
) -> dict[str, Any]:
    # Strictly scoped at the SQL repository query level to the authenticated user's own ID.
    items = repo.list_history(learner_user_id=user.user_id, limit=limit)
    return {
        "namespace": "PRACTICE_SANDBOX_ONLY",
        "learner_user_id": user.user_id,
        "total": len(items),
        "items": items,
    }
