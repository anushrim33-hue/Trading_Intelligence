"""Shared helpers for Track B intraday factor calculations (completed bars only)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult
from app.intraday.data.timestamps import filter_completed_bars_as_of, to_utc


def prepare_completed_bars(bars_df: pd.DataFrame, as_of: str | pd.Timestamp) -> pd.DataFrame:
    """Strictly filter to completed, point-in-time available intraday bars."""
    if bars_df.empty:
        return bars_df.copy()
    df = bars_df.copy()
    if "available_at" in df.columns and "bar_end" in df.columns:
        df = filter_completed_bars_as_of(df, as_of=as_of)
    else:
        cutoff = to_utc(as_of)
        ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
        df = df.loc[ts.notna() & (ts <= cutoff)].copy()
    df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
    sort_col = "bar_end" if "bar_end" in df.columns else "timestamp"
    return df.sort_values(["symbol", sort_col], kind="mergesort").reset_index(drop=True)


def make_intraday_na(
    factor_id: str,
    reason: str,
    *,
    symbols: list[str] | None = None,
    as_of: str | None = None,
) -> IntradayFactorResult:
    obs = to_utc(as_of) if as_of else pd.NaT
    data = (
        pd.DataFrame({"symbol": sorted({s.upper() for s in symbols}), "as_of": obs, "value": np.nan})
        if symbols
        else pd.DataFrame(columns=["symbol", "as_of", "value"])
    )
    return IntradayFactorResult(
        factor_id=factor_id,
        status=IntradayCalcStatus.NOT_AVAILABLE,
        data=data,
        reason=reason,
    )


def build_intraday_frame(rows: list[dict[str, object]], as_of: str | pd.Timestamp) -> pd.DataFrame:
    obs = to_utc(as_of)
    if not rows:
        return pd.DataFrame(columns=["symbol", "as_of", "value"])
    out = pd.DataFrame(rows)
    out["symbol"] = out["symbol"].astype(str).str.strip().str.upper()
    out["as_of"] = obs
    out["value"] = pd.to_numeric(out["value"], errors="coerce")
    return out[["symbol", "as_of", "value"]].sort_values("symbol").reset_index(drop=True)
