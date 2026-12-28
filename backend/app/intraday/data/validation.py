"""Intraday data quality engine with strict quarantine and zero silent filling."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from app.intraday.data.calendar import NSETradingCalendar
from app.intraday.data.schemas import (
    IntradayInterval,
    IntradayQualityIssue,
    IntradayQualityStatus,
    IntradayValidationReport,
)


def validate_intraday_bars(
    df: pd.DataFrame,
    *,
    dataset_name: str,
    interval: IntradayInterval,
    calendar: NSETradingCalendar | None = None,
    check_missing_bars: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame, IntradayValidationReport]:
    """Validate intraday bars and split into `(valid_df, quarantined_df, report)`.

    Never silently fills missing prices or volumes.
    """
    cal = calendar or NSETradingCalendar()
    issues: list[IntradayQualityIssue] = []

    if df.empty:
        issues.append(
            IntradayQualityIssue(
                rule_name="empty_dataset",
                severity="error",
                message="Intraday dataset contains zero rows.",
                affected_count=0,
            )
        )
        return (
            df.copy(),
            df.copy(),
            IntradayValidationReport(
                dataset_name=dataset_name,
                interval=interval,
                status=IntradayQualityStatus.FAILED,
                row_count=0,
                quarantined_count=0,
                checked_at=datetime.now(timezone.utc),
                issues=issues,
            ),
        )

    quarantine_mask = pd.Series(False, index=df.index)
    required = {"symbol", "bar_start", "bar_end", "open", "high", "low", "close", "volume"}
    missing_cols = sorted(required - set(df.columns))
    if missing_cols:
        issues.append(
            IntradayQualityIssue(
                rule_name="missing_required_columns",
                severity="error",
                message=f"Missing required intraday columns: {missing_cols}",
                affected_count=len(missing_cols),
            )
        )
        return (
            df.iloc[0:0].copy(),
            df.copy(),
            IntradayValidationReport(
                dataset_name=dataset_name,
                interval=interval,
                status=IntradayQualityStatus.FAILED,
                row_count=int(len(df)),
                quarantined_count=int(len(df)),
                checked_at=datetime.now(timezone.utc),
                issues=issues,
            ),
        )

    # 1. Duplicate bars
    dup_mask = df.duplicated(subset=["symbol", "bar_start"], keep="first")
    if dup_mask.any():
        quarantine_mask |= dup_mask
        issues.append(
            IntradayQualityIssue(
                rule_name="duplicate_bars",
                severity="error",
                message=f"Found {int(dup_mask.sum())} duplicate bar(s).",
                affected_count=int(dup_mask.sum()),
            )
        )

    # 2. Out-of-order bars (per symbol)
    out_of_order_count = 0
    for _, grp in df.groupby("symbol", sort=False):
        if not grp["bar_start"].is_monotonic_increasing:
            diffs = grp["bar_start"].diff()
            out_of_order_count += int((diffs < pd.Timedelta(0)).sum())
    if out_of_order_count > 0:
        issues.append(
            IntradayQualityIssue(
                rule_name="out_of_order_bars",
                severity="warning",
                message=f"Detected {out_of_order_count} out-of-order bar transition(s).",
                affected_count=out_of_order_count,
            )
        )

    # 3. Incomplete bars
    if "is_complete" in df.columns:
        inc_mask = ~df["is_complete"].astype(bool)
        if inc_mask.any():
            quarantine_mask |= inc_mask
            issues.append(
                IntradayQualityIssue(
                    rule_name="incomplete_bars",
                    severity="error",
                    message=f"Found {int(inc_mask.sum())} incomplete bar(s); quarantined.",
                    affected_count=int(inc_mask.sum()),
                )
            )

    # 4. OHLCV integrity (never fill missing prices/volumes)
    prices = df[["open", "high", "low", "close"]].apply(pd.to_numeric, errors="coerce")
    vol = pd.to_numeric(df["volume"], errors="coerce")

    missing_px_mask = prices.isna().any(axis=1)
    if missing_px_mask.any():
        quarantine_mask |= missing_px_mask
        issues.append(
            IntradayQualityIssue(
                rule_name="missing_prices",
                severity="error",
                message=f"Found {int(missing_px_mask.sum())} bar(s) with missing OHLC prices.",
                affected_count=int(missing_px_mask.sum()),
            )
        )

    non_pos_px_mask = (prices <= 0).any(axis=1)
    if non_pos_px_mask.any():
        quarantine_mask |= non_pos_px_mask
        issues.append(
            IntradayQualityIssue(
                rule_name="non_positive_prices",
                severity="error",
                message=f"Found {int(non_pos_px_mask.sum())} bar(s) with zero or negative prices.",
                affected_count=int(non_pos_px_mask.sum()),
            )
        )

    valid_px = prices.notna().all(axis=1)
    row_max_oc = prices[["open", "close"]].max(axis=1)
    row_min_oc = prices[["open", "close"]].min(axis=1)
    bad_ohlc = valid_px & (
        (prices["high"] < row_max_oc)
        | (prices["low"] > row_min_oc)
        | (prices["high"] < prices["low"])
    )
    if bad_ohlc.any():
        quarantine_mask |= bad_ohlc
        issues.append(
            IntradayQualityIssue(
                rule_name="invalid_ohlc_relationship",
                severity="error",
                message=f"Found {int(bad_ohlc.sum())} bar(s) with invalid OHLC relationships.",
                affected_count=int(bad_ohlc.sum()),
            )
        )

    bad_vol = vol.isna() | (vol < 0)
    if bad_vol.any():
        quarantine_mask |= bad_vol
        issues.append(
            IntradayQualityIssue(
                rule_name="invalid_volume",
                severity="error",
                message=f"Found {int(bad_vol.sum())} bar(s) with missing or negative volume.",
                affected_count=int(bad_vol.sum()),
            )
        )

    # 5. Session boundary & interval alignment
    invalid_session = ~df["bar_start"].map(lambda ts: cal.is_valid_bar_timestamp(ts, interval))
    if invalid_session.any():
        quarantine_mask |= invalid_session
        issues.append(
            IntradayQualityIssue(
                rule_name="invalid_session_or_alignment",
                severity="error",
                message=f"Found {int(invalid_session.sum())} bar(s) outside session hours or misaligned to {interval.value}.",
                affected_count=int(invalid_session.sum()),
            )
        )

    # 6. Optional missing bar detection vs exchange calendar
    if check_missing_bars and not df.loc[~quarantine_mask].empty:
        valid_bars = df.loc[~quarantine_mask]
        missing_total = 0
        for (sym, tdate), grp in valid_bars.groupby(["symbol", "trading_date"]):
            day = pd.Timestamp(tdate).date()
            expected = set(cal.expected_bar_starts(day, interval))
            observed = set(grp["bar_start"].dropna().tolist())
            missing_total += len(expected - observed)
        if missing_total > 0:
            issues.append(
                IntradayQualityIssue(
                    rule_name="missing_bars",
                    severity="warning",
                    message=f"Detected {missing_total} missing bar(s) relative to session calendar.",
                    affected_count=missing_total,
                )
            )

    valid_df = df.loc[~quarantine_mask].copy().reset_index(drop=True)
    quarantined_df = df.loc[quarantine_mask].copy().reset_index(drop=True)

    has_err = any(i.severity == "error" for i in issues)
    has_warn = any(i.severity == "warning" for i in issues)
    status = (
        IntradayQualityStatus.FAILED
        if has_err and valid_df.empty
        else IntradayQualityStatus.PASSED_WITH_WARNINGS
        if (has_err or has_warn)
        else IntradayQualityStatus.PASSED
    )

    return (
        valid_df,
        quarantined_df,
        IntradayValidationReport(
            dataset_name=dataset_name,
            interval=interval,
            status=status,
            row_count=int(len(df)),
            quarantined_count=int(len(quarantined_df)),
            checked_at=datetime.now(timezone.utc),
            issues=issues,
        ),
    )
