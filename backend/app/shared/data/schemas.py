"""Normalized schemas, partition metadata, and governance models for Phase 1."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field

SCHEMA_VERSION = "1.0.0"
MARKET_TIMEZONE = "Asia/Kolkata"
STORAGE_TIMEZONE = "UTC"


class MarketTrack(StrEnum):
    """Logical ownership track for each dataset partition."""

    POSITIONAL = "positional"
    INTRADAY = "intraday"
    SHARED = "shared"


class DatasetPartition(StrEnum):
    """Separated storage partitions for historical datasets."""

    POSITIONAL_DAILY = "positional_daily"
    INTRADAY_1M = "intraday_1m"
    INTRADAY_5M = "intraday_5m"
    BENCHMARKS = "benchmarks"
    FUNDAMENTALS = "fundamentals"
    CORPORATE_ACTIONS = "corporate_actions"
    UNIVERSE_MEMBERSHIP = "universe_membership"
    MACRO_VIX = "macro_vix"


class DataFrequency(StrEnum):
    """Canonical sampling frequency of a dataset."""

    DAILY = "1d"
    MIN_1 = "1m"
    MIN_5 = "5m"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"
    EVENT = "event"
    SNAPSHOT = "snapshot"


class QualityStatus(StrEnum):
    """Overall validation status for an ingested dataset batch."""

    PASSED = "passed"
    PASSED_WITH_WARNINGS = "passed_with_warnings"
    FAILED = "failed"


class IssueSeverity(StrEnum):
    """Severity level for an individual data quality finding."""

    WARNING = "warning"
    ERROR = "error"


class DatasetSpec(BaseModel):
    """Declarative schema and governance contract for a storage partition."""

    partition: DatasetPartition
    track: MarketTrack
    relative_path: str
    frequency: DataFrequency
    schema_version: str = SCHEMA_VERSION
    required_columns: tuple[str, ...]
    key_columns: tuple[str, ...]
    timestamp_column: str
    pit_columns: tuple[str, ...] = (
        "observation_date",
        "event_date",
        "available_at",
        "ingested_at",
        "source_id",
    )
    symbol_column: str | None = "symbol"
    is_ohlcv: bool = False
    is_intraday: bool = False


PIT_COLUMNS: tuple[str, ...] = (
    "observation_date",
    "event_date",
    "available_at",
    "ingested_at",
    "source_id",
)

PARTITION_SPECS: dict[DatasetPartition, DatasetSpec] = {
    DatasetPartition.POSITIONAL_DAILY: DatasetSpec(
        partition=DatasetPartition.POSITIONAL_DAILY,
        track=MarketTrack.POSITIONAL,
        relative_path="positional/daily",
        frequency=DataFrequency.DAILY,
        required_columns=(
            "symbol",
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume",
            *PIT_COLUMNS,
        ),
        key_columns=("symbol", "timestamp"),
        timestamp_column="timestamp",
        is_ohlcv=True,
        is_intraday=False,
    ),
    DatasetPartition.INTRADAY_1M: DatasetSpec(
        partition=DatasetPartition.INTRADAY_1M,
        track=MarketTrack.INTRADAY,
        relative_path="intraday/bars_1m",
        frequency=DataFrequency.MIN_1,
        required_columns=(
            "symbol",
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume",
            *PIT_COLUMNS,
        ),
        key_columns=("symbol", "timestamp"),
        timestamp_column="timestamp",
        is_ohlcv=True,
        is_intraday=True,
    ),
    DatasetPartition.INTRADAY_5M: DatasetSpec(
        partition=DatasetPartition.INTRADAY_5M,
        track=MarketTrack.INTRADAY,
        relative_path="intraday/bars_5m",
        frequency=DataFrequency.MIN_5,
        required_columns=(
            "symbol",
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume",
            *PIT_COLUMNS,
        ),
        key_columns=("symbol", "timestamp"),
        timestamp_column="timestamp",
        is_ohlcv=True,
        is_intraday=True,
    ),
    DatasetPartition.BENCHMARKS: DatasetSpec(
        partition=DatasetPartition.BENCHMARKS,
        track=MarketTrack.SHARED,
        relative_path="benchmarks",
        frequency=DataFrequency.DAILY,
        required_columns=(
            "index_name",
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume",
            *PIT_COLUMNS,
        ),
        key_columns=("index_name", "timestamp"),
        timestamp_column="timestamp",
        symbol_column="index_name",
        is_ohlcv=True,
        is_intraday=False,
    ),
    DatasetPartition.FUNDAMENTALS: DatasetSpec(
        partition=DatasetPartition.FUNDAMENTALS,
        track=MarketTrack.SHARED,
        relative_path="fundamentals",
        frequency=DataFrequency.QUARTERLY,
        required_columns=(
            "symbol",
            "metric_name",
            "metric_value",
            "period_type",
            *PIT_COLUMNS,
        ),
        key_columns=("symbol", "metric_name", "event_date", "period_type"),
        timestamp_column="available_at",
        symbol_column="symbol",
    ),
    DatasetPartition.CORPORATE_ACTIONS: DatasetSpec(
        partition=DatasetPartition.CORPORATE_ACTIONS,
        track=MarketTrack.SHARED,
        relative_path="corporate_actions",
        frequency=DataFrequency.EVENT,
        required_columns=(
            "symbol",
            "action_type",
            "adjustment_factor",
            "ex_date",
            *PIT_COLUMNS,
        ),
        key_columns=("symbol", "action_type", "ex_date"),
        timestamp_column="ex_date",
        symbol_column="symbol",
    ),
    DatasetPartition.UNIVERSE_MEMBERSHIP: DatasetSpec(
        partition=DatasetPartition.UNIVERSE_MEMBERSHIP,
        track=MarketTrack.SHARED,
        relative_path="universe_membership",
        frequency=DataFrequency.SNAPSHOT,
        required_columns=(
            "index_name",
            "symbol",
            "effective_from",
            "effective_to",
            *PIT_COLUMNS,
        ),
        key_columns=("index_name", "symbol", "effective_from"),
        timestamp_column="effective_from",
        symbol_column="symbol",
    ),
    DatasetPartition.MACRO_VIX: DatasetSpec(
        partition=DatasetPartition.MACRO_VIX,
        track=MarketTrack.SHARED,
        relative_path="macro_vix",
        frequency=DataFrequency.DAILY,
        required_columns=(
            "series_name",
            "timestamp",
            "value",
            *PIT_COLUMNS,
        ),
        key_columns=("series_name", "timestamp"),
        timestamp_column="timestamp",
        symbol_column="series_name",
    ),
}


class QualityIssue(BaseModel):
    """Structured record describing a single data quality issue."""

    rule_name: str
    severity: IssueSeverity
    message: str
    affected_count: int = Field(ge=0)
    sample_details: list[dict[str, Any]] = Field(default_factory=list)


class ValidationReport(BaseModel):
    """Aggregated validation outcome for a dataset batch."""

    dataset_name: str
    partition: DatasetPartition
    status: QualityStatus
    checked_at: datetime
    row_count: int = Field(ge=0)
    issues: list[QualityIssue] = Field(default_factory=list)

    @property
    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.WARNING)


class IngestionRecord(BaseModel):
    """Reproducible audit record for a single ingestion run."""

    run_id: str
    dataset_name: str
    partition: DatasetPartition
    track: MarketTrack
    provider: str
    source_id: str
    source_uri: str
    is_synthetic: bool = False
    incremental: bool = False
    content_sha256: str
    schema_version: str = SCHEMA_VERSION
    started_at: datetime
    completed_at: datetime
    rows_read: int = Field(ge=0)
    rows_written: int = Field(ge=0)
    duplicates_detected: int = Field(ge=0)
    quality_status: QualityStatus
    storage_path: str | None = None
    error_message: str | None = None


class CatalogEntry(BaseModel):
    """Data catalog metadata record describing a stored dataset."""

    dataset_name: str
    partition: DatasetPartition
    track: MarketTrack
    provider: str
    frequency: DataFrequency
    date_range_start: str | None = None
    date_range_end: str | None = None
    symbol_count: int = Field(default=0, ge=0)
    last_ingestion_at: datetime
    record_count: int = Field(default=0, ge=0)
    quality_status: QualityStatus
    schema_version: str = SCHEMA_VERSION
    storage_path: str
    is_synthetic: bool = False
    notes: str | None = None


DatasetProvenance = Literal["real", "synthetic_test"]
