"""Phase 11.9 — Predictive Research Intelligence & Dataset Engineering API routes."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.api.deps import get_workspace_repo
from app.research.dataset_engine import (
    build_exploratory_track_a_dataset,
    get_all_fingerprints,
    get_canonical_fingerprint,
    get_research_datasets_inventory,
    get_research_readiness_summary,
    get_trading_dates,
)
from app.research.feature_catalog import (
    FEATURE_SET_VERSION,
    TRACK_A_FEATURE_CATALOG,
    TRACK_B_INTRADAY_FEATURE_SPEC,
)
from app.research.target_engine import TARGET_DEFINITIONS, TARGET_VERSION
from app.research.walk_forward import generate_walk_forward_folds
from app.shared.db.workspace_repo import WorkspaceRepository

router = APIRouter(prefix="/research", tags=["research"])


class BuildExploratoryRequest(BaseModel):
    symbols: list[str] | None = None
    max_symbols: int = Field(default=25, ge=1, le=200)
    write_parquet: bool = False


@router.get("/readiness", summary="Phase 11.9 predictive research readiness & blockers")
def get_readiness() -> dict[str, Any]:
    return get_research_readiness_summary()


@router.get("/datasets", summary="List Track A & B predictive research datasets and eligibility")
def list_datasets() -> dict[str, Any]:
    items = get_research_datasets_inventory()
    fps = get_all_fingerprints()
    return {
        "total": len(items),
        "source_data_fingerprint": fps["source_data_fingerprint"],
        "feature_configuration_fingerprint": fps["feature_configuration_fingerprint"],
        "target_configuration_fingerprint": fps["target_configuration_fingerprint"],
        "dataset_fingerprint": fps["source_data_fingerprint"],
        "items": items,
    }


@router.get("/features", summary="List documented Track A daily features and Track B specs")
def list_features() -> dict[str, Any]:
    return {
        "feature_set_version": FEATURE_SET_VERSION,
        "track_a_count": len(TRACK_A_FEATURE_CATALOG),
        "track_a": TRACK_A_FEATURE_CATALOG,
        "track_b_status": "BLOCKED",
        "track_b": TRACK_B_INTRADAY_FEATURE_SPEC,
    }


@router.get("/targets", summary="List Track A & Track B target definitions")
def list_targets() -> dict[str, Any]:
    return {
        "target_version": TARGET_VERSION,
        "total": len(TARGET_DEFINITIONS),
        "items": TARGET_DEFINITIONS,
    }


@router.get("/validation/folds", summary="Generate deterministic chronological walk-forward folds")
def get_validation_folds(
    mode: Literal["expanding", "rolling"] = Query("expanding"),
    train_days: int = Query(756, ge=20, le=2000),
    val_days: int = Query(126, ge=5, le=500),
    test_days: int = Query(126, ge=5, le=500),
    purge_days: int = Query(20, ge=0, le=120),
    step_days: int = Query(126, ge=1, le=500),
) -> dict[str, Any]:
    dates = get_trading_dates()
    if not dates:
        raise HTTPException(status_code=503, detail="Benchmark trading dates unavailable.")
    plan = generate_walk_forward_folds(
        dates,
        mode=mode,
        train_days=train_days,
        val_days=val_days,
        test_days=test_days,
        purge_days=purge_days,
        step_days=step_days,
        dataset_fingerprint=get_canonical_fingerprint(),
    )
    return plan.model_dump(mode="json")


@router.get("/experiments", summary="List persisted experiments from existing WorkspaceRepository")
def list_research_experiments(
    limit: int = Query(50, ge=1, le=200),
    repo: WorkspaceRepository = Depends(get_workspace_repo),
) -> dict[str, Any]:
    items = repo.list_experiments()[:limit]
    return {
        "total": len(items),
        "dataset_fingerprint": get_canonical_fingerprint(),
        "items": [i.model_dump(mode="json") for i in items],
    }


@router.get("/blockers", summary="List active research blockers derived live from Phase 11.8 governance")
def list_research_blockers() -> dict[str, Any]:
    s = get_research_readiness_summary()
    return {
        "total": len(s["blockers"]),
        "overall_status": s["overall_status"],
        "blockers": s["blockers"],
    }


@router.post("/datasets/exploratory/build", summary="Build exploratory unadjusted Track A dataset")
def build_exploratory_dataset(payload: BuildExploratoryRequest) -> dict[str, Any]:
    try:
        return build_exploratory_track_a_dataset(
            symbols=payload.symbols,
            max_symbols=payload.max_symbols,
            write_parquet=payload.write_parquet,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
