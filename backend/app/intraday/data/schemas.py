"""Independent schemas and enums for Track B intraday data engineering."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

INTRADAY_SCHEMA_VERSION = "1.0.0"
EXCHANGE_TIMEZONE = "Asia/Kolkata"
STORAGE_TIMEZONE = "UTC"


class IntradayInterval(StrEnum):
    """Supported intraday bar intervals."""

    MIN_1 = "1m"
    MIN_5 = "5m"

    @property
    def minutes(self) -> int:
        return 1 if self == IntradayInterval.MIN_1 else 5


class IntradayBarTimestampMode(StrEnum):
    """Explicit bar timestamp semantics (never silently assumed)."""

    BAR_START = "bar_start"
    BAR_END = "bar_end"
    UNKNOWN = "unknown"


class IntradayQualityStatus(StrEnum):
    """Validation outcome for an intraday ingestion batch."""

    PASSED = "passed"
    PASSED_WITH_WARNINGS = "passed_with_warnings"
    FAILED = "failed"


class IntradayQualityIssue(BaseModel):
    """Structured intraday data quality issue."""

    rule_name: str
    severity: str  # "error" or "warning"
    message: str
    affected_count: int = Field(ge=0)
    sample_details: list[dict[str, Any]] = Field(default_factory=list)


class IntradayValidationReport(BaseModel):
    """Aggregated validation outcome for one intraday batch."""

    dataset_name: str
    interval: IntradayInterval
    status: IntradayQualityStatus
    row_count: int = Field(ge=0)
    quarantined_count: int = Field(ge=0)
    checked_at: datetime
    issues: list[IntradayQualityIssue] = Field(default_factory=list)


class IntradayCatalogEntry(BaseModel):
    """Independent metadata catalog entry for Track B intraday datasets."""

    dataset_name: str
    instrument_id: str
    symbol: str
    interval: IntradayInterval
    trading_date_start: str | None = None
    trading_date_end: str | None = None
    provider: str
    record_count: int = Field(ge=0)
    last_ingestion_at: datetime
    quality_status: IntradayQualityStatus
    schema_version: str = INTRADAY_SCHEMA_VERSION
    storage_path: str
    is_synthetic: bool = False


class IntradayIngestionRecord(BaseModel):
    """Reproducible audit log entry for an intraday ingestion run."""

    run_id: str
    dataset_name: str
    interval: IntradayInterval
    provider: str
    source_id: str
    source_uri: str
    incremental: bool = False
    is_synthetic: bool = False
    rows_read: int = Field(ge=0)
    rows_received: int = Field(default=0, ge=0)
    rows_validated: int = Field(default=0, ge=0)
    rows_rejected: int = Field(default=0, ge=0)
    rows_inserted: int = Field(default=0, ge=0)
    rows_updated: int = Field(default=0, ge=0)
    rows_skipped_duplicates: int = Field(default=0, ge=0)
    rows_written: int = Field(ge=0)
    rows_quarantined: int = Field(ge=0)
    duplicates_detected: int = Field(ge=0)
    quality_status: IntradayQualityStatus
    partial_failure: bool = False
    failed_stage: str | None = None
    started_at: datetime
    completed_at: datetime
    error_message: str | None = None
