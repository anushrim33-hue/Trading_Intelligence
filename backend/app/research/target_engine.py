"""Phase 11.9 — Separate Target Generation Module (Track A & Track B).

Target values are computed strictly in isolation from the feature matrix and
incomplete forward horizons are explicitly excluded from supervised labels.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

TARGET_VERSION = "track_a_fwd20d_v1"
DEFAULT_HORIZON_DAYS = 20
DEFAULT_OUTPERF_THRESHOLD = 0.0

TARGET_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "fwd_ret_20d",
        "track": "TRACK_A_POSITIONAL",
        "horizon": "20 trading days",
        "definition": "(close[t+20] / close[t]) - 1",
        "status": "EXPLORATORY_UNADJUSTED_ONLY",
        "note": "Requires verified corporate-action adjusted prices before production ML training.",
    },
    {
        "name": "bench_fwd_ret_20d",
        "track": "TRACK_A_POSITIONAL",
        "horizon": "20 trading days",
        "definition": "(nifty500_tri[t+20] / nifty500_tri[t]) - 1",
        "status": "ACTIVE_BENCHMARK",
        "note": "Derived from official Nifty 500 Total Returns Index CSVs (2017–2026).",
    },
    {
        "name": "rel_ret_20d",
        "track": "TRACK_A_POSITIONAL",
        "horizon": "20 trading days",
        "definition": "fwd_ret_20d - bench_fwd_ret_20d",
        "status": "EXPLORATORY_UNADJUSTED_ONLY",
        "note": "Research label only — NOT a BUY/SELL investment recommendation.",
    },
    {
        "name": "outperf_label_20d",
        "track": "TRACK_A_POSITIONAL",
        "horizon": "20 trading days",
        "definition": "1 if rel_ret_20d > 0.0 else 0 (NaN when incomplete)",
        "status": "EXPLORATORY_UNADJUSTED_ONLY",
        "note": "Binary relative outperformance research target; threshold=0.0 documented explicitly.",
    },
    {
        "name": "intraday_fwd_15m",
        "track": "TRACK_B_INTRADAY",
        "horizon": "15 minutes",
        "definition": "(close[t+15m] / close[t]) - 1",
        "status": "BLOCKED",
        "note": "No genuine historical 1m/5m market data exists in repository.",
    },
    {
        "name": "intraday_fwd_30m",
        "track": "TRACK_B_INTRADAY",
        "horizon": "30 minutes",
        "definition": "(close[t+30m] / close[t]) - 1",
        "status": "BLOCKED",
        "note": "No genuine historical 1m/5m market data exists in repository.",
    },
    {
        "name": "intraday_fwd_60m",
        "track": "TRACK_B_INTRADAY",
        "horizon": "60 minutes",
        "definition": "(close[t+60m] / close[t]) - 1",
        "status": "BLOCKED",
        "note": "No genuine historical 1m/5m market data exists in repository.",
    },
]


def generate_track_a_targets(
    stock_df: pd.DataFrame,
    benchmark_df: pd.DataFrame,
    *,
    horizon_days: int = DEFAULT_HORIZON_DAYS,
    outperf_threshold: float = DEFAULT_OUTPERF_THRESHOLD,
) -> pd.DataFrame:
    """Attach isolated forward-return research targets to a single stock's daily frame.

    The final `horizon_days` observations have `target_complete = False` and NaN
    labels so incomplete windows are never treated as valid supervised labels.
    """
    if horizon_days <= 0:
        raise ValueError("horizon_days must be positive.")

    df = stock_df.sort_values("trade_date").copy().reset_index(drop=True)
    close = df["close"].astype(float)
    df["target_end_date"] = df["trade_date"].shift(-horizon_days)
    df["fwd_ret_20d"] = close.shift(-horizon_days) / close.replace(0.0, np.nan) - 1.0

    b = benchmark_df[["trade_date", "bench_close"]].copy().sort_values("trade_date").reset_index(drop=True)
    b["bench_fwd_ret_20d"] = (
        b["bench_close"].shift(-horizon_days) / b["bench_close"].replace(0.0, np.nan) - 1.0
    )
    df = df.merge(b[["trade_date", "bench_fwd_ret_20d"]], on="trade_date", how="left")

    df["rel_ret_20d"] = df["fwd_ret_20d"] - df["bench_fwd_ret_20d"]
    df["target_complete"] = (
        df["target_end_date"].notna()
        & df["fwd_ret_20d"].notna()
        & df["bench_fwd_ret_20d"].notna()
    )
    df["outperf_label_20d"] = np.where(
        df["target_complete"],
        (df["rel_ret_20d"] > outperf_threshold).astype(float),
        np.nan,
    )
    df["target_version"] = TARGET_VERSION
    return df
