"""Intraday timestamp intelligence: UTC storage, IST conversion, bar-end availability."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pandas as pd

from app.intraday.data.schemas import (
    EXCHANGE_TIMEZONE,
    IntradayBarTimestampMode,
    IntradayInterval,
)


def to_utc(value: str | datetime | pd.Timestamp) -> pd.Timestamp:
    """Normalize a timestamp-like scalar to timezone-aware UTC."""
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        return ts.tz_localize(timezone.utc)
    return ts.tz_convert(timezone.utc)


def to_ist(value: str | datetime | pd.Timestamp) -> pd.Timestamp:
    """Convert a timestamp-like scalar to Asia/Kolkata exchange timezone."""
    return to_utc(value).tz_convert(EXCHANGE_TIMEZONE)


def normalize_bar_timestamps(
    df: pd.DataFrame,
    *,
    interval: IntradayInterval,
    mode: IntradayBarTimestampMode,
    source_timezone: str = EXCHANGE_TIMEZONE,
    timestamp_col: str = "timestamp",
) -> pd.DataFrame:
    """Convert bar timestamps to UTC and compute explicit `bar_start`, `bar_end`, and `available_at`.

    Fails closed when `mode == UNKNOWN`.
    """
    if mode == IntradayBarTimestampMode.UNKNOWN:
        raise ValueError(
            "Intraday bar timestamp mode is 'unknown'. "
            "Specify 'bar_start' or 'bar_end' explicitly."
        )
    if timestamp_col not in df.columns:
        raise ValueError(f"Missing required timestamp column '{timestamp_col}'.")

    result = df.copy()
    raw = result[timestamp_col]
    parsed = pd.to_datetime(raw, errors="coerce")
    if pd.api.types.is_datetime64_any_dtype(parsed):
        if getattr(parsed.dt, "tz", None) is None:
            parsed = parsed.dt.tz_localize(source_timezone, ambiguous="NaT", nonexistent="NaT")
        ts_utc = parsed.dt.tz_convert("UTC")
    else:
        ts_utc = pd.to_datetime(raw, utc=True, errors="coerce")

    delta = timedelta(minutes=interval.minutes)
    if mode == IntradayBarTimestampMode.BAR_START:
        result["bar_start"] = ts_utc
        result["bar_end"] = ts_utc + delta
    else:
        result["bar_end"] = ts_utc
        result["bar_start"] = ts_utc - delta

    result["timestamp"] = result["bar_end"]
    if "available_at" not in result.columns:
        result["available_at"] = result["bar_end"]
    else:
        # Preserve NaT when explicit availability column is present (fail closed).
        result["available_at"] = pd.to_datetime(result["available_at"], utc=True, errors="coerce")

    result["trading_date"] = result["bar_start"].dt.tz_convert(EXCHANGE_TIMEZONE).dt.strftime("%Y-%m-%d")
    result["is_complete"] = (
        result["bar_end"].notna()
        & result["available_at"].notna()
        & (result["available_at"] >= result["bar_end"])
    )
    return result


def filter_completed_bars_as_of(
    df: pd.DataFrame,
    as_of: str | datetime | pd.Timestamp,
) -> pd.DataFrame:
    """Strictly exclude incomplete bars and future bars (`available_at <= as_of` and `bar_end <= as_of`)."""
    cutoff = to_utc(as_of)
    avail = pd.to_datetime(df["available_at"], utc=True, errors="coerce")
    bar_end = pd.to_datetime(df["bar_end"], utc=True, errors="coerce")
    mask = avail.notna() & bar_end.notna() & (avail <= cutoff) & (bar_end <= cutoff)
    if "is_complete" in df.columns:
        mask &= df["is_complete"].astype(bool)
    return df.loc[mask].copy()
