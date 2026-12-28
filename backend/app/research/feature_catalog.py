"""Phase 11.9 — Point-in-Time Feature Engineering & Catalog (Track A & Track B)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

FEATURE_SET_VERSION = "track_a_daily_v1"

TRACK_A_FEATURE_CATALOG: list[dict[str, Any]] = [
    {"name": "ret_1d", "group": "Price & Return", "definition": "close / close.shift(1) - 1", "lookback_days": 1, "pit_safe": True, "missing_rule": "NaN if prior close missing or <= 0"},
    {"name": "ret_5d", "group": "Price & Return", "definition": "close / close.shift(5) - 1", "lookback_days": 5, "pit_safe": True, "missing_rule": "NaN until 6 bars available"},
    {"name": "ret_10d", "group": "Price & Return", "definition": "close / close.shift(10) - 1", "lookback_days": 10, "pit_safe": True, "missing_rule": "NaN until 11 bars available"},
    {"name": "ret_20d", "group": "Price & Return", "definition": "close / close.shift(20) - 1", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN until 21 bars available"},
    {"name": "ret_60d", "group": "Price & Return", "definition": "close / close.shift(60) - 1", "lookback_days": 60, "pit_safe": True, "missing_rule": "NaN until 61 bars available"},
    {"name": "vol_20d", "group": "Price & Return", "definition": "rolling_std(ret_1d, 20) * sqrt(252)", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN until 20 daily returns"},
    {"name": "downside_vol_20d", "group": "Price & Return", "definition": "rolling_std(min(ret_1d, 0), 20) * sqrt(252)", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN until 20 daily returns"},
    {"name": "gap_pct", "group": "Price & Return", "definition": "open / close.shift(1) - 1", "lookback_days": 1, "pit_safe": True, "missing_rule": "NaN if prior close missing"},
    {"name": "hl_range_pct", "group": "Price & Return", "definition": "(high - low) / close", "lookback_days": 0, "pit_safe": True, "missing_rule": "NaN if close <= 0"},
    {"name": "dist_high_20d", "group": "Price & Return", "definition": "close / rolling_max(high, 20) - 1", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN until 20 bars"},
    {"name": "dist_low_20d", "group": "Price & Return", "definition": "close / rolling_min(low, 20) - 1", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN until 20 bars"},
    {"name": "sma_10_ratio", "group": "Trend", "definition": "close / rolling_mean(close, 10) - 1", "lookback_days": 10, "pit_safe": True, "missing_rule": "NaN until 10 bars"},
    {"name": "sma_20_ratio", "group": "Trend", "definition": "close / rolling_mean(close, 20) - 1", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN until 20 bars"},
    {"name": "sma_50_ratio", "group": "Trend", "definition": "close / rolling_mean(close, 50) - 1", "lookback_days": 50, "pit_safe": True, "missing_rule": "NaN until 50 bars"},
    {"name": "sma_100_ratio", "group": "Trend", "definition": "close / rolling_mean(close, 100) - 1", "lookback_days": 100, "pit_safe": True, "missing_rule": "NaN until 100 bars"},
    {"name": "sma_200_ratio", "group": "Trend", "definition": "close / rolling_mean(close, 200) - 1", "lookback_days": 200, "pit_safe": True, "missing_rule": "NaN until 200 bars"},
    {"name": "sma_20_50_cross", "group": "Trend", "definition": "(sma_20 / sma_50) - 1", "lookback_days": 50, "pit_safe": True, "missing_rule": "NaN until 50 bars"},
    {"name": "rsi_14", "group": "Momentum", "definition": "Wilder RSI(14) on close", "lookback_days": 14, "pit_safe": True, "missing_rule": "NaN until 14 deltas"},
    {"name": "macd", "group": "Momentum", "definition": "EMA(12) - EMA(26)", "lookback_days": 26, "pit_safe": True, "missing_rule": "NaN until 26 bars"},
    {"name": "macd_signal", "group": "Momentum", "definition": "EMA(macd, 9)", "lookback_days": 35, "pit_safe": True, "missing_rule": "NaN until 35 bars"},
    {"name": "macd_hist", "group": "Momentum", "definition": "macd - macd_signal", "lookback_days": 35, "pit_safe": True, "missing_rule": "NaN until 35 bars"},
    {"name": "rel_vol_20d", "group": "Volume", "definition": "volume / rolling_mean(volume, 20)", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN if avg volume <= 0"},
    {"name": "vol_chg_1d", "group": "Volume", "definition": "volume / volume.shift(1) - 1", "lookback_days": 1, "pit_safe": True, "missing_rule": "NaN if prior volume <= 0"},
    {"name": "rel_ret_20d_vs_tri", "group": "Market-Relative", "definition": "ret_20d - bench_ret_20d", "lookback_days": 20, "pit_safe": True, "missing_rule": "NaN if benchmark missing"},
    {"name": "corr_60d_vs_tri", "group": "Market-Relative", "definition": "rolling_corr(ret_1d, bench_ret_1d, 60)", "lookback_days": 60, "pit_safe": True, "missing_rule": "NaN until 60 overlapping returns"},
    {"name": "beta_60d_vs_tri", "group": "Market-Relative", "definition": "rolling_cov(ret_1d, bench_ret_1d, 60) / rolling_var(bench_ret_1d, 60)", "lookback_days": 60, "pit_safe": True, "missing_rule": "NaN if benchmark variance is 0"},
]

TRACK_A_FEATURE_NAMES: list[str] = [f["name"] for f in TRACK_A_FEATURE_CATALOG]

TRACK_B_INTRADAY_FEATURE_SPEC: list[dict[str, Any]] = [
    {"name": "bar_ret_1m", "horizon": "15m/30m/60m", "status": "BLOCKED", "reason": "No genuine historical 1m/5m intraday feed in repository."},
    {"name": "vwap_dist", "horizon": "15m/30m/60m", "status": "BLOCKED", "reason": "Requires genuine intraday OHLCV bars."},
    {"name": "opening_range_breakout", "horizon": "15m/30m/60m", "status": "BLOCKED", "reason": "Requires genuine intraday session bars."},
]


def compute_daily_features(
    stock_df: pd.DataFrame,
    benchmark_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Compute strictly backward-looking Track A daily features for a single security.

    Never forward-fills future observations or replaces unavailable values with 0.
    """
    df = stock_df.sort_values("trade_date").copy().reset_index(drop=True)
    close = df["close"].astype(float)
    open_p = df["open"].astype(float)
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    vol = df["volume"].astype(float)

    prev_close = close.shift(1).replace(0.0, np.nan)
    prev_vol = vol.shift(1).replace(0.0, np.nan)

    df["ret_1d"] = close / prev_close - 1.0
    df["ret_5d"] = close / close.shift(5).replace(0.0, np.nan) - 1.0
    df["ret_10d"] = close / close.shift(10).replace(0.0, np.nan) - 1.0
    df["ret_20d"] = close / close.shift(20).replace(0.0, np.nan) - 1.0
    df["ret_60d"] = close / close.shift(60).replace(0.0, np.nan) - 1.0

    df["vol_20d"] = df["ret_1d"].rolling(20, min_periods=20).std(ddof=1) * np.sqrt(252.0)
    neg_ret = df["ret_1d"].clip(upper=0.0)
    df["downside_vol_20d"] = neg_ret.rolling(20, min_periods=20).std(ddof=1) * np.sqrt(252.0)

    df["gap_pct"] = open_p / prev_close - 1.0
    df["hl_range_pct"] = (high - low) / close.replace(0.0, np.nan)
    df["dist_high_20d"] = close / high.rolling(20, min_periods=20).max().replace(0.0, np.nan) - 1.0
    df["dist_low_20d"] = close / low.rolling(20, min_periods=20).min().replace(0.0, np.nan) - 1.0

    sma10 = close.rolling(10, min_periods=10).mean()
    sma20 = close.rolling(20, min_periods=20).mean()
    sma50 = close.rolling(50, min_periods=50).mean()
    sma100 = close.rolling(100, min_periods=100).mean()
    sma200 = close.rolling(200, min_periods=200).mean()

    df["sma_10_ratio"] = close / sma10.replace(0.0, np.nan) - 1.0
    df["sma_20_ratio"] = close / sma20.replace(0.0, np.nan) - 1.0
    df["sma_50_ratio"] = close / sma50.replace(0.0, np.nan) - 1.0
    df["sma_100_ratio"] = close / sma100.replace(0.0, np.nan) - 1.0
    df["sma_200_ratio"] = close / sma200.replace(0.0, np.nan) - 1.0
    df["sma_20_50_cross"] = sma20 / sma50.replace(0.0, np.nan) - 1.0

    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = -delta.clip(upper=0.0)
    avg_gain = gain.ewm(alpha=1.0 / 14.0, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / 14.0, min_periods=14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    rsi = rsi.where(avg_loss != 0.0, 100.0)
    rsi = rsi.where(~((avg_gain == 0.0) & (avg_loss == 0.0)), 50.0)
    df["rsi_14"] = rsi

    ema12 = close.ewm(span=12, adjust=False, min_periods=12).mean()
    ema26 = close.ewm(span=26, adjust=False, min_periods=26).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False, min_periods=9).mean()
    df["macd"] = macd
    df["macd_signal"] = macd_signal
    df["macd_hist"] = macd - macd_signal

    avg_vol20 = vol.rolling(20, min_periods=20).mean().replace(0.0, np.nan)
    df["rel_vol_20d"] = vol / avg_vol20
    df["vol_chg_1d"] = vol / prev_vol - 1.0

    if benchmark_df is not None and not benchmark_df.empty:
        b = benchmark_df[["trade_date", "bench_close"]].copy().sort_values("trade_date")
        b["bench_ret_1d"] = b["bench_close"] / b["bench_close"].shift(1).replace(0.0, np.nan) - 1.0
        b["bench_ret_20d"] = b["bench_close"] / b["bench_close"].shift(20).replace(0.0, np.nan) - 1.0
        df = df.merge(b[["trade_date", "bench_ret_1d", "bench_ret_20d"]], on="trade_date", how="left")
        df["rel_ret_20d_vs_tri"] = df["ret_20d"] - df["bench_ret_20d"]
        df["corr_60d_vs_tri"] = df["ret_1d"].rolling(60, min_periods=60).corr(df["bench_ret_1d"])
        cov60 = df["ret_1d"].rolling(60, min_periods=60).cov(df["bench_ret_1d"])
        var60 = df["bench_ret_1d"].rolling(60, min_periods=60).var(ddof=1).replace(0.0, np.nan)
        df["beta_60d_vs_tri"] = cov60 / var60
        df = df.drop(columns=["bench_ret_1d", "bench_ret_20d"])
    else:
        df["rel_ret_20d_vs_tri"] = np.nan
        df["corr_60d_vs_tri"] = np.nan
        df["beta_60d_vs_tri"] = np.nan

    df["feature_set_version"] = FEATURE_SET_VERSION
    return df
