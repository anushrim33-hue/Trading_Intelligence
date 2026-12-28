"""Phase 1 tests: CSV/Parquet ingestion, storage partitions, DuckDB, and catalog.

All data constructed in this module is explicitly synthetic test data stored
temporarily under pytest's `tmp_path`. It is never real market data.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from app.shared.data.adapters import (
    AdapterRegistry,
    BarTimestampMode,
    CSVFileAdapter,
    ColumnMappingConfig,
    ParquetFileAdapter,
)
from app.shared.data.ingestion import DataIngestionPipeline
from app.shared.data.schemas import DatasetPartition, MarketTrack, QualityStatus
from app.shared.data.storage import DuckDBQueryEngine, ParquetStorageManager
from app.shared.db.catalog import DataCatalogRepository


def _write_synthetic_positional_csv(path: Path) -> Path:
    df = pd.DataFrame(
        {
            "ticker": ["INFY", "INFY", "TCS"],
            "date": [
                "2025-01-02T15:30:00+05:30",
                "2025-01-03T15:30:00+05:30",
                "2025-01-02T15:30:00+05:30",
            ],
            "o": [1900.0, 1915.0, 4100.0],
            "h": [1925.0, 1930.0, 4140.0],
            "l": [1890.0, 1905.0, 4085.0],
            "c": [1910.0, 1922.0, 4125.0],
            "v": [1500000, 1200000, 980000],
        }
    )
    df.to_csv(path, index=False)
    return path


def _write_synthetic_intraday_csv(path: Path) -> Path:
    df = pd.DataFrame(
        {
            "symbol": ["RELIANCE", "RELIANCE"],
            "timestamp": [
                "2025-01-02T09:15:00+05:30",
                "2025-01-02T09:16:00+05:30",
            ],
            "open": [1250.0, 1252.0],
            "high": [1254.0, 1255.0],
            "low": [1249.0, 1251.0],
            "close": [1252.0, 1253.5],
            "volume": [45000, 32000],
        }
    )
    df.to_csv(path, index=False)
    return path


def test_csv_ingestion_parquet_duckdb_and_catalog(tmp_path: Path) -> None:
    csv_path = _write_synthetic_positional_csv(tmp_path / "synthetic_daily.csv")
    storage = ParquetStorageManager(tmp_path / "processed")
    catalog = DataCatalogRepository(f"sqlite:///{tmp_path / 'catalog.db'}")
    catalog.create_schema()

    adapter = CSVFileAdapter(
        csv_path,
        ColumnMappingConfig(
            provider_name="synthetic_csv_provider",
            source_id="synthetic_test_daily",
            partition=DatasetPartition.POSITIONAL_DAILY,
            bar_timestamp_mode=BarTimestampMode.DAILY_SESSION,
            column_map={
                "ticker": "symbol",
                "date": "timestamp",
                "o": "open",
                "h": "high",
                "l": "low",
                "c": "close",
                "v": "volume",
            },
            is_synthetic=True,
        ),
    )

    registry = AdapterRegistry()
    registry.register("synthetic_daily", adapter)
    assert registry.list_names() == ["synthetic_daily"]

    pipeline = DataIngestionPipeline(storage=storage, catalog=catalog)
    record, report = pipeline.ingest(
        registry.get("synthetic_daily"),
        dataset_name="synthetic_positional_daily",
        source_uri=str(csv_path),
        is_synthetic=True,
    )

    assert report.status == QualityStatus.PASSED
    assert record.rows_read == 3
    assert record.rows_written == 3
    assert record.is_synthetic is True
    assert len(record.content_sha256) == 64

    # Verify Parquet readback preserves UTC timestamps and schema
    loaded = storage.read(DatasetPartition.POSITIONAL_DAILY)
    assert len(loaded) == 3
    assert str(loaded["timestamp"].dt.tz) == "UTC"
    assert set(loaded["symbol"]) == {"INFY", "TCS"}

    # Verify DuckDB query directly over Parquet partition
    with DuckDBQueryEngine(storage, db_path=tmp_path / "warehouse.duckdb") as db:
        result = db.query_positional(
            "SELECT symbol, COUNT(*) AS bars, MAX(close) AS max_close "
            "FROM positional_daily GROUP BY symbol ORDER BY symbol"
        )
    assert list(result["symbol"]) == ["INFY", "TCS"]
    assert list(result["bars"]) == [2, 1]

    # Verify catalog metadata entry and ingestion audit trail
    entry = catalog.get_entry("synthetic_positional_daily")
    assert entry is not None
    assert entry.track == MarketTrack.POSITIONAL
    assert entry.record_count == 3
    assert entry.symbol_count == 2
    assert entry.quality_status == QualityStatus.PASSED
    assert entry.is_synthetic is True

    runs = catalog.list_ingestion_runs("synthetic_positional_daily")
    assert len(runs) == 1
    assert runs[0].content_sha256 == record.content_sha256


def test_parquet_adapter_and_incremental_ingestion(tmp_path: Path) -> None:
    storage = ParquetStorageManager(tmp_path / "processed")
    pipeline = DataIngestionPipeline(storage=storage)

    batch1 = pd.DataFrame(
        {
            "symbol": ["INFY"],
            "timestamp": ["2025-01-02T15:30:00+05:30"],
            "open": [1900.0],
            "high": [1920.0],
            "low": [1895.0],
            "close": [1915.0],
            "volume": [1000000],
        }
    )
    batch2 = pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": [
                "2025-01-02T15:30:00+05:30",  # duplicate of batch1
                "2025-01-03T15:30:00+05:30",  # new bar
            ],
            "open": [1900.0, 1916.0],
            "high": [1920.0, 1935.0],
            "low": [1895.0, 1910.0],
            "close": [1915.0, 1928.0],
            "volume": [1000000, 1100000],
        }
    )
    p1 = tmp_path / "b1.parquet"
    p2 = tmp_path / "b2.parquet"
    batch1.to_parquet(p1, index=False)
    batch2.to_parquet(p2, index=False)

    cfg = ColumnMappingConfig(
        provider_name="synthetic_parquet",
        source_id="synthetic_test_pq",
        partition=DatasetPartition.POSITIONAL_DAILY,
        bar_timestamp_mode=BarTimestampMode.DAILY_SESSION,
        is_synthetic=True,
    )
    rec1, rep1 = pipeline.ingest(
        ParquetFileAdapter(p1, cfg),
        dataset_name="inc_daily",
        incremental=True,
        is_synthetic=True,
    )
    assert rep1.status == QualityStatus.PASSED
    assert rec1.rows_written == 1

    rec2, rep2 = pipeline.ingest(
        ParquetFileAdapter(p2, cfg),
        dataset_name="inc_daily",
        incremental=True,
        is_synthetic=True,
    )
    assert rep2.status == QualityStatus.PASSED
    assert rec2.rows_written == 2
    assert rec2.duplicates_detected == 1


def test_positional_and_intraday_dataset_separation(tmp_path: Path) -> None:
    pos_csv = _write_synthetic_positional_csv(tmp_path / "pos.csv")
    intra_csv = _write_synthetic_intraday_csv(tmp_path / "intra_1m.csv")

    storage = ParquetStorageManager(tmp_path / "processed")
    catalog = DataCatalogRepository(f"sqlite:///{tmp_path / 'catalog.db'}")
    catalog.create_schema()
    pipeline = DataIngestionPipeline(storage=storage, catalog=catalog)

    pipeline.ingest(
        CSVFileAdapter(
            pos_csv,
            ColumnMappingConfig(
                provider_name="synthetic",
                source_id="syn_pos",
                partition=DatasetPartition.POSITIONAL_DAILY,
                bar_timestamp_mode=BarTimestampMode.DAILY_SESSION,
                column_map={
                    "ticker": "symbol",
                    "date": "timestamp",
                    "o": "open",
                    "h": "high",
                    "l": "low",
                    "c": "close",
                    "v": "volume",
                },
                is_synthetic=True,
            ),
        ),
        dataset_name="pos_daily",
        is_synthetic=True,
    )
    pipeline.ingest(
        CSVFileAdapter(
            intra_csv,
            ColumnMappingConfig(
                provider_name="synthetic",
                source_id="syn_intra_1m",
                partition=DatasetPartition.INTRADAY_1M,
                bar_timestamp_mode=BarTimestampMode.BAR_START,
                is_synthetic=True,
            ),
        ),
        dataset_name="intra_1m",
        is_synthetic=True,
    )

    pos_path = storage.get_dataset_file(DatasetPartition.POSITIONAL_DAILY)
    intra_path = storage.get_dataset_file(DatasetPartition.INTRADAY_1M)
    assert pos_path != intra_path
    assert "positional" in pos_path.parts
    assert "intraday" in intra_path.parts

    with DuckDBQueryEngine(storage) as db:
        pos_df = db.query_positional()
        intra_df = db.query_intraday(interval="1m")

    assert set(pos_df["symbol"]) == {"INFY", "TCS"}
    assert set(intra_df["symbol"]) == {"RELIANCE"}

    assert [e.dataset_name for e in catalog.list_entries(track=MarketTrack.POSITIONAL)] == [
        "pos_daily"
    ]
    assert [e.dataset_name for e in catalog.list_entries(track=MarketTrack.INTRADAY)] == [
        "intra_1m"
    ]
