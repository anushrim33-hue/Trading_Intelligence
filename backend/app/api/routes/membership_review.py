"""FastAPI routes for persistent, authenticated historical Nifty 500 membership review (Phase 11.8.6)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.api.deps import get_membership_review_repo
from app.core.security import require_roles
from app.shared.auth import TokenPayload, UserRole
from app.shared.db.membership_review_repo import MembershipReviewRepository
from app.shared.security_master.human_review_queue import (
    HumanReviewItemStatus,
    HumanReviewPriority,
    HumanReviewQueue,
    ReviewDecisionAction,
)

router = APIRouter(prefix="/membership-review", tags=["membership-review"])

_ENRICHED_CSV = (
    Path(__file__).resolve().parents[4]
    / "docs"
    / "PHASE_11_8_10_EVENT_REVIEW_STATUS_WITH_SHA256.csv"
)
_DEFAULT_CSV = (
    Path(__file__).resolve().parents[4]
    / "docs"
    / "PHASE_11_8_EVENT_REVIEW_STATUS.csv"
)


def _load_queue() -> HumanReviewQueue:
    src = _ENRICHED_CSV if _ENRICHED_CSV.exists() else _DEFAULT_CSV
    if not src.exists():
        return HumanReviewQueue([])
    return HumanReviewQueue.from_review_status_csv(src)


class SubmitDecisionBody(BaseModel):
    action: ReviewDecisionAction
    reason: str = Field(min_length=3, max_length=1000)
    comments: str = Field(default="", max_length=2000)
    evidence_reference: str | None = None
    evidence_inspected: bool = False
    request_id: str | None = Field(default=None, max_length=128)
    expected_version: int | None = None


class CorrectionProposalBody(BaseModel):
    reason: str = Field(min_length=3, max_length=1000)
    comments: str = Field(default="", max_length=2000)
    proposed_changes: dict[str, Any]
    request_id: str | None = Field(default=None, max_length=128)
    expected_version: int | None = None


class RequestEvidenceBody(BaseModel):
    missing_evidence_description: str = Field(min_length=3, max_length=1000)
    comments: str = Field(default="", max_length=2000)
    request_id: str | None = Field(default=None, max_length=128)
    expected_version: int | None = None


@router.get("/stats")
def get_review_stats(
    repo: MembershipReviewRepository = Depends(get_membership_review_repo),
) -> dict[str, Any]:
    return repo.get_merged_stats(_load_queue())


@router.get("/batches")
def get_review_batches() -> list[dict[str, Any]]:
    return _load_queue().get_batch_progress()


@router.get("/events")
def list_review_events(
    year: int | None = Query(default=None),
    event_type: str | None = Query(default=None),
    symbol: str | None = Query(default=None),
    isin: str | None = Query(default=None),
    search: str | None = Query(default=None),
    review_status: HumanReviewItemStatus | None = Query(default=None),
    priority: HumanReviewPriority | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=2000),
) -> list[dict[str, Any]]:
    items = _load_queue().list_events(
        year=year,
        event_type=event_type,
        symbol=symbol,
        isin=isin,
        review_status=review_status,
        priority=priority,
    )
    if search:
        s = search.strip().upper()
        items = [
            i for i in items
            if s in i.symbol.upper() or s in i.isin.upper() or s in i.event_id.upper()
        ]
    return [i.model_dump(mode="json") for i in items[offset : offset + limit]]


@router.get("/events/{event_id}")
def get_review_event_detail(
    event_id: str,
    repo: MembershipReviewRepository = Depends(get_membership_review_repo),
) -> dict[str, Any]:
    q = _load_queue()
    try:
        ev = q.get_event(event_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {
        "event": ev.model_dump(mode="json"),
        "state": repo.get_state(event_id),
        "history": repo.get_history(event_id),
        "audit": repo.get_audit_log(event_id),
    }


@router.get("/events/{event_id}/state")
def get_review_event_state(
    event_id: str,
    repo: MembershipReviewRepository = Depends(get_membership_review_repo),
) -> dict[str, Any]:
    return repo.get_state(event_id)


@router.get("/events/{event_id}/history")
def get_review_event_history(
    event_id: str,
    repo: MembershipReviewRepository = Depends(get_membership_review_repo),
) -> dict[str, Any]:
    return {
        "event_id": event_id,
        "decisions": repo.get_history(event_id),
        "audit": repo.get_audit_log(event_id),
    }


def _require_authenticated_reviewer(
    user: TokenPayload | None = Depends(require_roles(UserRole.ADMIN, UserRole.RESEARCHER)),
) -> TokenPayload:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated reviewer JWT required for membership review decisions.",
        )
    return user


@router.post("/events/{event_id}/decision")
def submit_review_decision(
    event_id: str,
    payload: SubmitDecisionBody,
    user: TokenPayload = Depends(_require_authenticated_reviewer),
    repo: MembershipReviewRepository = Depends(get_membership_review_repo),
) -> dict[str, Any]:
    q = _load_queue()
    try:
        ev = q.get_event(event_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        return repo.submit_decision(
            event_id=event_id,
            action=payload.action,
            reviewer_user_id=user.user_id,
            reviewer_role=user.role.value,
            reason=payload.reason,
            comments=payload.comments,
            evidence_reference=payload.evidence_reference,
            evidence_inspected=payload.evidence_inspected,
            request_id=payload.request_id,
            expected_version=payload.expected_version,
            is_revoked=ev.is_revoked,
            is_conflicted=ev.conflict_status not in ("NONE", "RESOLVED_FROM_SOURCE_MANIFEST"),
            has_verified_isin=bool(ev.isin.strip()),
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/events/{event_id}/correction")
def submit_correction_proposal(
    event_id: str,
    payload: CorrectionProposalBody,
    user: TokenPayload = Depends(_require_authenticated_reviewer),
    repo: MembershipReviewRepository = Depends(get_membership_review_repo),
) -> dict[str, Any]:
    q = _load_queue()
    try:
        q.get_event(event_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        return repo.submit_decision(
            event_id=event_id,
            action=ReviewDecisionAction.REQUEST_CORRECTION,
            reviewer_user_id=user.user_id,
            reviewer_role=user.role.value,
            reason=payload.reason,
            comments=payload.comments,
            request_id=payload.request_id,
            expected_version=payload.expected_version,
            correction_proposal={
                "supersedes_event_id": event_id,
                "proposed_changes": payload.proposed_changes,
            },
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/events/{event_id}/request-evidence")
def request_additional_evidence(
    event_id: str,
    payload: RequestEvidenceBody,
    user: TokenPayload = Depends(_require_authenticated_reviewer),
    repo: MembershipReviewRepository = Depends(get_membership_review_repo),
) -> dict[str, Any]:
    q = _load_queue()
    try:
        q.get_event(event_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        return repo.submit_decision(
            event_id=event_id,
            action=ReviewDecisionAction.REQUEST_MORE_EVIDENCE,
            reviewer_user_id=user.user_id,
            reviewer_role=user.role.value,
            reason=payload.missing_evidence_description,
            comments=payload.comments,
            request_id=payload.request_id,
            expected_version=payload.expected_version,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
