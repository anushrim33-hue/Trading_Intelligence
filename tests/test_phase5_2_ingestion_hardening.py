"""Phase 5.2 regression tests: exact ingestion accounting and failure auditing.

All fixtures are synthetic test data in temporary directories only.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.intraday.data.catalog import IntradayCatalog
from app.intraday.data.ingestion import ingest_intraday_file
from app.intraday.data.schemas import (
    IntradayBarTimestampMode,
    IntradayInterval,
    IntradayQualityStatus,
)
from app.intraday.data.storage import IntradayStorageManager


def test_multidate_incremental_accounting_and_duplicate_reingestion(tmp_path: Path) -> None:
    storage = IntradayStorageManager(tmp_path / "store")
    catalog = IntradayCatalog(tmp_path / "catalog")

    b1 = tmp_path / "b1.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": ["2025-01-02T09:15:00+05:30", "2025-01-03T09:15:00+05:30"],
            "open": [1900.0, 1910.0],
            "high": [1905.0, 1915.0],
            "low": [1899.0, 1908.0],
            "close": [1904.0, 1912.0],
            "volume": [1000, 1100],
        }
    ).to_csv(b1, index=False)

    r1, _ = ingest_intraday_file(
        b1, dataset_name="infy_5m", instrument_id="NSE:EQ:INFY", symbol="INFY",
        interval=IntradayInterval.MIN_5, timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage, catalog=catalog, incremental=True, is_synthetic=True,
    )
    assert r1.rows_received == 2
    assert r1.rows_validated == 2
    assert r1.rows_rejected == 0
    assert r1.rows_inserted == 2
    assert r1.rows_skipped_duplicates == 0
    assert r1.partial_failure is False

    # Re-ingest 1 duplicate (Jan 2) + 1 new bar (Jan 2) + 1 duplicate (Jan 3)
    b2 = tmp_path / "b2.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY", "INFY", "INFY"],
            "timestamp": [
                "2025-01-02T09:15:00+05:30",  # dup
                "2025-01-02T09:20:00+05:30",  # new
                "2025-01-03T09:15:00+05:30",  # dup
            ],
            "open": [1900.0, 1904.0, 1910.0],
            "high": [1905.0, 1908.0, 1915.0],
            "low": [1899.0, 1903.0, 1908.0],
            "close": [1904.0, 1906.0, 1912.0],
            "volume": [1000, 1200, 1100],
        }
    ).to_csv(b2, index=False)

    r2, _ = ingest_intraday_file(
        b2, dataset_name="infy_5m", instrument_id="NSE:EQ:INFY", symbol="INFY",
        interval=IntradayInterval.MIN_5, timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage, catalog=catalog, incremental=True, is_synthetic=True,
    )
    assert r2.rows_received == 3
    assert r2.rows_validated == 3
    assert r2.rows_inserted == 1
    assert r2.rows_skipped_duplicates == 2
    assert r2.duplicates_detected == 2
    assert r2.rows_written == 3  # total across the two touched dates (2 on Jan 2 + 1 on Jan 3)


def test_empty_batch_and_partial_failure_accounting(tmp_path: Path) -> None:
    storage = IntradayStorageManager(tmp_path / "store")
    catalog = IntradayCatalog(tmp_path / "catalog")

    empty_csv = tmp_path / "empty.csv"
    pd.DataFrame(columns=["symbol", "timestamp", "open", "high", "low", "close", "volume"]).to_csv(
        empty_csv, index=False
    )
    r_empty, rep_empty = ingest_intraday_file(
        empty_csv, dataset_name="empty_5m", instrument_id="NSE:EQ:INFY", symbol="INFY",
        interval=IntradayInterval.MIN_5, timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage, catalog=catalog, is_synthetic=True,
    )
    assert rep_empty.status == IntradayQualityStatus.FAILED
    assert r_empty.rows_received == 0
    assert r_empty.rows_inserted == 0
    assert r_empty.partial_failure is False

    # Partial failure: 1 valid row + 1 invalid negative price row
    partial_csv = tmp_path / "partial.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": ["2025-01-02T09:15:00+05:30", "2025-01-02T09:20:00+05:30"],
            "open": [1900.0, -5.0],
            "high": [1905.0, 1910.0],
            "low": [1899.0, -10.0],
            "close": [1904.0, 1905.0],
            "volume": [1000, 1000],
        }
    ).to_csv(partial_csv, index=False)
    r_part, _ = ingest_intraday_file(
        partial_csv, dataset_name="partial_5m", instrument_id="NSE:EQ:INFY", symbol="INFY",
        interval=IntradayInterval.MIN_5, timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage, catalog=catalog, is_synthetic=True,
    )
    assert r_part.rows_received == 2
    assert r_part.rows_validated == 1
    assert r_part.rows_rejected == 1
    assert r_part.rows_inserted == 1
    assert r_part.partial_failure is True


def test_complete_ingestion_failure_recorded_and_preserves_existing_data(tmp_path: Path) -> None:
    storage = IntradayStorageManager(tmp_path / "store")
    catalog = IntradayCatalog(tmp_path / "catalog")

    # Seed valid existing data first
    good = tmp_path / "good.csv"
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
    ).to_csv(good, index=False)
    ingest_intraday_file(
        good, dataset_name="infy_5m", instrument_id="NSE:EQ:INFY", symbol="INFY",
        interval=IntradayInterval.MIN_5, timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage, catalog=catalog, is_synthetic=True,
    )

    # Trigger failure on missing file (read stage)
    r_fail, rep_fail = ingest_intraday_file(
        tmp_path / "does_not_exist.csv",
        dataset_name="infy_5m",
        instrument_id="NSE:EQ:INFY",
        symbol="INFY",
        interval=IntradayInterval.MIN_5,
        timestamp_mode=IntradayBarTimestampMode.BAR_START,
        storage=storage,
        catalog=catalog,
        is_synthetic=True,
    )
    assert r_fail.quality_status == IntradayQualityStatus.FAILED
    assert rep_fail.status == IntradayQualityStatus.FAILED
    assert r_fail.failed_stage == "read"
    assert r_fail.error_message is not None and "[read]" in r_fail.error_message
    assert r_fail.rows_inserted == 0

    # Verify audit record was persisted AND existing valid data is untouched
    runs = catalog.list_runs()
    assert len(runs) == 2
    assert runs[-1].quality_status == IntradayQualityStatus.FAILED
    assert len(storage.read_all(IntradayInterval.MIN_5)) == 1
