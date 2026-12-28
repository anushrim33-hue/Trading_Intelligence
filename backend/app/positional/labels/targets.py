"""Track A positional 20-trading-day excess-return target & label builder.

Strict execution-aligned timing:
- Signal generated after close on trading day `t`.
- Entry: next trading session close, `t+1`.
- Exit: 20 trading sessions after entry, `t+21`.
- Regression target: `y_excess_return = stock_return - nifty500_tri_return`
- Classification target: `y_outperform = 1 if y_excess_return > 0 else 0`

Never uses same-close `t` execution or future information.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

ENTRY_OFFSET_DAYS = 1
HOLDING_TRADING_DAYS = 20
EXIT_OFFSET_DAYS = ENTRY_OFFSET_DAYS + HOLDING_TRADING_DAYS  # 21


def build_20d_excess_return_labels(
    prices_df: pd.DataFrame,
    benchmark_df: pd.DataFrame,
    *,
    benchmark_name: str = "NIFTY_500_TRI",
    entry_offset: int = ENTRY_OFFSET_DAYS,
    holding_days: int = HOLDING_TRADING_DAYS,
) -> pd.DataFrame:
    """Construct execution-aligned forward excess-return labels against Nifty 500 TRI.

    Returns rows preserving `symbol`, `signal_date`, `entry_date`, `exit_date`,
    `stock_return`, `nifty500_tri_return`, `y_excess_return`, `y_outperform`,
    and `label_available_at`. Rows lacking `t + entry_offset + holding_days`
    retain `NaN` rather than fabricated zero returns.
    """
    required_price_cols = {"symbol", "timestamp", "close"}
    missing_p = required_price_cols - set(prices_df.columns)
    if missing_p:
        raise ValueError(f"prices_df missing required columns: {sorted(missing_p)}")

    required_bench_cols = {"timestamp", "close"}
    missing_b = required_bench_cols - set(benchmark_df.columns)
    if missing_b:
        raise ValueError(f"benchmark_df missing required columns: {sorted(missing_b)}")

    bdf = benchmark_df.copy()
    if "index_name" in bdf.columns:
        bdf = bdf.loc[bdf["index_name"].astype(str).str.upper() == benchmark_name.upper()]
    bdf["timestamp"] = pd.to_datetime(bdf["timestamp"], utc=True, errors="coerce")
    bdf = bdf.dropna(subset=["timestamp"]).sort_values("timestamp", kind="mergesort")
    bdf = bdf.drop_duplicates(subset=["timestamp"], keep="last").reset_index(drop=True)

    exit_offset = entry_offset + holding_days
    bdf["bench_entry_date"] = bdf["timestamp"].shift(-entry_offset)
    bdf["bench_exit_date"] = bdf["timestamp"].shift(-exit_offset)
    bdf["bench_entry_close"] = pd.to_numeric(bdf["close"], errors="coerce").shift(-entry_offset)
    bdf["bench_exit_close"] = pd.to_numeric(bdf["close"], errors="coerce").shift(-exit_offset)
    bdf["nifty500_tri_return"] = np.where(
        bdf["bench_entry_close"] > 0,
        (bdf["bench_exit_close"] / bdf["bench_entry_close"]) - 1.0,
        np.nan,
    )
    bench_lookup = bdf[
        ["timestamp", "bench_entry_date", "bench_exit_date", "nifty500_tri_return"]
    ].rename(columns={"timestamp": "signal_date"})

    pdf = prices_df.copy()
    pdf["symbol"] = pdf["symbol"].astype(str).str.strip().str.upper()
    pdf["timestamp"] = pd.to_datetime(pdf["timestamp"], utc=True, errors="coerce")
    pdf["close"] = pd.to_numeric(pdf["close"], errors="coerce")
    pdf = pdf.dropna(subset=["timestamp"]).sort_values(["symbol", "timestamp"], kind="mergesort")

    out_frames: list[pd.DataFrame] = []
    for sym, grp in pdf.groupby("symbol", sort=True):
        g = grp.drop_duplicates(subset=["timestamp"], keep="last").reset_index(drop=True)
        entry_date = g["timestamp"].shift(-entry_offset)
        exit_date = g["timestamp"].shift(-exit_offset)
        entry_close = g["close"].shift(-entry_offset)
        exit_close = g["close"].shift(-exit_offset)
        stock_ret = np.where(
            entry_close > 0,
            (exit_close / entry_close) - 1.0,
            np.nan,
        )
        out_frames.append(
            pd.DataFrame(
                {
                    "symbol": sym,
                    "signal_date": g["timestamp"],
                    "entry_date": entry_date,
                    "exit_date": exit_date,
                    "stock_return": stock_ret,
                }
            )
        )

    if not out_frames:
        return pd.DataFrame(
            columns=[
                "symbol",
                "signal_date",
                "entry_date",
                "exit_date",
                "stock_return",
                "nifty500_tri_return",
                "y_excess_return",
                "y_outperform",
                "label_available_at",
            ]
        )

    labels = pd.concat(out_frames, ignore_index=True)
    labels = labels.merge(bench_lookup, on="signal_date", how="left")

    # Enforce aligned benchmark & stock execution interval dates
    aligned_mask = (
        labels["entry_date"].notna()
        & labels["exit_date"].notna()
        & labels["bench_entry_date"].notna()
        & labels["bench_exit_date"].notna()
        & (labels["entry_date"] == labels["bench_entry_date"])
        & (labels["exit_date"] == labels["bench_exit_date"])
    )
    labels["y_excess_return"] = np.where(
        aligned_mask
        & labels["stock_return"].notna()
        & labels["nifty500_tri_return"].notna(),
        labels["stock_return"] - labels["nifty500_tri_return"],
        np.nan,
    )
    labels["y_outperform"] = np.where(
        labels["y_excess_return"].notna(),
        (labels["y_excess_return"] > 0.0).astype("float64"),
        np.nan,
    )
    labels["label_available_at"] = labels["exit_date"]
    return labels[
        [
            "symbol",
            "signal_date",
            "entry_date",
            "exit_date",
            "stock_return",
            "nifty500_tri_return",
            "y_excess_return",
            "y_outperform",
            "label_available_at",
        ]
    ].sort_values(["signal_date", "symbol"], kind="mergesort").reset_index(drop=True)
