"""Phase 5 tests: Track B intraday data engineering foundation.

All fixtures are synthetic test data stored temporarily in `tmp_path`.
Never represented as real historical market data.
"""

from __future__ import annotations

from datetime import date, time
from pathlib import Path

import pandas as pd
import pytest

from app.intraday.data.calendar import NSETradingCalendar
from app.intraday.data.catalog import IntradayCatalog
from app.intraday.data.corporate_actions import CorporateActionType, IntradayCorporateAction
from app.intraday.data.ingestion import ingest_intraday_file
from app.intraday.data.instruments import (
    IntradayInstrument,
    IntradayInstrumentMaster,
    SymbolChangeRecord,
)
from app.intraday.data.schemas import (
    IntradayBarTimestampMode,
    IntradayInterval,
    IntradayQualityStatus,
)
from app.intraday.data.storage import IntradayStorageManager
from app.intraday.data.timestamps import (
    filter_completed_bars_as_of,
    normalize_bar_timestamps,
    to_ist,
    to_utc,
)
from app.intraday.data.universe import IntradayUniverseService
from app.intraday.data.validation import validate_intraday_bars


def test_instrument_master_preserves_identity_across_symbol_change() -> None:
    master = IntradayInstrumentMaster()
    master.register(
        IntradayInstrument(
            instrument_id="NSE:EQ:INE000A01001",
            exchange="NSE",
            current_symbol="NEWNAME",
            listing_date=date(2020, 1, 1),
            symbol_history=[
                SymbolChangeRecord(
                    old_symbol="OLDNAME",
                    new_symbol="NEWNAME",
                    effective_date=date(2024, 6, 1),
                )
            ],
        )
    )
    assert master.resolve_instrument_id("NSE", "OLDNAME", date(2024, 5, 15)) == "NSE:EQ:INE000A01001"
    assert master.resolve_instrument_id("NSE", "NEWNAME", date(2024, 6, 15)) == "NSE:EQ:INE000A01001"
    assert master.resolve_instrument_id("NSE", "OLDNAME", date(2019, 12, 31)) is None


def test_timestamps_utc_ist_bar_start_bar_end_and_incomplete_filter() -> None:
    ist_ts = to_ist("2025-01-02T03:45:00Z")
    assert ist_ts.hour == 9 and ist_ts.minute == 15
    assert str(to_utc(ist_ts).tzinfo) == "UTC"

    df = pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": ["2025-01-02T09:15:00+05:30", "2025-01-02T09:20:00+05:30"],
            "open": [1900.0, 1905.0],
            "high": [1906.0, 1910.0],
            "low": [1899.0, 1904.0],
            "close": [1905.0, 1908.0],
            "volume": [1000, 1200],
        }
    )
    norm_5m = normalize_bar_timestamps(df, interval=IntradayInterval.MIN_5, mode=IntradayBarTimestampMode.BAR_START)
    assert norm_5m.loc[0, "bar_end"] == pd.Timestamp("2025-01-02T09:20:00+05:30").tz_convert("UTC")

    # At 09:21 IST only the first 5m bar (bar_end=09:20) is complete and visible
    completed = filter_completed_bars_as_of(norm_5m, "2025-01-02T09:21:00+05:30")
    assert len(completed) == 1
    assert completed.iloc[0]["bar_start"] == norm_5m.loc[0, "bar_start"]

    # Unknown mode fails closed
    with pytest.raises(ValueError, match="unknown"):
        normalize_bar_timestamps(df, interval=IntradayInterval.MIN_1, mode=IntradayBarTimestampMode.UNKNOWN)


def test_exchange_calendar_holidays_special_sessions_and_alignment() -> None:
    cal = NSETradingCalendar(
        holidays={date(2025, 1, 26)},
        special_sessions={date(2025, 2, 1): (time(9, 15), time(15, 30))},  # Saturday special session
    )
    assert cal.is_trading_day(date(2025, 1, 26)) is False
    assert cal.is_trading_day(date(2025, 2, 1)) is True
    assert len(cal.expected_bar_starts(date(2025, 1, 2), IntradayInterval.MIN_5)) == 75
    assert cal.is_valid_bar_timestamp(
        pd.Timestamp("2025-01-02T09:17:00+05:30").tz_convert("UTC"),
        IntradayInterval.MIN_5,
    ) is False


def test_validation_detects_duplicates_out_of_order_missing_incomplete_and_ohlcv() -> None:
    df = pd.DataFrame(
        {
            "symbol": ["TCS", "TCS", "TCS", "TCS"],
            "timestamp": [
                "2025-01-02T09:20:00+05:30",  # out-of-order after next row
                "2025-01-02T09:15:00+05:30",  # valid
                "2025-01-02T09:15:00+05:30",  # duplicate
                "2025-01-02T09:25:00+05:30",  # invalid OHLC + neg volume
            ],
            "open": [4100.0, 4095.0, 4095.0, 4105.0],
            "high": [4105.0, 4100.0, 4100.0, 4090.0],  # row 3 high < open
            "low": [4098.0, 4090.0, 4090.0, 4080.0],
            "close": [4102.0, 4098.0, 4098.0, 4095.0],
            "volume": [100, 120, 120, -5],
        }
    )
    norm = normalize_bar_timestamps(df, interval=IntradayInterval.MIN_5, mode=IntradayBarTimestampMode.BAR_START)
    norm.loc[0, "is_complete"] = False  # simulate incomplete bar

    valid_df, quarantined_df, report = validate_intraday_bars(
        norm,
        dataset_name="syn_tcs_5m",
        interval=IntradayInterval.MIN_5,
        check_missing_bars=True,
    )
    rules = {i.rule_name for i in report.issues}
    assert "duplicate_bars" in rules
    assert "out_of_order_bars" in rules
    assert "incomplete_bars" in rules
    assert "invalid_ohlc_relationship" in rules
    assert "invalid_volume" in rules
    assert "missing_bars" in rules
    assert len(valid_df) == 1
    assert len(quarantined_df) == 3


def test_ingestion_parquet_duckdb_catalog_universe_and_corporate_actions(tmp_path: Path) -> None:
    csv_path = tmp_path / "syn_infy_1m.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": ["2025-01-02T09:15:00+05:30", "2025-01-02T09:16:00+05:30"],
            "open": [1900.0, 1901.0],
            "high": [1902.0, 1903.0],
            "low": [1899.0, 1900.0],
            "close": [1901.0, 1902.5],
            "volume": [5000, 4200],
        }
    ).to_csv(csv_path, index=False)

    storage = IntradayStorageManager(tmp_path / "intraday_store")
    catalog = IntradayCatalog(tmp_path / "intraday_catalog")

    rec, rep = ingest_intraday_file(
        csv_path,
        dataset_name="syn_infy_1m",
        instrument_id="NSE:EQ:INFY",
        symbol="INFY",
        interval=IntradayInterval.MIN_1,
        timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage,
        catalog=catalog,
        is_synthetic=True,
    )
    assert rep.status == IntradayQualityStatus.PASSED
    assert rec.rows_written == 2
    assert len(catalog.list_entries()) == 1

    # DuckDB query over partitioned intraday Parquet
    queried = storage.query_duckdb(
        IntradayInterval.MIN_1,
        "SELECT symbol, COUNT(*) AS n_bars, MAX(close) AS max_close FROM intraday_bars GROUP BY symbol",
    )
    assert int(queried.iloc[0]["n_bars"]) == 2

    # Historical universe membership
    uni = IntradayUniverseService(
        pd.DataFrame(
            {
                "universe_name": ["NIFTY_100_LIQUID"],
                "instrument_id": ["NSE:EQ:INFY"],
                "effective_from": ["2024-01-01"],
                "effective_to": [None],
                "available_at": ["2024-01-01"],
            }
        )
    )
    assert uni.get_members("NIFTY_100_LIQUID", "2025-01-02") == ["NSE:EQ:INFY"]

    # Corporate action metadata
    ca = IntradayCorporateAction(
        instrument_id="NSE:EQ:INFY",
        action_type=CorporateActionType.SPLIT,
        ex_date=date(2025, 2, 1),
        adjustment_factor=2.0,
        source_id="synthetic_test",
    )
    assert ca.action_type == CorporateActionType.SPLIT
