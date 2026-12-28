"""Typed schemas for Track B Intraday 50-Factor Alpha Engine (independent of Track A)."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

import pandas as pd
from pydantic import BaseModel, Field

INTRADAY_REGISTRY_VERSION = "1.0.0-phase6-proposed"
INTRADAY_FORMULA_VERSION = "1.0.0-proposed"


class IntradayFactorCategory(StrEnum):
    """Seven approved candidate intraday factor categories."""

    MOMENTUM = "IMOM"  # 10 factors, 25%
    VOLUME = "IVOL"  # 10 factors, 20%
    VOLATILITY = "IRISK"  # 8 factors, 15%
    MICROSTRUCTURE = "IMIC"  # 8 factors, 15%
    RELATIVE_STRENGTH = "IRS"  # 6 factors, 10%
    TIME_OF_DAY = "ITOD"  # 4 factors, 10%
    REGIME = "IREG"  # 4 factors, 5%


INTRADAY_CATEGORY_WEIGHTS: dict[IntradayFactorCategory, float] = {
    IntradayFactorCategory.MOMENTUM: 0.25,
    IntradayFactorCategory.VOLUME: 0.20,
    IntradayFactorCategory.VOLATILITY: 0.15,
    IntradayFactorCategory.MICROSTRUCTURE: 0.15,
    IntradayFactorCategory.RELATIVE_STRENGTH: 0.10,
    IntradayFactorCategory.TIME_OF_DAY: 0.10,
    IntradayFactorCategory.REGIME: 0.05,
}


class IntradayFactorDirection(StrEnum):
    HIGHER_IS_BETTER = "higher_is_better"
    LOWER_IS_BETTER = "lower_is_better"
    NEUTRAL = "neutral"


class IntradayCalcStatus(StrEnum):
    COMPUTED = "COMPUTED"
    NOT_AVAILABLE = "NOT_AVAILABLE"
    INSUFFICIENT_HISTORY = "INSUFFICIENT_HISTORY"


class IntradayFactorSpec(BaseModel):
    """Registry definition for one candidate intraday factor."""

    factor_id: str
    factor_number: int = Field(ge=1, le=50)
    name: str
    category: IntradayFactorCategory
    weight: float = Field(ge=0.0, le=1.0)
    formula: str
    required_inputs: tuple[str, ...]
    lookback_bars: str
    supported_intervals: tuple[str, ...] = ("1m", "5m")
    direction: IntradayFactorDirection
    normalization: str = "robust_median_mad_clip_3"
    missing_policy: str = "preserve_nan"
    pit_requirement: str = "is_complete == True AND bar_end <= as_of AND available_at <= as_of"
    ohlcv_sufficient: bool = True
    availability_status: IntradayCalcStatus = IntradayCalcStatus.COMPUTED


class IntradayFactorResult(BaseModel):
    model_config = {"arbitrary_types_allowed": True}

    factor_id: str
    status: IntradayCalcStatus
    data: pd.DataFrame
    reason: str | None = None


class IntradayGateResult(BaseModel):
    gate_id: str
    gate_name: str
    passed: bool
    reason: str
    value: float | None = None


class IntradayAlphaExplanation(BaseModel):
    symbol: str
    as_of: str
    composite_alpha: float | None
    coverage_pct: float
    status: str
    category_scores: dict[str, float | None]
    strongest_positive: list[dict[str, Any]]
    strongest_negative: list[dict[str, Any]]
    missing_factors: list[str]
    gates: list[IntradayGateResult]
    confidence_notes: list[str]
    registry_version: str = INTRADAY_REGISTRY_VERSION
    formula_version: str = INTRADAY_FORMULA_VERSION
