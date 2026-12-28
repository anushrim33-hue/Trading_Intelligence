"""Research-only adaptive intelligence suggestion engine (manual approval mandatory)."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.patterns.schemas import AdaptiveSuggestion, RegimeAssignment, SignalDecayReport


def generate_adaptive_suggestions(
    *,
    track: str,
    regime: RegimeAssignment | None = None,
    decay_reports: list[SignalDecayReport] | None = None,
    pattern_instability_ids: list[str] | None = None,
) -> list[AdaptiveSuggestion]:
    """Generate evidence-backed research suggestions. NEVER auto-applies changes."""
    suggestions: list[AdaptiveSuggestion] = []
    now = datetime.now(timezone.utc)

    if regime is not None and regime.is_transition:
        suggestions.append(
            AdaptiveSuggestion(
                suggestion_id=uuid.uuid4().hex[:12],
                track=track,
                category="REGIME_TRANSITION",
                summary=f"Review strategy suitability after transition to {regime.primary_regime.value}.",
                evidence={"confidence": regime.confidence, "reason_code": "REGIME_SHIFT"},
                requires_manual_approval=True,
                auto_applied=False,
                created_at=now,
            )
        )

    for rep in decay_reports or []:
        if rep.alert_level == "DECAY_ALERT":
            suggestions.append(
                AdaptiveSuggestion(
                    suggestion_id=uuid.uuid4().hex[:12],
                    track=track,
                    category="FACTOR_DETERIORATION",
                    summary=f"Investigate statistically meaningful IC decay on {rep.factor_or_strategy_id}.",
                    evidence={
                        "recent_ic": rep.recent_ic,
                        "historical_ic": rep.historical_ic,
                        "decay_pct": rep.decay_pct,
                        "reason_code": "IC_DECAY_SIGNIFICANT",
                    },
                    requires_manual_approval=True,
                    auto_applied=False,
                    created_at=now,
                )
            )

    for pid in pattern_instability_ids or []:
        suggestions.append(
            AdaptiveSuggestion(
                suggestion_id=uuid.uuid4().hex[:12],
                track=track,
                category="PATTERN_INSTABILITY",
                summary=f"Re-validate unstable pattern {pid} out-of-sample.",
                evidence={"pattern_id": pid, "reason_code": "PATTERN_DRIFT"},
                requires_manual_approval=True,
                auto_applied=False,
                created_at=now,
            )
        )

    return suggestions
