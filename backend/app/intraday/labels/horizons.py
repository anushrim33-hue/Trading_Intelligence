"""Independent 15, 30, and 60-minute intraday target & label builder (Track B only).

Strict execution timing:
- Signal timestamp: completed bar end `t` (`is_complete == True`).
- Earliest eligible entry: NEXT bar close (`t + interval`), never same-bar `t`.
- Exit: `horizon_minutes` after entry, STRICTLY within the same trading session
  (prevents overnight contamination).
- Preserves `NaN` when exit bar does not exist inside the same session.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.data.schemas import IntradayInterval

SUPPORTED_HORIZONS_MINUTES: tuple[int, ...] = (15, 30, 60)


def build_intraday_horizon_labels(
    bars_df: pd.DataFrame,
    *,
    interval: IntradayInterval,
    horizon_minutes: int,
    index_bars_df: pd.DataFrame | None = None,
    round_trip_cost: float = 0.001,
) -> pd.DataFrame:
    """Build same-session, execution-aligned forward return labels for 15/30/60m horizons."""
    if horizon_minutes not in SUPPORTED_HORIZONS_MINUTES:
        raise ValueError(
            f"Unsupported horizon {horizon_minutes}m. Allowed: {SUPPORTED_HORIZONS_MINUTES}."
        )
    if horizon_minutes % interval.minutes != 0:
        raise ValueError(
            f"Horizon {horizon_minutes}m must be divisible by interval {interval.value}."
        )

    entry_shift = 1
    horizon_bars = horizon_minutes // interval.minutes
    exit_shift = entry_shift + horizon_bars

    df = bars_df.copy()
    df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
    df["bar_end"] = pd.to_datetime(df["bar_end"], utc=True, errors="coerce")
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df = df.sort_values(["symbol", "trading_date", "bar_end"], kind="mergesort")

    # Optional benchmark lookup indexed by (trading_date, bar_end)
    idx_close_map: dict[tuple[str, pd.Timestamp], float] = {}
    if index_bars_df is not None and not index_bars_df.empty:
        idf = index_bars_df.copy()
        idf["bar_end"] = pd.to_datetime(idf["bar_end"], utc=True, errors="coerce")
        for _, r in idf.iterrows():
            if pd.notna(r["bar_end"]) and pd.notna(r["close"]):
                idx_close_map[(str(r["trading_date"]), r["bar_end"])] = float(r["close"])

    out_frames: list[pd.DataFrame] = []
    # Group by (symbol, trading_date) so labels NEVER cross overnight session boundaries
    has_benchmark = bool(idx_close_map)
    expected_entry_gap = pd.Timedelta(minutes=interval.minutes)
    expected_hold_gap = pd.Timedelta(minutes=horizon_minutes)

    for (sym, tdate), grp in df.groupby(["symbol", "trading_date"], sort=True):
        g = grp.reset_index(drop=True)
        sig_time = g["bar_end"]
        entry_time = g["bar_end"].shift(-entry_shift)
        exit_time = g["bar_end"].shift(-exit_shift)
        entry_px = g["close"].shift(-entry_shift)
        exit_px = g["close"].shift(-exit_shift)

        exact_timing = (
            entry_time.notna()
            & exit_time.notna()
            & ((entry_time - sig_time) == expected_entry_gap)
            & ((exit_time - entry_time) == expected_hold_gap)
        )

        gross_ret = np.where(
            exact_timing & (entry_px > 0) & exit_px.notna(),
            (exit_px / entry_px) - 1.0,
            np.nan,
        )
        bench_ret = []
        for et, xt in zip(entry_time, exit_time):
            if pd.isna(et) or pd.isna(xt) or not has_benchmark:
                bench_ret.append(np.nan)
                continue
            be = idx_close_map.get((str(tdate), et))
            bx = idx_close_map.get((str(tdate), xt))
            bench_ret.append((bx / be - 1.0) if (be is not None and bx is not None and be > 0) else np.nan)

        bench_arr = np.asarray(bench_ret, dtype="float64")
        if has_benchmark:
            # Never silently fall back to raw gross_ret when benchmark was requested but missing.
            excess_ret = np.where(
                np.isfinite(gross_ret) & np.isfinite(bench_arr),
                gross_ret - bench_arr,
                np.nan,
            )
        else:
            excess_ret = gross_ret
        net_ret = np.where(np.isfinite(excess_ret), excess_ret - round_trip_cost, np.nan)

        out_frames.append(
            pd.DataFrame(
                {
                    "symbol": sym,
                    "trading_date": tdate,
                    "horizon_minutes": horizon_minutes,
                    "signal_timestamp": g["bar_end"],
                    "entry_timestamp": entry_time,
                    "exit_timestamp": exit_time,
                    "label_available_at": exit_time,
                    "gross_return": gross_ret,
                    "benchmark_return": bench_arr,
                    "excess_return": excess_ret,
                    "net_return": net_ret,
                    "y_outperform": np.where(np.isfinite(excess_ret), (excess_ret > 0).astype("float64"), np.nan),
                }
            )
        )

    if not out_frames:
        return pd.DataFrame()
    return pd.concat(out_frames, ignore_index=True)
