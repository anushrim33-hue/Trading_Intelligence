"""Phase 5.1 technical audit regression tests for Track B intraday data engineering.

All fixtures are synthetic test data in temporary directories only.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import pytest

from app.intraday.data.calendar import NSETradingCalendar
from app.intraday.data.catalog import IntradayCatalog
from app.intraday.data.corporate_actions import CorporateActionType, IntradayCorporateAction
from app.intraday.data.ingestion import ingest_intraday_file
from app.intraday.data.schemas import IntradayBarTimestampMode, IntradayInterval
from app.intraday.data.storage import IntradayStorageManager
from app.intraday.data.timestamps import normalize_bar_timestamps


def test_bar_start_at_session_close_is_rejected() -> None:
    cal = NSETradingCalendar()
    # 15:25 IST 5m bar ends at 15:30 IST -> VALID
    assert cal.is_valid_bar_timestamp(
        pd.Timestamp("2025-01-02T15:25:00+05:30").tz_convert("UTC"),
        IntradayInterval.MIN_5,
    ) is True
    # 15:30 IST 5m bar starts AT session close (would cross close) -> INVALID
    assert cal.is_valid_bar_timestamp(
        pd.Timestamp("2025-01-02T15:30:00+05:30").tz_convert("UTC"),
        IntradayInterval.MIN_5,
    ) is False
    # 15:29 IST 1m bar ends at 15:30 IST -> VALID
    assert cal.is_valid_bar_timestamp(
        pd.Timestamp("2025-01-02T15:29:00+05:30").tz_convert("UTC"),
        IntradayInterval.MIN_1,
    ) is True
    # 15:30 IST 1m bar -> INVALID
    assert cal.is_valid_bar_timestamp(
        pd.Timestamp("2025-01-02T15:30:00+05:30").tz_convert("UTC"),
        IntradayInterval.MIN_1,
    ) is False


def test_missing_explicit_availability_fails_closed_as_incomplete() -> None:
    df = pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": ["2025-01-02T09:15:00+05:30", "2025-01-02T09:20:00+05:30"],
            "available_at": ["2025-01-02T09:20:00+05:30", None],
            "open": [1900.0, 1905.0],
            "high": [1906.0, 1910.0],
            "low": [1899.0, 1904.0],
            "close": [1905.0, 1908.0],
            "volume": [1000, 1200],
        }
    )
    norm = normalize_bar_timestamps(
        df, interval=IntradayInterval.MIN_5, mode=IntradayBarTimestampMode.BAR_START
    )
    assert bool(norm.loc[0, "is_complete"]) is True
    assert pd.isna(norm.loc[1, "available_at"])
    assert bool(norm.loc[1, "is_complete"]) is False


def test_incremental_ingestion_and_duckdb_unsafe_view_rejection(tmp_path: Path) -> None:
    storage = IntradayStorageManager(tmp_path / "intraday_store")
    catalog = IntradayCatalog(tmp_path / "intraday_catalog")

    b1 = tmp_path / "b1.csv"
    b2 = tmp_path / "b2.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY"],
            "timestamp": ["2025-01-02T09:15:00+05:30"],
            "open": [1900.0],
            "high": [1905.0],
            "low": [1899.0],
            "close": [1904.0],
            "volume": [1000],
        }
    ).to_csv(b1, index=False)
    pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": ["2025-01-02T09:15:00+05:30", "2025-01-02T09:20:00+05:30"],
            "open": [1900.0, 1904.0],
            "high": [1905.0, 1908.0],
            "low": [1899.0, 1903.0],
            "close": [1904.0, 1906.0],
            "volume": [1000, 1100],
        }
    ).to_csv(b2, index=False)

    ingest_intraday_file(
        b1, dataset_name="inc_5m", instrument_id="NSE:EQ:INFY", symbol="INFY",
        interval=IntradayInterval.MIN_5, timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage, catalog=catalog, incremental=True, is_synthetic=True,
    )
    rec2, _ = ingest_intraday_file(
        b2, dataset_name="inc_5m", instrument_id="NSE:EQ:INFY", symbol="INFY",
        interval=IntradayInterval.MIN_5, timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage, catalog=catalog, incremental=True, is_synthetic=True,
    )
    assert rec2.rows_written == 2
    assert rec2.duplicates_detected == 1

    # DuckDB SQL identifier injection guard
    with pytest.raises(ValueError, match="Invalid DuckDB view identifier"):
        storage.query_duckdb(IntradayInterval.MIN_5, view_name="bars; DROP TABLE x; --")


def test_corporate_action_metadata_supports_announcement_and_availability() -> None:
    ca = IntradayCorporateAction(
        instrument_id="NSE:EQ:INFY",
        action_type=CorporateActionType.BONUS,
        ex_date=date(2025, 3, 1),
        announcement_date=date(2025, 2, 10),
        available_at=datetime(2025, 2, 10, 12, 0, tzinfo=timezone.utc),
        adjustment_factor=2.0,
        source_id="synthetic_test",
    )
    assert ca.announcement_date == date(2025, 2, 10)
    assert ca.available_at is not None
