"""Comprehensive data validation engine.

Guarantees:
- Never silently fills missing market prices with zero.
- Preserves missing values and emits structured `QualityIssue` records.
"""

from __future__ import annotations

from datetime import datetime, time, timezone
from typing import Any

import pandas as pd

from app.shared.data.schemas import (
    DatasetPartition,
    DatasetSpec,
    IssueSeverity,
    MARKET_TIMEZONE,
    PARTITION_SPECS,
    QualityIssue,
    QualityStatus,
    ValidationReport,
)

# NSE regular continuous equity trading session (IST)
NSE_SESSION_OPEN = time(9, 15)
NSE_SESSION_CLOSE = time(15, 30)


def _sample_rows(df: pd.DataFrame, cols: list[str], limit: int = 5) -> list[dict[str, Any]]:
    available = [c for c in cols if c in df.columns]
    if not available or df.empty:
        return []
    sample = df[available].head(limit).copy()
    for col in sample.columns:
        if pd.api.types.is_datetime64_any_dtype(sample[col]):
            sample[col] = sample[col].astype(str)
    return sample.to_dict(orient="records")


def validate_dataset(
    df: pd.DataFrame,
    partition: DatasetPartition,
    *,
    dataset_name: str | None = None,
    allowed_symbols: set[str] | None = None,
    expected_sessions: list[str | pd.Timestamp] | None = None,
    check_weekday_gaps: bool = False,
) -> ValidationReport:
    """Run all applicable data quality checks for the given partition."""
    spec: DatasetSpec = PARTITION_SPECS[partition]
    resolved_name = dataset_name or partition.value
    issues: list[QualityIssue] = []

    if df.empty:
        issues.append(
            QualityIssue(
                rule_name="empty_dataset",
                severity=IssueSeverity.ERROR,
                message="Dataset contains zero rows.",
                affected_count=0,
            )
        )
        return ValidationReport(
            dataset_name=resolved_name,
            partition=partition,
            status=QualityStatus.FAILED,
            checked_at=datetime.now(timezone.utc),
            row_count=0,
            issues=issues,
        )

    # 0. Mixed timezone offsets detection (before normalization to UTC)
    mixed_tz_cols: list[str] = list(df.attrs.get("mixed_timezone_columns", []))
    for candidate_col in ("timestamp", "observation_date", "event_date", "available_at"):
        if candidate_col not in df.columns or candidate_col in mixed_tz_cols:
            continue
        raw_col = df[candidate_col]
        if pd.api.types.is_object_dtype(raw_col) or pd.api.types.is_string_dtype(raw_col):
            offsets: set[str] = set()
            for val in raw_col.dropna().astype(str):
                try:
                    parsed_val = pd.Timestamp(val)
                except Exception:
                    continue
                if parsed_val.tzinfo is not None and parsed_val.utcoffset() is not None:
                    offsets.add(str(parsed_val.utcoffset()))
            if len(offsets) > 1:
                mixed_tz_cols.append(candidate_col)
    if mixed_tz_cols:
        issues.append(
            QualityIssue(
                rule_name="mixed_timezone_offsets",
                severity=IssueSeverity.ERROR,
                message=(
                    f"Detected mixed timezone offsets in column(s) {sorted(set(mixed_tz_cols))} "
                    "prior to UTC normalization."
                ),
                affected_count=len(set(mixed_tz_cols)),
                sample_details=[{"columns": sorted(set(mixed_tz_cols))}],
            )
        )

    # 1. Required schema columns
    missing_cols = [col for col in spec.required_columns if col not in df.columns]
    if missing_cols:
        issues.append(
            QualityIssue(
                rule_name="missing_required_columns",
                severity=IssueSeverity.ERROR,
                message=f"Missing required columns: {missing_cols}",
                affected_count=len(missing_cols),
                sample_details=[{"missing_columns": missing_cols}],
            )
        )

    ts_col = spec.timestamp_column
    # 2. Missing timestamps & timezone consistency
    if ts_col in df.columns:
        ts_raw = df[ts_col]
        if pd.api.types.is_object_dtype(ts_raw) or pd.api.types.is_string_dtype(ts_raw):
            parsed_raw = pd.to_datetime(ts_raw, utc=True, errors="coerce")
            missing_ts_mask = parsed_raw.isna()
        else:
            missing_ts_mask = ts_raw.isna()
            if pd.api.types.is_datetime64_any_dtype(ts_raw):
                if getattr(ts_raw.dt, "tz", None) is None:
                    issues.append(
                        QualityIssue(
                            rule_name="naive_timestamp_timezone",
                            severity=IssueSeverity.ERROR,
                            message=(
                                f"Column '{ts_col}' contains timezone-naive timestamps; "
                                "timezone-aware UTC timestamps are required."
                            ),
                            affected_count=int(len(df)),
                        )
                    )

        if missing_ts_mask.any():
            issues.append(
                QualityIssue(
                    rule_name="missing_timestamps",
                    severity=IssueSeverity.ERROR,
                    message=f"Found {int(missing_ts_mask.sum())} row(s) with missing/invalid '{ts_col}'.",
                    affected_count=int(missing_ts_mask.sum()),
                    sample_details=_sample_rows(
                        df.loc[missing_ts_mask],
                        [c for c in [spec.symbol_column, ts_col] if c],
                    ),
                )
            )

        ts_utc = pd.to_datetime(df[ts_col], utc=True, errors="coerce")
    else:
        ts_utc = pd.Series(pd.NaT, index=df.index)

    # 3. Duplicate key / bar detection
    present_keys = [k for k in spec.key_columns if k in df.columns]
    if len(present_keys) == len(spec.key_columns):
        dup_mask = df.duplicated(subset=present_keys, keep=False)
        if dup_mask.any():
            dup_count = int(df.duplicated(subset=present_keys, keep="first").sum())
            issues.append(
                QualityIssue(
                    rule_name="duplicate_records",
                    severity=IssueSeverity.ERROR,
                    message=f"Detected {dup_count} duplicate record(s) on keys {present_keys}.",
                    affected_count=dup_count,
                    sample_details=_sample_rows(df.loc[dup_mask], present_keys),
                )
            )

    # 4. OHLCV checks (strict: never fill missing values with zero)
    if spec.is_ohlcv:
        price_cols = [c for c in ("open", "high", "low", "close") if c in df.columns]
        if price_cols:
            numeric_prices = df[price_cols].apply(pd.to_numeric, errors="coerce")
            missing_price_mask = numeric_prices.isna().any(axis=1)
            if missing_price_mask.any():
                issues.append(
                    QualityIssue(
                        rule_name="missing_ohlc_values",
                        severity=IssueSeverity.WARNING,
                        message=(
                            f"Found {int(missing_price_mask.sum())} row(s) with missing OHLC price values. "
                            "Values preserved as NaN (never filled with zero)."
                        ),
                        affected_count=int(missing_price_mask.sum()),
                        sample_details=_sample_rows(
                            df.loc[missing_price_mask],
                            [c for c in [spec.symbol_column, ts_col, *price_cols] if c],
                        ),
                    )
                )

            neg_price_mask = (numeric_prices < 0).any(axis=1)
            if neg_price_mask.any():
                issues.append(
                    QualityIssue(
                        rule_name="negative_prices",
                        severity=IssueSeverity.ERROR,
                        message=f"Found {int(neg_price_mask.sum())} row(s) with negative price values.",
                        affected_count=int(neg_price_mask.sum()),
                        sample_details=_sample_rows(
                            df.loc[neg_price_mask],
                            [c for c in [spec.symbol_column, ts_col, *price_cols] if c],
                        ),
                    )
                )

            zero_price_mask = (numeric_prices == 0).any(axis=1)
            if zero_price_mask.any():
                issues.append(
                    QualityIssue(
                        rule_name="zero_ohlc_price",
                        severity=IssueSeverity.ERROR,
                        message=f"Found {int(zero_price_mask.sum())} row(s) with zero OHLC price values.",
                        affected_count=int(zero_price_mask.sum()),
                        sample_details=_sample_rows(
                            df.loc[zero_price_mask],
                            [c for c in [spec.symbol_column, ts_col, *price_cols] if c],
                        ),
                    )
                )

            if all(c in numeric_prices.columns for c in ("open", "high", "low", "close")):
                valid_ohlc = numeric_prices.notna().all(axis=1)
                row_max_oc = numeric_prices[["open", "close"]].max(axis=1)
                row_min_oc = numeric_prices[["open", "close"]].min(axis=1)
                invalid_ohlc_mask = valid_ohlc & (
                    (numeric_prices["high"] < row_max_oc)
                    | (numeric_prices["low"] > row_min_oc)
                    | (numeric_prices["high"] < numeric_prices["low"])
                )
                if invalid_ohlc_mask.any():
                    issues.append(
                        QualityIssue(
                            rule_name="invalid_ohlc_relationship",
                            severity=IssueSeverity.ERROR,
                            message=(
                                f"Found {int(invalid_ohlc_mask.sum())} row(s) violating "
                                "high >= max(open, close), low <= min(open, close), or high >= low."
                            ),
                            affected_count=int(invalid_ohlc_mask.sum()),
                            sample_details=_sample_rows(
                                df.loc[invalid_ohlc_mask],
                                [c for c in [spec.symbol_column, ts_col, *price_cols] if c],
                            ),
                        )
                    )

        if "volume" in df.columns:
            vol = pd.to_numeric(df["volume"], errors="coerce")
            neg_vol_mask = vol < 0
            if neg_vol_mask.any():
                issues.append(
                    QualityIssue(
                        rule_name="negative_volume",
                        severity=IssueSeverity.ERROR,
                        message=f"Found {int(neg_vol_mask.sum())} row(s) with negative volume.",
                        affected_count=int(neg_vol_mask.sum()),
                        sample_details=_sample_rows(
                            df.loc[neg_vol_mask],
                            [c for c in [spec.symbol_column, ts_col, "volume"] if c],
                        ),
                    )
                )

    # 5. Intraday market session check (09:15–15:30 IST)
    if spec.is_intraday and ts_utc.notna().any():
        ist_ts = ts_utc.dropna().dt.tz_convert(MARKET_TIMEZONE)
        ist_times = ist_ts.dt.time
        outside_mask = (ist_times < NSE_SESSION_OPEN) | (ist_times > NSE_SESSION_CLOSE)
        if outside_mask.any():
            bad_idx = ist_ts.index[outside_mask]
            issues.append(
                QualityIssue(
                    rule_name="unexpected_market_session_timestamp",
                    severity=IssueSeverity.ERROR,
                    message=(
                        f"Found {int(outside_mask.sum())} intraday bar(s) outside "
                        f"NSE session hours (09:15–15:30 {MARKET_TIMEZONE})."
                    ),
                    affected_count=int(outside_mask.sum()),
                    sample_details=_sample_rows(
                        df.loc[bad_idx],
                        [c for c in [spec.symbol_column, ts_col] if c],
                    ),
                )
            )

    # 6. Missing trading sessions (explicit expected list or optional weekday gap check)
    if expected_sessions is not None and ts_utc.notna().any():
        expected_dates = {
            pd.Timestamp(d).tz_localize("UTC").date()
            if pd.Timestamp(d).tzinfo is None
            else pd.Timestamp(d).tz_convert("UTC").date()
            for d in expected_sessions
        }
        observed_dates = set(ts_utc.dropna().dt.tz_convert(MARKET_TIMEZONE).dt.date)
        missing_dates = sorted(expected_dates - observed_dates)
        if missing_dates:
            issues.append(
                QualityIssue(
                    rule_name="missing_trading_sessions",
                    severity=IssueSeverity.WARNING,
                    message=f"Missing {len(missing_dates)} expected trading session(s).",
                    affected_count=len(missing_dates),
                    sample_details=[{"missing_date": str(d)} for d in missing_dates[:10]],
                )
            )
    elif check_weekday_gaps and not spec.is_intraday and ts_utc.notna().any():
        obs_dates = sorted(set(ts_utc.dropna().dt.tz_convert(MARKET_TIMEZONE).dt.date))
        if len(obs_dates) >= 2:
            full_bdays = {
                d.date() for d in pd.bdate_range(start=obs_dates[0], end=obs_dates[-1])
            }
            missing_bdays = sorted(full_bdays - set(obs_dates))
            if missing_bdays:
                issues.append(
                    QualityIssue(
                        rule_name="missing_trading_sessions",
                        severity=IssueSeverity.WARNING,
                        message=(
                            f"Detected {len(missing_bdays)} weekday gap(s) "
                            "(may include exchange holidays)."
                        ),
                        affected_count=len(missing_bdays),
                        sample_details=[{"missing_date": str(d)} for d in missing_bdays[:10]],
                    )
                )

    # 7. Symbol mapping validation
    if allowed_symbols is not None and spec.symbol_column and spec.symbol_column in df.columns:
        normalized_allowed = {s.strip().upper() for s in allowed_symbols}
        actual_symbols = df[spec.symbol_column].astype(str).str.strip().str.upper()
        bad_sym_mask = ~actual_symbols.isin(normalized_allowed)
        if bad_sym_mask.any():
            bad_syms = sorted(actual_symbols.loc[bad_sym_mask].unique().tolist())
            issues.append(
                QualityIssue(
                    rule_name="invalid_symbol_mapping",
                    severity=IssueSeverity.ERROR,
                    message=f"Found unmapped/unknown symbol(s): {bad_syms[:10]}",
                    affected_count=int(bad_sym_mask.sum()),
                    sample_details=[{"unknown_symbol": s} for s in bad_syms[:10]],
                )
            )

    # 8. Corporate action adjustment factor check
    if partition == DatasetPartition.CORPORATE_ACTIONS and "adjustment_factor" in df.columns:
        factors = pd.to_numeric(df["adjustment_factor"], errors="coerce")
        invalid_factor_mask = factors.isna() | (factors <= 0)
        if invalid_factor_mask.any():
            issues.append(
                QualityIssue(
                    rule_name="invalid_corporate_action_adjustment",
                    severity=IssueSeverity.ERROR,
                    message=(
                        f"Found {int(invalid_factor_mask.sum())} corporate action(s) "
                        "with missing or non-positive adjustment_factor."
                    ),
                    affected_count=int(invalid_factor_mask.sum()),
                    sample_details=_sample_rows(
                        df.loc[invalid_factor_mask],
                        ["symbol", "action_type", "ex_date", "adjustment_factor"],
                    ),
                )
            )

    # 8b. Historical universe membership interval checks ([effective_from, effective_to))
    if (
        partition == DatasetPartition.UNIVERSE_MEMBERSHIP
        and {"index_name", "symbol", "effective_from", "effective_to"}.issubset(df.columns)
    ):
        eff_from = pd.to_datetime(df["effective_from"], utc=True, errors="coerce")
        eff_to = pd.to_datetime(df["effective_to"], utc=True, errors="coerce")
        invalid_span_mask = eff_from.notna() & eff_to.notna() & (eff_to <= eff_from)
        if invalid_span_mask.any():
            issues.append(
                QualityIssue(
                    rule_name="invalid_universe_effective_range",
                    severity=IssueSeverity.ERROR,
                    message=(
                        f"Found {int(invalid_span_mask.sum())} universe membership row(s) "
                        "where 'effective_to' <= 'effective_from'."
                    ),
                    affected_count=int(invalid_span_mask.sum()),
                    sample_details=_sample_rows(
                        df.loc[invalid_span_mask],
                        ["index_name", "symbol", "effective_from", "effective_to"],
                    ),
                )
            )

        # Detect overlapping half-open intervals [effective_from, effective_to)
        work = pd.DataFrame(
            {
                "index_name": df["index_name"].astype(str).str.strip().str.upper(),
                "symbol": df["symbol"].astype(str).str.strip().str.upper(),
                "eff_from": eff_from,
                "eff_to": eff_to,
            }
        ).dropna(subset=["eff_from"])
        overlap_samples: list[dict[str, Any]] = []
        overlap_count = 0
        for (idx_name, sym), group in work.groupby(["index_name", "symbol"], sort=False):
            if len(group) < 2:
                continue
            ordered = group.sort_values("eff_from", kind="mergesort")
            prev_end = ordered["eff_to"].iloc[0]
            for row_idx in range(1, len(ordered)):
                curr_start = ordered["eff_from"].iloc[row_idx]
                curr_end = ordered["eff_to"].iloc[row_idx]
                # Half-open [prev_start, prev_end): overlap only if prev_end is open (NaT)
                # or strictly greater than curr_start.
                if pd.isna(prev_end) or prev_end > curr_start:
                    overlap_count += 1
                    if len(overlap_samples) < 5:
                        overlap_samples.append(
                            {
                                "index_name": idx_name,
                                "symbol": sym,
                                "prev_effective_to": str(prev_end),
                                "curr_effective_from": str(curr_start),
                            }
                        )
                if pd.isna(prev_end) or pd.isna(curr_end):
                    prev_end = pd.NaT
                else:
                    prev_end = max(prev_end, curr_end)
        if overlap_count > 0:
            issues.append(
                QualityIssue(
                    rule_name="overlapping_universe_membership",
                    severity=IssueSeverity.ERROR,
                    message=(
                        f"Found {overlap_count} overlapping universe membership interval(s) "
                        "under half-open [effective_from, effective_to) semantics."
                    ),
                    affected_count=overlap_count,
                    sample_details=overlap_samples,
                )
            )

    # 9. Point-in-time data availability checks
    if "available_at" in df.columns:
        avail_utc = pd.to_datetime(df["available_at"], utc=True, errors="coerce")
        missing_avail_mask = avail_utc.isna()
        if missing_avail_mask.any():
            issues.append(
                QualityIssue(
                    rule_name="missing_availability_timestamp",
                    severity=IssueSeverity.ERROR,
                    message=(
                        f"Found {int(missing_avail_mask.sum())} row(s) missing 'available_at' "
                        "point-in-time timestamp."
                    ),
                    affected_count=int(missing_avail_mask.sum()),
                    sample_details=_sample_rows(
                        df.loc[missing_avail_mask],
                        [c for c in [spec.symbol_column, "event_date", "available_at"] if c],
                    ),
                )
            )

        if "event_date" in df.columns:
            event_utc = pd.to_datetime(df["event_date"], utc=True, errors="coerce")
            lookahead_mask = avail_utc.notna() & event_utc.notna() & (avail_utc < event_utc)
            if lookahead_mask.any():
                issues.append(
                    QualityIssue(
                        rule_name="pit_lookahead_availability",
                        severity=IssueSeverity.ERROR,
                        message=(
                            f"Found {int(lookahead_mask.sum())} row(s) where 'available_at' "
                            "is earlier than 'event_date'."
                        ),
                        affected_count=int(lookahead_mask.sum()),
                        sample_details=_sample_rows(
                            df.loc[lookahead_mask],
                            [c for c in [spec.symbol_column, "event_date", "available_at"] if c],
                        ),
                    )
                )

        if "observation_date" in df.columns:
            obs_utc = pd.to_datetime(df["observation_date"], utc=True, errors="coerce")
            obs_lookahead_mask = avail_utc.notna() & obs_utc.notna() & (avail_utc < obs_utc)
            if obs_lookahead_mask.any():
                issues.append(
                    QualityIssue(
                        rule_name="pit_available_before_observation",
                        severity=IssueSeverity.ERROR,
                        message=(
                            f"Found {int(obs_lookahead_mask.sum())} row(s) where 'available_at' "
                            "is earlier than 'observation_date'."
                        ),
                        affected_count=int(obs_lookahead_mask.sum()),
                        sample_details=_sample_rows(
                            df.loc[obs_lookahead_mask],
                            [c for c in [spec.symbol_column, "observation_date", "available_at"] if c],
                        ),
                    )
                )

    # 10. Mixed/naive timezone check on pandas string/datetime timestamps
    if "available_at" in df.columns and pd.api.types.is_datetime64_any_dtype(df["available_at"]):
        if getattr(df["available_at"].dt, "tz", None) is None:
            issues.append(
                QualityIssue(
                    rule_name="naive_availability_timezone",
                    severity=IssueSeverity.ERROR,
                    message="Column 'available_at' must be timezone-aware UTC.",
                    affected_count=int(len(df)),
                )
            )

    has_error = any(i.severity == IssueSeverity.ERROR for i in issues)
    has_warning = any(i.severity == IssueSeverity.WARNING for i in issues)
    status = (
        QualityStatus.FAILED
        if has_error
        else QualityStatus.PASSED_WITH_WARNINGS
        if has_warning
        else QualityStatus.PASSED
    )

    return ValidationReport(
        dataset_name=resolved_name,
        partition=partition,
        status=status,
        checked_at=datetime.now(timezone.utc),
        row_count=int(len(df)),
        issues=issues,
    )
