"""Stable registry of pattern IDs and metadata across Track A and Track B."""

from __future__ import annotations

from pydantic import BaseModel


class PatternMetadata(BaseModel):
    pattern_id: str
    name: str
    applicable_tracks: tuple[str, ...]
    required_inputs: tuple[str, ...]
    detection_method: str
    limitations: str


PATTERN_METADATA_TABLE: tuple[PatternMetadata, ...] = (
    PatternMetadata(
        pattern_id="PAT_VOL_CONTRACTION",
        name="Volatility Contraction",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("returns",),
        detection_method="rolling_vol_ratio",
        limitations="Requires OOS validation before treating as predictive.",
    ),
    PatternMetadata(
        pattern_id="PAT_VOL_EXPANSION",
        name="Volatility Expansion",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("returns",),
        detection_method="rolling_vol_ratio",
        limitations="Requires OOS validation before treating as predictive.",
    ),
    PatternMetadata(
        pattern_id="PAT_MOM_EXHAUSTION",
        name="Momentum Exhaustion",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("returns",),
        detection_method="extreme_return_deceleration",
        limitations="Extreme moves may persist during strong trends.",
    ),
    PatternMetadata(
        pattern_id="PAT_PRICE_REVERSAL",
        name="Price Reversal",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("returns",),
        detection_method="sign_flip_after_run",
        limitations="Sensitive to noise and transaction costs.",
    ),
    PatternMetadata(
        pattern_id="PAT_GAP_MOVE",
        name="Gap Detection",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("open", "prev_close"),
        detection_method="robust_gap_ratio",
        limitations="Unadjusted corporate actions can mimic price gaps.",
    ),
    PatternMetadata(
        pattern_id="PAT_BREADTH_DIVERGENCE",
        name="Breadth Divergence",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("index_return", "breadth_delta"),
        detection_method="sign_divergence",
        limitations="Proxy depends on universe completeness.",
    ),
    PatternMetadata(
        pattern_id="PAT_SECTOR_ROTATION",
        name="Sector Rotation",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("sector_returns",),
        detection_method="leader_rank_change",
        limitations="High turnover risk if acted on naively.",
    ),
    PatternMetadata(
        pattern_id="PAT_CORR_BREAKDOWN",
        name="Correlation Breakdown",
        applicable_tracks=("positional", "intraday"),
        required_inputs=("series_a", "series_b"),
        detection_method="rolling_correlation_shift",
        limitations="Correlation != causation; unstable in short windows.",
    ),
)


class PatternRegistry:
    """Immutable lookup for stable pattern IDs."""

    def __init__(self, items: tuple[PatternMetadata, ...] = PATTERN_METADATA_TABLE) -> None:
        self._by_id = {p.pattern_id: p for p in items}
        if len(self._by_id) != len(items):
            raise ValueError("Duplicate pattern_id entries in PatternRegistry.")

    def all(self) -> tuple[PatternMetadata, ...]:
        return tuple(self._by_id.values())

    def get(self, pattern_id: str) -> PatternMetadata:
        return self._by_id[pattern_id]


DEFAULT_PATTERN_REGISTRY = PatternRegistry()
