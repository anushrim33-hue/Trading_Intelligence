"""Consistent explanation envelope across all Phase 8 pattern intelligence outputs."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class PatternIntelligenceExplanation(BaseModel):
    track: str
    kind: str  # regime, pattern, interaction, decay, crowding, suitability, adaptive
    entity_id: str
    summary: str
    supporting_evidence: dict[str, Any] = Field(default_factory=dict)
    conflicting_signals: list[str] = Field(default_factory=list)
    confidence: float | None = None
    limitations: list[str] = Field(default_factory=list)


def build_pattern_explanation(
    *,
    track: str,
    kind: str,
    entity_id: str,
    summary: str,
    supporting_evidence: dict[str, Any] | None = None,
    conflicting_signals: list[str] | None = None,
    confidence: float | None = None,
    limitations: list[str] | None = None,
) -> PatternIntelligenceExplanation:
    return PatternIntelligenceExplanation(
        track=track,
        kind=kind,
        entity_id=entity_id,
        summary=summary,
        supporting_evidence=supporting_evidence or {},
        conflicting_signals=conflicting_signals or [],
        confidence=confidence,
        limitations=limitations or [],
    )
