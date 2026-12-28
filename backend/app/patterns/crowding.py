"""Honest proxy-based factor crowding analyzer (no direct positioning data fabricated)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CrowdingProxyReport(BaseModel):
    track: str
    entity_id: str
    crowding_proxy_score: float = Field(ge=0.0, le=1.0)
    level: str  # "LOW", "ELEVATED", "HIGH_PROXY_RISK"
    components: dict[str, float | None]
    caveat: str = (
        "Proxy-based crowding estimate only. Direct institutional positioning "
        "and fund-flow ownership data are not available."
    )


def analyze_crowding_proxies(
    *,
    track: str,
    entity_id: str,
    avg_factor_correlation: float | None = None,
    turnover_ratio: float | None = None,
    signal_overlap_ratio: float | None = None,
    ic_decay_pct: float | None = None,
    cost_sensitivity_bps: float | None = None,
) -> CrowdingProxyReport:
    """Combine available proxy indicators into a bounded crowding risk score in [0, 1]."""
    parts: list[float] = []
    if avg_factor_correlation is not None:
        parts.append(min(1.0, max(0.0, abs(avg_factor_correlation))))
    if turnover_ratio is not None:
        parts.append(min(1.0, max(0.0, (turnover_ratio - 1.0) / 2.0)))
    if signal_overlap_ratio is not None:
        parts.append(min(1.0, max(0.0, signal_overlap_ratio)))
    if ic_decay_pct is not None:
        parts.append(min(1.0, max(0.0, ic_decay_pct / 100.0)))
    if cost_sensitivity_bps is not None:
        parts.append(min(1.0, max(0.0, cost_sensitivity_bps / 50.0)))

    score = round(sum(parts) / len(parts), 4) if parts else 0.0
    level = "HIGH_PROXY_RISK" if score >= 0.70 else "ELEVATED" if score >= 0.45 else "LOW"
    return CrowdingProxyReport(
        track=track,
        entity_id=entity_id,
        crowding_proxy_score=score,
        level=level,
        components={
            "avg_factor_correlation": avg_factor_correlation,
            "turnover_ratio": turnover_ratio,
            "signal_overlap_ratio": signal_overlap_ratio,
            "ic_decay_pct": ic_decay_pct,
            "cost_sensitivity_bps": cost_sensitivity_bps,
        },
    )
