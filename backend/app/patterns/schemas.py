"""Typed schemas for Phase 8 market regimes, patterns, interactions, decay, anomalies, and advice."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class MarketRegimeLabel(StrEnum):
    BULL_TRENDING = "bull_trending"
    BEAR_TRENDING = "bear_trending"
    SIDEWAYS_RANGING = "sideways_ranging"
    HIGH_VOLATILITY = "high_volatility"
    LOW_VOLATILITY = "low_volatility"
    HIGH_CORRELATION = "high_correlation"
    LOW_CORRELATION = "low_correlation"
    HIGH_DISPERSION = "high_dispersion"
    LOW_DISPERSION = "low_dispersion"
    TRANSITION = "transition"
    MARKET_STRESS = "market_stress"
    UNCERTAIN = "uncertain"


class RegimeAssignment(BaseModel):
    timestamp: str
    track: str
    primary_regime: MarketRegimeLabel
    probabilities: dict[str, float]
    confidence: float = Field(ge=0.0, le=1.0)
    is_uncertain: bool = False
    is_transition: bool = False
    contributing_features: dict[str, float | None] = Field(default_factory=dict)
    explanation: str


class DiscoveredPattern(BaseModel):
    pattern_id: str
    track: str
    name: str
    definition: str
    detection_method: str
    required_inputs: tuple[str, ...]
    time_horizon: str
    occurrence_count: int = Field(ge=0)
    conditional_mean_outcome: float | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    statistical_reliable: bool = False
    oos_validated: bool = False
    limitations: str


class FactorInteractionReport(BaseModel):
    track: str
    as_of: str
    pairwise_pearson: dict[str, dict[str, float | None]]
    pairwise_spearman: dict[str, dict[str, float | None]]
    redundant_pairs: list[dict[str, Any]]
    sample_size: int
    caveat: str = "Correlation does not imply causation."


class SignalDecayReport(BaseModel):
    factor_or_strategy_id: str
    track: str
    recent_ic: float | None
    historical_ic: float | None
    decay_pct: float | None
    estimated_half_life_periods: float | None
    statistically_meaningful: bool
    alert_level: str  # "OK", "WATCH", "DECAY_ALERT"
    proxy_crowding_warning: str | None = None
    explanation: str


class AnomalyEvent(BaseModel):
    timestamp: str
    track: str
    symbol: str | None = None
    anomaly_type: str
    source_kind: str  # "market_anomaly" or "data_quality_anomaly"
    severity: str  # "low", "medium", "high"
    score: float
    explanation: str


class StrategySuitabilityRecord(BaseModel):
    strategy_id: str
    track: str
    regime: str
    compatibility_score: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    historical_sample_size: int = Field(ge=0)
    supporting_patterns: list[str] = Field(default_factory=list)
    conflicting_signals: list[str] = Field(default_factory=list)
    risk_warnings: list[str] = Field(default_factory=list)
    research_only: bool = True


class AdaptiveSuggestion(BaseModel):
    suggestion_id: str
    track: str
    category: str
    summary: str
    evidence: dict[str, Any]
    requires_manual_approval: bool = True
    auto_applied: bool = False
    created_at: datetime
