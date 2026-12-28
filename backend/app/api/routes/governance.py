"""Persistent model governance routes (RBAC + manual human approval enforced)."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.api.deps import get_governance_registry, get_workspace_repo
from app.core.security import require_roles, verify_api_key
from app.shared.auth import TokenPayload, UserRole
from app.shared.db.governance_repo import PersistentGovernanceService
from app.shared.db.workspace_repo import WorkspaceRepository

router = APIRouter(prefix="/governance", tags=["governance"])


class RegisterModelRequest(BaseModel):
    model_id: str = Field(min_length=2, max_length=64)
    track: Literal["positional", "intraday"]
    model_name: str = Field(min_length=2, max_length=128)
    model_type: str = Field(default="research_model", min_length=1, max_length=64)
    model_version: str = Field(default="v1", min_length=1, max_length=32)
    dataset_version: str = Field(min_length=1, max_length=64)
    feature_version: str = Field(min_length=1, max_length=64)
    target_definition: str = Field(min_length=1, max_length=256)
    training_period: str = Field(min_length=1, max_length=128)
    validation_period: str = Field(min_length=1, max_length=128)
    validation_report_ref: str | None = None
    manifest: dict = Field(default_factory=dict)
    metrics: dict = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
    actor: str = "researcher"


class TransitionModelRequest(BaseModel):
    target_state: str = Field(min_length=2, max_length=40)
    approver: str = Field(min_length=2, max_length=128)
    rationale: str = Field(min_length=5, max_length=1000)
    holdout_exposed: bool = False
    rejection_reason: str | None = None


@router.get("/models", summary="List persisted governed model manifests and audit history")
def list_models(
    track: str | None = Query(default=None),
    registry: PersistentGovernanceService = Depends(get_governance_registry),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict:
    models = [m.model_dump(mode="json") for m in registry.list_models(track=track)]
    decisions = [d.model_dump(mode="json") for d in repo.list_governance_decisions()]
    return {
        "auto_approval_enabled": False,
        "persistence": "database",
        "total_models": len(models),
        "models": models,
        "persisted_decisions": decisions,
    }


@router.post(
    "/models",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    summary="Register a persisted model manifest in RESEARCH state",
)
def register_model(
    payload: RegisterModelRequest,
    user: TokenPayload | None = Depends(require_roles(UserRole.ADMIN, UserRole.RESEARCHER)),
    registry: PersistentGovernanceService = Depends(get_governance_registry),
) -> dict:
    actor = user.username if user else payload.actor
    try:
        manifest = registry.register(
            model_id=payload.model_id,
            track=payload.track,
            model_name=payload.model_name,
            model_type=payload.model_type,
            model_version=payload.model_version,
            dataset_version=payload.dataset_version,
            feature_version=payload.feature_version,
            target_definition=payload.target_definition,
            training_period=payload.training_period,
            validation_period=payload.validation_period,
            validation_report_ref=payload.validation_report_ref,
            manifest=payload.manifest,
            metrics=payload.metrics,
            limitations=payload.limitations,
            actor=actor,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"model": manifest.model_dump(mode="json")}


@router.post(
    "/models/{model_id}/transition",
    dependencies=[Depends(verify_api_key)],
    summary="Transition a persisted model state with human approver rationale",
)
def transition_model(
    model_id: str,
    payload: TransitionModelRequest,
    user: TokenPayload | None = Depends(require_roles(UserRole.ADMIN, UserRole.RESEARCHER)),
    registry: PersistentGovernanceService = Depends(get_governance_registry),
) -> dict:
    if (
        payload.target_state == "APPROVED_FOR_PAPER_TRADING"
        and user is not None
        and user.role != UserRole.ADMIN
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ADMIN role may approve a model for paper trading.",
        )
    try:
        updated = registry.transition(
            model_id,
            payload.target_state,
            approver=user.username if user else payload.approver,
            approver_role=user.role.value if user else "ADMIN",
            rationale=payload.rationale,
            holdout_exposed=payload.holdout_exposed,
            rejection_reason=payload.rejection_reason,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"model": updated.model_dump(mode="json")}
