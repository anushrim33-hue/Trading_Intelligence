"""Research-only strategy-regime compatibility & adaptive intelligence suggestions."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.patterns.schemas import AdaptiveSuggestion, StrategySuitabilityRecord


def score_strategy_regime_compatibility(
    *,
    strategy_id: str,
    track: str,
    regime: str,
    historical_regime_returns: list[float],
    allowed_regimes: set[str],
) -> StrategySuitabilityRecord:
    """Compute research-only strategy-regime compatibility score with sample-size honesty."""
    n = len(historical_regime_returns)
    in_allowed = regime in allowed_regimes
    mean_ret = sum(historical_regime_returns) / n if n > 0 else 0.0
    score = (0.5 if in_allowed else 0.1) + (0.3 if mean_ret > 0 else 0.0) + min(0.2, n / 100.0)
    score = round(min(1.0, max(0.0, score)), 4)
    conf = round(min(1.0, n / 50.0), 4)

    warnings: list[str] = []
    if n < 20:
        warnings.append("SMALL_SAMPLE_WARNING: historical regime evidence < 20 observations.")
    if not in_allowed:
        warnings.append("REGIME_OUTSIDE_STRATEGY_SPEC")

    return StrategySuitabilityRecord(
        strategy_id=strategy_id,
        track=track,
        regime=regime,
        compatibility_score=score,
        confidence=conf,
        historical_sample_size=n,
        supporting_patterns=["REGIME_ALIGNED"] if in_allowed else [],
        conflicting_signals=["NEGATIVE_REGIME_MEAN"] if (n > 0 and mean_ret < 0) else [],
        risk_warnings=warnings,
        research_only=True,
    )


def create_adaptive_suggestion(
    *,
    track: str,
    category: str,
    summary: str,
    evidence: dict,
) -> AdaptiveSuggestion:
    """Emit a research-only adaptive suggestion — NEVER auto-applied."""
    return AdaptiveSuggestion(
        suggestion_id=uuid.uuid4().hex[:12],
        track=track,
        category=category,
        summary=summary,
        evidence=evidence,
        requires_manual_approval=True,
        auto_applied=False,
        created_at=datetime.now(timezone.utc),
    )
