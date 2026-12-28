"""Point-in-time (PIT) data governance utilities.

Core guarantee: no observation or financial statement record is exposed to a
historical query or model before its actual public `available_at` timestamp.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd


def ensure_utc_timestamp(value: str | datetime | pd.Timestamp) -> pd.Timestamp:
    """Convert a timestamp-like value to a timezone-aware UTC pandas Timestamp."""
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        return ts.tz_localize(timezone.utc)
    return ts.tz_convert(timezone.utc)


def attach_pit_metadata(
    df: pd.DataFrame,
    *,
    source_id: str,
    ingested_at: datetime | None = None,
    observation_date_col: str | None = None,
    event_date_col: str | None = None,
    available_at_col: str | None = None,
) -> pd.DataFrame:
    """Attach canonical point-in-time governance columns without overwriting valid data."""
    result = df.copy()
    now_utc = ensure_utc_timestamp(ingested_at or datetime.now(timezone.utc))

    if "observation_date" not in result.columns:
        if observation_date_col and observation_date_col in result.columns:
            result["observation_date"] = pd.to_datetime(
                result[observation_date_col], utc=True, errors="coerce"
            )
        elif "timestamp" in result.columns:
            result["observation_date"] = pd.to_datetime(
                result["timestamp"], utc=True, errors="coerce"
            )
        else:
            result["observation_date"] = pd.NaT

    if "event_date" not in result.columns:
        if event_date_col and event_date_col in result.columns:
            result["event_date"] = pd.to_datetime(
                result[event_date_col], utc=True, errors="coerce"
            )
        else:
            result["event_date"] = result["observation_date"]

    if "available_at" not in result.columns:
        if available_at_col and available_at_col in result.columns:
            result["available_at"] = pd.to_datetime(
                result[available_at_col], utc=True, errors="coerce"
            )
        else:
            # Do not fabricate availability for fundamentals; leave NaT if absent.
            result["available_at"] = pd.NaT

    result["ingested_at"] = now_utc
    result["source_id"] = source_id
    return result


def filter_as_of(
    df: pd.DataFrame,
    as_of: str | datetime | pd.Timestamp,
    availability_col: str = "available_at",
) -> pd.DataFrame:
    """Return only rows publicly available on or before `as_of` (UTC).

    Rows with missing `available_at` are strictly excluded to prevent lookahead bias.
    """
    if availability_col not in df.columns:
        raise ValueError(
            f"Missing required point-in-time column '{availability_col}'."
        )
    cutoff = ensure_utc_timestamp(as_of)
    avail = pd.to_datetime(df[availability_col], utc=True, errors="coerce")
    mask = avail.notna() & (avail <= cutoff)
    return df.loc[mask].copy()


def resolve_pit_latest(
    df: pd.DataFrame,
    as_of: str | datetime | pd.Timestamp,
    *,
    entity_col: str = "symbol",
    metric_col: str | None = "metric_name",
    event_date_col: str = "event_date",
    availability_col: str = "available_at",
) -> pd.DataFrame:
    """Return the latest publicly known record per entity (and optional metric) as of `as_of`."""
    visible = filter_as_of(df, as_of=as_of, availability_col=availability_col)
    if visible.empty:
        return visible

    visible = visible.copy()
    visible["_pit_event_dt"] = pd.to_datetime(
        visible[event_date_col], utc=True, errors="coerce"
    )
    visible["_pit_avail_dt"] = pd.to_datetime(
        visible[availability_col], utc=True, errors="coerce"
    )

    group_cols = [entity_col]
    if metric_col and metric_col in visible.columns:
        group_cols.append(metric_col)

    sorted_df = visible.sort_values(
        by=[*group_cols, "_pit_event_dt", "_pit_avail_dt"],
        ascending=True,
        kind="mergesort",
    )
    latest = sorted_df.drop_duplicates(subset=group_cols, keep="last")
    return latest.drop(columns=["_pit_event_dt", "_pit_avail_dt"]).reset_index(drop=True)
