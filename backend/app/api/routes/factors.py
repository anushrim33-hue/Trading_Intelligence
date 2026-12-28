"""Read-only Factor Laboratory routes exposing Track A (F01-F50) and Track B (I01-I50)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.intraday.alpha.registry import INTRADAY_FACTOR_SPECS
from app.intraday.alpha.schemas import INTRADAY_CATEGORY_WEIGHTS
from app.positional.factors.registry import DEFAULT_REGISTRY
from app.positional.factors.schemas import CATEGORY_WEIGHTS

router = APIRouter(prefix="/factors", tags=["factors"])


@router.get("/positional", summary="List approved 50 positional factors (Track A)")
def list_positional_factors(category: str | None = Query(default=None)) -> dict:
    items = []
    all_factors = DEFAULT_REGISTRY.all()
    for f in all_factors:
        if category and f.category.value != category:
            continue
        items.append(
            {
                "factor_id": f.factor_id,
                "factor_number": f.factor_number,
                "factor_name": f.factor_name,
                "category": f.category.value,
                "weight": f.weight,
                "weight_pct": round(f.weight * 100.0, 2),
                "formula_summary": f.formula_summary,
                "required_datasets": list(f.required_datasets),
                "required_columns": list(f.required_columns),
                "lookback_period": f.lookback_period,
                "direction": f.direction.value,
                "sector_relative": f.sector_relative,
                "is_specialist": f.is_specialist,
                "calculation_status": f.calculation_status.value,
                "identity_weight_approval": f.identity_weight_approval.value,
                "formula_approval": f.formula_approval.value,
                "gate_type": f.gate_type,
                "caveat": f.caveat,
            }
        )
    return {
        "track": "positional",
        "total_factors": len(all_factors),
        "filtered_count": len(items),
        "category_weights": {k.value: round(v * 100.0, 2) for k, v in CATEGORY_WEIGHTS.items()},
        "factors": items,
    }


@router.get("/intraday", summary="List independent 50 intraday factors (Track B)")
def list_intraday_factors(category: str | None = Query(default=None)) -> dict:
    items = []
    for f in INTRADAY_FACTOR_SPECS:
        if category and f.category.value != category:
            continue
        items.append(
            {
                "factor_id": f.factor_id,
                "factor_number": f.factor_number,
                "name": f.name,
                "category": f.category.value,
                "weight": f.weight,
                "weight_pct": round(f.weight * 100.0, 2),
                "formula": f.formula,
                "required_inputs": list(f.required_inputs),
                "lookback_bars": f.lookback_bars,
                "direction": f.direction.value,
                "ohlcv_sufficient": f.ohlcv_sufficient,
                "availability_status": f.availability_status.value,
            }
        )
    return {
        "track": "intraday",
        "total_factors": len(INTRADAY_FACTOR_SPECS),
        "filtered_count": len(items),
        "category_weights": {k.value: round(v * 100.0, 2) for k, v in INTRADAY_CATEGORY_WEIGHTS.items()},
        "factors": items,
    }


@router.get("/{track}/{factor_id}", summary="Get a single factor specification")
def get_factor_detail(track: str, factor_id: str) -> dict:
    fid = factor_id.strip().upper()
    if track == "positional":
        for f in DEFAULT_REGISTRY.all():
            if f.factor_id == fid:
                return {"track": "positional", "factor": f.model_dump(mode="json")}
        raise HTTPException(status_code=404, detail=f"Positional factor '{fid}' not found.")
    if track == "intraday":
        for f in INTRADAY_FACTOR_SPECS:
            if f.factor_id == fid:
                return {"track": "intraday", "factor": f.model_dump(mode="json")}
        raise HTTPException(status_code=404, detail=f"Intraday factor '{fid}' not found.")
    raise HTTPException(status_code=400, detail="track must be 'positional' or 'intraday'.")
