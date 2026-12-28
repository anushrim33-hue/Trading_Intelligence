"""Phase 1 tests: validation rules, point-in-time governance, and universe lookup.

All sample data in this module is explicitly synthetic test data.
"""

from __future__ import annotations

import pandas as pd
import pytest

from app.shared.data.pit import filter_as_of, resolve_pit_latest
from app.shared.data.schemas import DatasetPartition, QualityStatus
from app.shared.data.validation import validate_dataset
from app.shared.security_master.universe import SymbolMapper, UniverseMembershipService


def _base_ohlcv_df() -> pd.DataFrame:
    ts = pd.to_datetime(
        ["2025-01-02T15:30:00+05:30", "2025-01-03T15:30:00+05:30"],
        utc=True,
    )
    return pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": ts,
            "open": [1900.0, 1910.0],
            "high": [1925.0, 1930.0],
            "low": [1890.0, 1905.0],
            "close": [1910.0, 1922.0],
            "volume": [100000, 120000],
            "observation_date": ts,
            "event_date": ts,
            "available_at": ts,
            "ingested_at": ts,
            "source_id": ["synthetic_test", "synthetic_test"],
        }
    )


def test_ohlc_and_negative_values_validation() -> None:
    df = _base_ohlcv_df()
    df.loc[0, "high"] = 1880.0  # invalid: high < max(open, close)
    df.loc[1, "close"] = -10.0  # invalid: negative price
    df.loc[1, "volume"] = -5  # invalid: negative volume

    report = validate_dataset(df, DatasetPartition.POSITIONAL_DAILY)
    rules = {i.rule_name for i in report.issues}
    assert report.status == QualityStatus.FAILED
    assert "invalid_ohlc_relationship" in rules
    assert "negative_prices" in rules
    assert "negative_volume" in rules


def test_duplicate_detection() -> None:
    df = _base_ohlcv_df()
    dup_df = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    report = validate_dataset(dup_df, DatasetPartition.POSITIONAL_DAILY)
    rules = {i.rule_name for i in report.issues}
    assert report.status == QualityStatus.FAILED
    assert "duplicate_records" in rules


def test_missing_price_preserved_and_missing_sessions_detected() -> None:
    df = _base_ohlcv_df()
    df.loc[0, "close"] = float("nan")

    report = validate_dataset(
        df,
        DatasetPartition.POSITIONAL_DAILY,
        expected_sessions=["2025-01-02", "2025-01-03", "2025-01-06"],
    )
    rules = {i.rule_name for i in report.issues}
    assert report.status == QualityStatus.PASSED_WITH_WARNINGS
    assert "missing_ohlc_values" in rules
    assert "missing_trading_sessions" in rules
    # Never silently fill missing market prices with zero
    assert pd.isna(df.loc[0, "close"])


def test_timestamp_timezone_and_intraday_session_validation() -> None:
    # Naive timestamps rejected
    naive_df = _base_ohlcv_df()
    naive_df["timestamp"] = pd.to_datetime(["2025-01-02 15:30:00", "2025-01-03 15:30:00"])
    naive_report = validate_dataset(naive_df, DatasetPartition.POSITIONAL_DAILY)
    assert "naive_timestamp_timezone" in {i.rule_name for i in naive_report.issues}

    # Missing timestamp rejected
    miss_ts_df = _base_ohlcv_df()
    miss_ts_df.loc[0, "timestamp"] = pd.NaT
    miss_report = validate_dataset(miss_ts_df, DatasetPartition.POSITIONAL_DAILY)
    assert "missing_timestamps" in {i.rule_name for i in miss_report.issues}

    # Intraday bar outside NSE regular session (09:15–15:30 IST) rejected
    intra_df = _base_ohlcv_df()
    intra_df["timestamp"] = pd.to_datetime(
        ["2025-01-02T09:15:00+05:30", "2025-01-02T16:00:00+05:30"],
        utc=True,
    )
    intra_report = validate_dataset(intra_df, DatasetPartition.INTRADAY_1M)
    assert "unexpected_market_session_timestamp" in {
        i.rule_name for i in intra_report.issues
    }


def test_point_in_time_availability_and_lookahead_detection() -> None:
    fundamentals = pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "metric_name": ["revenue", "revenue"],
            "metric_value": [100.0, 115.0],
            "period_type": ["Q1", "Q2"],
            "observation_date": pd.to_datetime(["2024-06-30", "2024-09-30"], utc=True),
            "event_date": pd.to_datetime(["2024-06-30", "2024-09-30"], utc=True),
            "available_at": pd.to_datetime(["2024-07-18", "2024-10-17"], utc=True),
            "ingested_at": pd.to_datetime(["2024-11-01", "2024-11-01"], utc=True),
            "source_id": ["synthetic_test", "synthetic_test"],
        }
    )

    # On 2024-09-30, Q2 has ended but is NOT publicly available until 2024-10-17
    sep_visible = filter_as_of(fundamentals, as_of="2024-09-30T15:30:00+05:30")
    assert len(sep_visible) == 1
    assert sep_visible.iloc[0]["period_type"] == "Q1"

    latest_oct = resolve_pit_latest(fundamentals, as_of="2024-10-20T00:00:00Z")
    assert len(latest_oct) == 1
    assert latest_oct.iloc[0]["period_type"] == "Q2"

    # Lookahead error caught by validator
    bad_pit = fundamentals.copy()
    bad_pit.loc[0, "available_at"] = pd.Timestamp("2024-06-15", tz="UTC")
    report = validate_dataset(bad_pit, DatasetPartition.FUNDAMENTALS)
    assert "pit_lookahead_availability" in {i.rule_name for i in report.issues}


def test_corporate_action_adjustment_validation() -> None:
    ca_df = pd.DataFrame(
        {
            "symbol": ["INFY"],
            "action_type": ["split"],
            "adjustment_factor": [0.0],  # invalid non-positive factor
            "ex_date": pd.to_datetime(["2025-02-01"], utc=True),
            "observation_date": pd.to_datetime(["2025-02-01"], utc=True),
            "event_date": pd.to_datetime(["2025-02-01"], utc=True),
            "available_at": pd.to_datetime(["2025-02-01"], utc=True),
            "ingested_at": pd.to_datetime(["2025-02-02"], utc=True),
            "source_id": ["synthetic_test"],
        }
    )
    report = validate_dataset(ca_df, DatasetPartition.CORPORATE_ACTIONS)
    assert report.status == QualityStatus.FAILED
    assert "invalid_corporate_action_adjustment" in {i.rule_name for i in report.issues}


def test_historical_universe_membership_lookup_and_symbol_mapper() -> None:
    membership_df = pd.DataFrame(
        {
            "index_name": ["NIFTY_500", "NIFTY_500", "NIFTY_500"],
            "symbol": ["OLDCO", "NEWCO", "INFY"],
            "effective_from": ["2020-01-01", "2024-04-01", "2020-01-01"],
            "effective_to": ["2024-04-01", None, None],
            "available_at": ["2020-01-01", "2024-03-20", "2020-01-01"],
        }
    )
    universe = UniverseMembershipService(membership_df)

    # Before rebalance: OLDCO in, NEWCO out
    assert universe.get_constituents("NIFTY_500", "2024-03-15") == ["INFY", "OLDCO"]
    assert universe.is_member("NIFTY_500", "OLDCO", "2024-03-15") is True
    assert universe.is_member("NIFTY_500", "NEWCO", "2024-03-15") is False

    # After rebalance: OLDCO out, NEWCO in
    assert universe.get_constituents("NIFTY_500", "2024-04-05") == ["INFY", "NEWCO"]
    assert universe.is_member("NIFTY_500", "OLDCO", "2024-04-05") is False
    assert universe.is_member("NIFTY_500", "NEWCO", "2024-04-05") is True

    # Symbol mapper normalizes aliases
    mapper = SymbolMapper(aliases={"OLD_INFY": "INFY"})
    assert mapper.normalize("old_infy") == "INFY"
    assert mapper.is_valid_symbol("old_infy", {"INFY", "TCS"}) is True
