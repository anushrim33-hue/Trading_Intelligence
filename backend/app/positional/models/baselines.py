"""Baseline positional models reusing the approved Phase 2 50-factor engine."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.registry import DEFAULT_REGISTRY, FactorRegistry
from app.positional.factors.schemas import ControlGateResult
from app.positional.factors.scoring import compute_symbol_scores


def add_cross_sectional_ranks(df: pd.DataFrame, score_col: str) -> pd.DataFrame:
    """Attach 1-based descending rank and percentile (0..1) while preserving NaN."""
    out = df.copy()
    scores = pd.to_numeric(out[score_col], errors="coerce")
    out["cross_sectional_rank"] = scores.rank(ascending=False, method="min")
    out["cross_sectional_percentile"] = scores.rank(ascending=True, pct=True)
    return out


class FixedWeightBaselineModel:
    """Baseline A: existing approved fixed-weight 50-factor score."""

    model_name = "fixed_weight_50_factor_baseline"
    model_version = "1.0.0"

    def __init__(
        self,
        *,
        registry: FactorRegistry = DEFAULT_REGISTRY,
        min_coverage: float = 0.60,
    ) -> None:
        self.registry = registry
        self.min_coverage = min_coverage

    def predict(
        self,
        normalized_factors: dict[str, pd.DataFrame],
        symbols: list[str],
        *,
        gate_results_by_symbol: dict[str, list[ControlGateResult]] | None = None,
    ) -> pd.DataFrame:
        scores = compute_symbol_scores(
            normalized_factors,
            symbols,
            registry=self.registry,
            gate_results_by_symbol=gate_results_by_symbol,
            min_coverage=self.min_coverage,
        )
        return add_cross_sectional_ranks(scores, score_col="composite_score")


class PlainMomentum12_1Baseline:
    """Baseline B: plain 12-1 month momentum cross-sectional ranking baseline."""

    model_name = "plain_momentum_12_1_baseline"
    model_version = "1.0.0"

    def predict(self, prices_df: pd.DataFrame, as_of: str | pd.Timestamp) -> pd.DataFrame:
        cutoff = pd.Timestamp(as_of)
        if cutoff.tzinfo is None:
            cutoff = cutoff.tz_localize("UTC")
        else:
            cutoff = cutoff.tz_convert("UTC")

        work = prices_df.copy()
        work["symbol"] = work["symbol"].astype(str).str.strip().str.upper()
        work["timestamp"] = pd.to_datetime(work["timestamp"], utc=True, errors="coerce")
        work = work.loc[work["timestamp"].notna() & (work["timestamp"] <= cutoff)]
        work = work.sort_values(["symbol", "timestamp"], kind="mergesort")

        rows = []
        for sym, grp in work.groupby("symbol", sort=True):
            if len(grp) < 253 or grp["close"].iloc[-253] <= 0:
                val = np.nan
            else:
                val = float((grp["close"].iloc[-22] / grp["close"].iloc[-253]) - 1.0)
            rows.append({"symbol": sym, "momentum_12_1": val})

        out = pd.DataFrame(rows)
        return add_cross_sectional_ranks(out, score_col="momentum_12_1")
