"""Phase 1.1 hardening regression tests.

All sample data in this module is explicitly synthetic test data stored inside
pytest temporary directories. It is never real market data.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from app.core.config import Settings
from app.shared.data.adapters import (
    BarTimestampMode,
    CSVFileAdapter,
    ColumnMappingConfig,
)
from app.shared.data.ingestion import DataIngestionPipeline
from app.shared.data.schemas import DatasetPartition, QualityStatus
from app.shared.data.storage import DuckDBQueryEngine, ParquetStorageManager
from app.shared.data.validation import validate_dataset
from app.shared.db.catalog import get_catalog_repository, resolve_database_url


def test_bar_start_1m_and_5m_compute_completion_timestamp(tmp_path: Path) -> None:
    df = pd.DataFrame(
        {
            "symbol": ["RELIANCE"],
            "timestamp": ["2025-01-02T09:15:00+05:30"],
            "open": [1250.0],
            "high": [1255.0],
            "low": [1249.0],
            "close": [1253.0],
            "volume": [10000],
        }
    )
    csv_path = tmp_path / "intra.csv"
    df.to_csv(csv_path, index=False)

    out_1m = CSVFileAdapter(
        csv_path,
        ColumnMappingConfig(
            provider_name="synthetic",
            source_id="syn_1m",
            partition=DatasetPartition.INTRADAY_1M,
            bar_timestamp_mode=BarTimestampMode.BAR_START,
            is_synthetic=True,
        ),
    ).load()
    assert out_1m.loc[0, "available_at"] == pd.Timestamp("2025-01-02T09:16:00+05:30").tz_convert("UTC")

    out_5m = CSVFileAdapter(
        csv_path,
        ColumnMappingConfig(
            provider_name="synthetic",
            source_id="syn_5m",
            partition=DatasetPartition.INTRADAY_5M,
            bar_timestamp_mode=BarTimestampMode.BAR_START,
            is_synthetic=True,
        ),
    ).load()
    assert out_5m.loc[0, "available_at"] == pd.Timestamp("2025-01-02T09:20:00+05:30").tz_convert("UTC")


def test_bar_end_and_daily_session_and_explicit_override(tmp_path: Path) -> None:
    intra_csv = tmp_path / "bar_end.csv"
    pd.DataFrame(
        {
            "symbol": ["TCS"],
            "timestamp": ["2025-01-02T09:20:00+05:30"],
            "open": [4100.0],
            "high": [4110.0],
            "low": [4095.0],
            "close": [4105.0],
            "volume": [5000],
        }
    ).to_csv(intra_csv, index=False)

    out_end = CSVFileAdapter(
        intra_csv,
        ColumnMappingConfig(
            provider_name="synthetic",
            source_id="syn_end",
            partition=DatasetPartition.INTRADAY_5M,
            bar_timestamp_mode=BarTimestampMode.BAR_END,
            is_synthetic=True,
        ),
    ).load()
    assert out_end.loc[0, "available_at"] == out_end.loc[0, "timestamp"]

    # Date-only daily bar MUST become available at 15:30 IST, NOT 00:00 IST
    daily_csv = tmp_path / "daily_date_only.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY"],
            "timestamp": ["2025-01-02"],
            "open": [1900.0],
            "high": [1920.0],
            "low": [1890.0],
            "close": [1915.0],
            "volume": [100000],
        }
    ).to_csv(daily_csv, index=False)

    out_daily = CSVFileAdapter(
        daily_csv,
        ColumnMappingConfig(
            provider_name="synthetic",
            source_id="syn_daily",
            partition=DatasetPartition.POSITIONAL_DAILY,
            bar_timestamp_mode=BarTimestampMode.DAILY_SESSION,
            is_synthetic=True,
        ),
    ).load()
    expected_close_utc = pd.Timestamp("2025-01-02T15:30:00+05:30").tz_convert("UTC")
    assert out_daily.loc[0, "available_at"] == expected_close_utc

    # Explicit provider `available_at` overrides bar_timestamp_mode
    explicit_csv = tmp_path / "daily_explicit.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY"],
            "timestamp": ["2025-01-02"],
            "open": [1900.0],
            "high": [1920.0],
            "low": [1890.0],
            "close": [1915.0],
            "volume": [100000],
            "available_at": ["2025-01-02T16:15:00+05:30"],
        }
    ).to_csv(explicit_csv, index=False)

    out_explicit = CSVFileAdapter(
        explicit_csv,
        ColumnMappingConfig(
            provider_name="synthetic",
            source_id="syn_exp",
            partition=DatasetPartition.POSITIONAL_DAILY,
            bar_timestamp_mode=BarTimestampMode.UNKNOWN,
            is_synthetic=True,
        ),
    ).load()
    assert out_explicit.loc[0, "available_at"] == pd.Timestamp(
        "2025-01-02T16:15:00+05:30"
    ).tz_convert("UTC")


def test_unknown_bar_timestamp_mode_fails_closed(tmp_path: Path) -> None:
    csv_path = tmp_path / "unknown_mode.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY"],
            "timestamp": ["2025-01-02"],
            "open": [1900.0],
            "high": [1920.0],
            "low": [1890.0],
            "close": [1915.0],
            "volume": [100000],
        }
    ).to_csv(csv_path, index=False)

    adapter = CSVFileAdapter(
        csv_path,
        ColumnMappingConfig(
            provider_name="synthetic",
            source_id="syn_unknown",
            partition=DatasetPartition.POSITIONAL_DAILY,
            bar_timestamp_mode=BarTimestampMode.UNKNOWN,
            is_synthetic=True,
        ),
    )
    with pytest.raises(ValueError, match="bar_timestamp_mode"):
        adapter.load()


def test_universe_validation_inverted_and_overlapping_and_half_open() -> None:
    # Adjacent half-open [Jan 1, Apr 1) and [Apr 1, None) MUST pass
    adjacent = pd.DataFrame(
        {
            "index_name": ["NIFTY_500", "NIFTY_500"],
            "symbol": ["INFY", "INFY"],
            "effective_from": pd.to_datetime(["2024-01-01", "2024-04-01"], utc=True),
            "effective_to": pd.to_datetime(["2024-04-01", pd.NaT], utc=True),
            "observation_date": pd.to_datetime(["2024-01-01", "2024-04-01"], utc=True),
            "event_date": pd.to_datetime(["2024-01-01", "2024-04-01"], utc=True),
            "available_at": pd.to_datetime(["2024-01-01", "2024-04-01"], utc=True),
            "ingested_at": pd.to_datetime(["2024-04-02", "2024-04-02"], utc=True),
            "source_id": ["synthetic", "synthetic"],
        }
    )
    adj_report = validate_dataset(adjacent, DatasetPartition.UNIVERSE_MEMBERSHIP)
    assert adj_report.status == QualityStatus.PASSED

    # Inverted range (effective_to <= effective_from) and overlap MUST fail
    bad = pd.DataFrame(
        {
            "index_name": ["NIFTY_500", "NIFTY_500", "NIFTY_500"],
            "symbol": ["OLDCO", "TCS", "TCS"],
            "effective_from": pd.to_datetime(
                ["2024-05-01", "2024-01-01", "2024-03-01"], utc=True
            ),
            "effective_to": pd.to_datetime(
                ["2024-04-01", "2024-06-01", "2024-09-01"], utc=True
            ),
            "observation_date": pd.to_datetime(
                ["2024-05-01", "2024-01-01", "2024-03-01"], utc=True
            ),
            "event_date": pd.to_datetime(
                ["2024-05-01", "2024-01-01", "2024-03-01"], utc=True
            ),
            "available_at": pd.to_datetime(
                ["2024-05-01", "2024-01-01", "2024-03-01"], utc=True
            ),
            "ingested_at": pd.to_datetime(
                ["2024-10-01", "2024-10-01", "2024-10-01"], utc=True
            ),
            "source_id": ["synthetic", "synthetic", "synthetic"],
        }
    )
    bad_report = validate_dataset(bad, DatasetPartition.UNIVERSE_MEMBERSHIP)
    rules = {i.rule_name for i in bad_report.issues}
    assert bad_report.status == QualityStatus.FAILED
    assert "invalid_universe_effective_range" in rules
    assert "overlapping_universe_membership" in rules


def test_zero_price_mixed_tz_and_observation_lookahead_validation() -> None:
    ts = pd.to_datetime(["2025-01-02T15:30:00+05:30"], utc=True)
    zero_df = pd.DataFrame(
        {
            "symbol": ["INFY"],
            "timestamp": ts,
            "open": [1900.0],
            "high": [1910.0],
            "low": [0.0],  # invalid zero price
            "close": [1905.0],
            "volume": [1000],
            "observation_date": ts,
            "event_date": pd.to_datetime(["2025-01-01T00:00:00Z"]),
            "available_at": pd.to_datetime(["2025-01-01T12:00:00Z"]),  # < observation_date
            "ingested_at": ts,
            "source_id": ["synthetic"],
        }
    )
    report = validate_dataset(zero_df, DatasetPartition.POSITIONAL_DAILY)
    rules = {i.rule_name for i in report.issues}
    assert "zero_ohlc_price" in rules
    assert "pit_available_before_observation" in rules

    # Mixed timezone offsets detected prior to UTC normalization
    mixed_df = pd.DataFrame(
        {
            "symbol": ["INFY", "TCS"],
            "timestamp": ["2025-01-02T15:30:00+05:30", "2025-01-02T10:00:00+00:00"],
            "open": [1900.0, 4100.0],
            "high": [1910.0, 4110.0],
            "low": [1890.0, 4090.0],
            "close": [1905.0, 4105.0],
            "volume": [1000, 2000],
            "observation_date": ts.repeat(2),
            "event_date": ts.repeat(2),
            "available_at": ts.repeat(2),
            "ingested_at": ts.repeat(2),
            "source_id": ["synthetic", "synthetic"],
        }
    )
    mixed_report = validate_dataset(mixed_df, DatasetPartition.POSITIONAL_DAILY)
    assert "mixed_timezone_offsets" in {i.rule_name for i in mixed_report.issues}


def test_incremental_catalog_preserves_full_merged_range_and_symbols(tmp_path: Path) -> None:
    storage = ParquetStorageManager(tmp_path / "processed")
    catalog = get_catalog_repository(
        Settings(_env_file=None, database_url=f"sqlite:///{tmp_path / 'cat.db'}")
    )
    catalog.create_schema()
    pipeline = DataIngestionPipeline(storage=storage, catalog=catalog)

    # Batch 1: wider date range, 2 symbols (INFY, TCS)
    b1 = tmp_path / "b1.csv"
    pd.DataFrame(
        {
            "symbol": ["INFY", "TCS"],
            "timestamp": ["2025-01-02", "2025-01-10"],
            "open": [1900.0, 4100.0],
            "high": [1920.0, 4130.0],
            "low": [1895.0, 4090.0],
            "close": [1915.0, 4120.0],
            "volume": [100000, 90000],
        }
    ).to_csv(b1, index=False)

    # Batch 2: narrower date range (Jan 5 only), 1 symbol (RELIANCE)
    b2 = tmp_path / "b2.csv"
    pd.DataFrame(
        {
            "symbol": ["RELIANCE"],
            "timestamp": ["2025-01-05"],
            "open": [1250.0],
            "high": [1260.0],
            "low": [1245.0],
            "close": [1255.0],
            "volume": [80000],
        }
    ).to_csv(b2, index=False)

    cfg = ColumnMappingConfig(
        provider_name="synthetic",
        source_id="syn_inc",
        partition=DatasetPartition.POSITIONAL_DAILY,
        bar_timestamp_mode=BarTimestampMode.DAILY_SESSION,
        is_synthetic=True,
    )
    pipeline.ingest(CSVFileAdapter(b1, cfg), dataset_name="merged_daily", incremental=True, is_synthetic=True)
    pipeline.ingest(CSVFileAdapter(b2, cfg), dataset_name="merged_daily", incremental=True, is_synthetic=True)

    entry = catalog.get_entry("merged_daily")
    assert entry is not None
    assert entry.record_count == 3
    assert entry.symbol_count == 3
    assert entry.date_range_start is not None and "2025-01-01" in entry.date_range_start or "2025-01-02" in entry.date_range_start
    assert entry.date_range_end is not None and "2025-01-09" in entry.date_range_end or "2025-01-10" in entry.date_range_end


def test_duckdb_rejects_unsafe_view_identifiers(tmp_path: Path) -> None:
    storage = ParquetStorageManager(tmp_path / "processed")
    df = pd.DataFrame({"symbol": ["INFY"], "close": [1900.0]})
    storage.write(df, DatasetPartition.POSITIONAL_DAILY)

    with DuckDBQueryEngine(storage) as db:
        for bad_name in [
            "positional_daily; DROP TABLE x; --",
            "1invalid",
            "bad-name",
            "space name",
            "",
        ]:
            with pytest.raises(ValueError, match="Invalid DuckDB view identifier"):
                db.register_partition_view(
                    DatasetPartition.POSITIONAL_DAILY,
                    view_name=bad_name,
                )


def test_resolve_database_url_reads_settings() -> None:
    s_explicit = Settings(_env_file=None, database_url="postgresql+psycopg://u:p@db:5432/tis")
    assert resolve_database_url(s_explicit) == "postgresql+psycopg://u:p@db:5432/tis"

    s_parts = Settings(
        _env_file=None,
        database_url=None,
        postgres_user="alice",
        postgres_password="secret",
        postgres_host="pg.local",
        postgres_port=5433,
        postgres_db="tis_prod",
    )
    assert (
        resolve_database_url(s_parts)
        == "postgresql+psycopg://alice:secret@pg.local:5433/tis_prod"
    )
