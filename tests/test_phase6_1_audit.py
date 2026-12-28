"""Phase 6.1 technical audit regression tests for Track B intraday alpha & labels.

Synthetic temporary fixtures only.
"""

from __future__ import annotations

import pandas as pd

from app.intraday.alpha.momentum import compute_intraday_momentum_factors
from app.intraday.alpha.normalization import normalize_intraday_factor
from app.intraday.alpha.registry import DEFAULT_INTRADAY_REGISTRY
from app.intraday.alpha.scoring import compute_intraday_alpha_scores
from app.intraday.data.schemas import IntradayBarTimestampMode, IntradayInterval
from app.intraday.data.timestamps import normalize_bar_timestamps
from app.intraday.labels.horizons import build_intraday_horizon_labels


def test_horizons_missing_bar_gap_returns_nan_not_shifted_horizon() -> None:
    starts = pd.date_range("2025-01-02 09:15", periods=10, freq="5min", tz="Asia/Kolkata")
    # Drop bar 2 to create a 5m gap inside the 15m horizon
    starts = starts.delete(2)
    raw = pd.DataFrame(
        {
            "symbol": ["AAA"] * len(starts),
            "timestamp": starts,
            "open": [100.0] * len(starts),
            "high": [101.0] * len(starts),
            "low": [99.0] * len(starts),
            "close": [100.0 + i for i in range(len(starts))],
            "volume": [1000.0] * len(starts),
        }
    )
    bars = normalize_bar_timestamps(raw, interval=IntradayInterval.MIN_5, mode=IntradayBarTimestampMode.BAR_START)
    lbl = build_intraday_horizon_labels(bars, interval=IntradayInterval.MIN_5, horizon_minutes=15)
    # Row 0 entry is bar 1 (09:20-09:25); shifting +3 lands 20m later instead of 15m -> MUST be NaN
    assert pd.isna(lbl.iloc[0]["gross_return"])
    assert pd.isna(lbl.iloc[0]["excess_return"])


def test_horizons_missing_benchmark_does_not_fallback_to_raw_gross_return() -> None:
    starts = pd.date_range("2025-01-02 09:15", periods=10, freq="5min", tz="Asia/Kolkata")
    raw = pd.DataFrame(
        {
            "symbol": ["AAA"] * len(starts),
            "timestamp": starts,
            "open": [100.0] * len(starts),
            "high": [101.0] * len(starts),
            "low": [99.0] * len(starts),
            "close": [100.0 + i for i in range(len(starts))],
            "volume": [1000.0] * len(starts),
        }
    )
    bars = normalize_bar_timestamps(raw, interval=IntradayInterval.MIN_5, mode=IntradayBarTimestampMode.BAR_START)
    # Benchmark only has bar 0..2 -> missing exit bar for row 0
    idx_bars = bars.iloc[:3].copy()
    idx_bars["symbol"] = "NIFTY"

    lbl = build_intraday_horizon_labels(
        bars, interval=IntradayInterval.MIN_5, horizon_minutes=15, index_bars_df=idx_bars
    )
    assert pd.notna(lbl.iloc[0]["gross_return"])
    assert pd.isna(lbl.iloc[0]["benchmark_return"])
    assert pd.isna(lbl.iloc[0]["excess_return"])


def test_momentum_vwap_is_scoped_to_latest_session_only() -> None:
    d1 = pd.date_range("2025-01-02 09:15", periods=5, freq="5min", tz="Asia/Kolkata")
    d2 = pd.date_range("2025-01-03 09:15", periods=5, freq="5min", tz="Asia/Kolkata")
    # Day 1 at huge price 1000.0; Day 2 flat at 100.0 -> Day 2 VWAP must be 100.0 (deviation == 0.0)
    raw = pd.DataFrame(
        {
            "symbol": ["AAA"] * 10,
            "timestamp": list(d1) + list(d2),
            "open": [1000.0] * 5 + [100.0] * 5,
            "high": [1000.0] * 5 + [100.0] * 5,
            "low": [1000.0] * 5 + [100.0] * 5,
            "close": [1000.0] * 5 + [100.0] * 5,
            "volume": [10000.0] * 5 + [1000.0] * 5,
        }
    )
    bars = normalize_bar_timestamps(raw, interval=IntradayInterval.MIN_5, mode=IntradayBarTimestampMode.BAR_START)
    res = compute_intraday_momentum_factors(bars, bars["bar_end"].max())
    i04_val = float(res["I04"].data.loc[0, "value"])
    assert abs(i04_val) < 1e-9


def test_scoring_no_silent_redistribution_and_zero_mad_safety() -> None:
    spec = DEFAULT_INTRADAY_REGISTRY.get("I01")
    const_df = pd.DataFrame({"symbol": ["A", "B", "C"], "value": [1.0, 1.0, 1.0]})
    norm = normalize_intraday_factor(const_df, spec)
    assert norm["normalized_z"].isna().all()

    only_one = {"I01": pd.DataFrame({"symbol": ["A"], "normalized_z": [2.0]})}
    scores = compute_intraday_alpha_scores(only_one, ["A"], min_coverage=0.50)
    assert scores.iloc[0]["status"] == "BLOCKED_LOW_COVERAGE"
    assert pd.isna(scores.iloc[0]["composite_alpha"])
    assert abs(float(scores.iloc[0]["raw_composite_unblocked"]) - (0.025 * 2.0)) < 1e-9
