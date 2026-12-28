"""Shared mathematical and point-in-time helpers for positional factors."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.schemas import CalculationStatus, FactorResult
from app.shared.data.pit import ensure_utc_timestamp, filter_as_of


def safe_divide(numerator: pd.Series | float, denominator: pd.Series | float) -> pd.Series:
    """Divide while returning NaN instead of inf or zero-division errors."""
    num = pd.Series(numerator, dtype="float64") if not isinstance(numerator, pd.Series) else numerator.astype("float64")
    den = pd.Series(denominator, dtype="float64") if not isinstance(denominator, pd.Series) else denominator.astype("float64")
    with np.errstate(divide="ignore", invalid="ignore"):
        result = num / den
    return result.replace([np.inf, -np.inf], np.nan)


def empty_factor_frame(symbols: list[str] | None = None, observation_date: str | None = None) -> pd.DataFrame:
    """Return a canonical empty or NaN-filled factor output frame."""
    if symbols:
        obs_dt = ensure_utc_timestamp(observation_date) if observation_date else pd.NaT
        return pd.DataFrame(
            {
                "symbol": [s.strip().upper() for s in symbols],
                "observation_date": [obs_dt] * len(symbols),
                "value": [np.nan] * len(symbols),
            }
        )
    return pd.DataFrame(columns=["symbol", "observation_date", "value"])


def make_not_available_result(
    factor_id: str,
    reason: str,
    *,
    symbols: list[str] | None = None,
    observation_date: str | None = None,
) -> FactorResult:
    """Return an explicit NOT_AVAILABLE result without fabricating proxy values."""
    return FactorResult(
        factor_id=factor_id,
        status=CalculationStatus.NOT_AVAILABLE,
        data=empty_factor_frame(symbols=symbols, observation_date=observation_date),
        reason=reason,
    )


def prepare_pit_daily_prices(
    prices_df: pd.DataFrame,
    as_of: str | pd.Timestamp,
) -> pd.DataFrame:
    """Filter daily OHLCV prices strictly point-in-time (`available_at <= as_of`)."""
    if prices_df.empty:
        return prices_df.copy()
    required = {"symbol", "timestamp", "close"}
    missing = required - set(prices_df.columns)
    if missing:
        raise ValueError(f"Daily prices missing required columns: {sorted(missing)}")

    df = prices_df.copy()
    if "available_at" in df.columns:
        df = filter_as_of(df, as_of=as_of, availability_col="available_at")
    else:
        cutoff = ensure_utc_timestamp(as_of)
        ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
        df = df.loc[ts.notna() & (ts <= cutoff)].copy()

    df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    return df.sort_values(["symbol", "timestamp"], kind="mergesort").reset_index(drop=True)


def prepare_pit_fundamentals(
    fundamentals_df: pd.DataFrame | None,
    as_of: str | pd.Timestamp,
) -> pd.DataFrame:
    """Filter fundamentals strictly point-in-time using `available_at <= as_of`."""
    if fundamentals_df is None or fundamentals_df.empty:
        return pd.DataFrame()
    if "available_at" not in fundamentals_df.columns:
        raise ValueError("Fundamentals DataFrame must include 'available_at' for PIT governance.")
    return filter_as_of(fundamentals_df, as_of=as_of, availability_col="available_at")


def build_output_frame(rows: list[dict[str, object]], observation_date: str | pd.Timestamp) -> pd.DataFrame:
    """Build canonical `[symbol, observation_date, value]` output DataFrame."""
    obs_utc = ensure_utc_timestamp(observation_date)
    if not rows:
        return pd.DataFrame(columns=["symbol", "observation_date", "value"])
    out = pd.DataFrame(rows)
    out["symbol"] = out["symbol"].astype(str).str.strip().str.upper()
    out["observation_date"] = obs_utc
    out["value"] = pd.to_numeric(out["value"], errors="coerce")
    return out[["symbol", "observation_date", "value"]].sort_values("symbol").reset_index(drop=True)
