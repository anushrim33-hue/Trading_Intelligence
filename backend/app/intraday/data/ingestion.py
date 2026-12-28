"""Batch and incremental intraday CSV/Parquet ingestion pipeline with full failure auditing."""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from app.intraday.data.calendar import NSETradingCalendar
from app.intraday.data.catalog import IntradayCatalog
from app.intraday.data.schemas import (
    IntradayBarTimestampMode,
    IntradayCatalogEntry,
    IntradayIngestionRecord,
    IntradayInterval,
    IntradayQualityStatus,
    IntradayValidationReport,
)
from app.intraday.data.storage import IntradayStorageManager
from app.intraday.data.timestamps import normalize_bar_timestamps
from app.intraday.data.validation import validate_intraday_bars

logger = logging.getLogger("tis.intraday.ingestion")


def ingest_intraday_file(
    file_path: Path,
    *,
    dataset_name: str,
    instrument_id: str,
    symbol: str,
    interval: IntradayInterval,
    timestamp_mode: IntradayBarTimestampMode,
    storage: IntradayStorageManager,
    catalog: IntradayCatalog | None = None,
    calendar: NSETradingCalendar | None = None,
    provider: str = "file_provider",
    source_id: str = "intraday_file",
    incremental: bool = False,
    is_synthetic: bool = False,
) -> tuple[IntradayIngestionRecord, IntradayValidationReport]:
    """Ingest a 1m/5m CSV or Parquet file through normalization, validation, and atomic storage."""
    started = datetime.now(timezone.utc)
    run_id = uuid.uuid4().hex[:12]
    path = Path(file_path)

    stage = "read"
    rows_read = 0
    rows_validated = 0
    rows_rejected = 0
    rows_inserted = 0
    rows_updated = 0
    rows_written = 0
    dups_skipped = 0
    dup_in_batch = 0

    try:
        raw_df = pd.read_parquet(path) if path.suffix.lower() == ".parquet" else pd.read_csv(path)
        rows_read = int(len(raw_df))

        stage = "normalize"
        norm_df = normalize_bar_timestamps(raw_df, interval=interval, mode=timestamp_mode)
        if "symbol" not in norm_df.columns:
            norm_df["symbol"] = symbol.strip().upper()
        norm_df["instrument_id"] = instrument_id

        stage = "validate"
        valid_df, quarantined_df, report = validate_intraday_bars(
            norm_df,
            dataset_name=dataset_name,
            interval=interval,
            calendar=calendar,
        )
        rows_validated = int(len(valid_df))
        rows_rejected = int(len(quarantined_df))
        dup_in_batch = sum(
            i.affected_count for i in report.issues if i.rule_name == "duplicate_bars"
        )

        if not valid_df.empty:
            stage = "write"
            _, rows_written, rows_inserted, rows_updated, dups_skipped = (
                storage.write_partitioned_detailed(
                    valid_df,
                    instrument_id=instrument_id,
                    interval=interval,
                    incremental=incremental,
                )
            )
    except Exception as exc:
        completed = datetime.now(timezone.utc)
        error_msg = f"[{stage}] {exc}"
        logger.exception("Intraday ingestion failed for dataset=%s at stage=%s", dataset_name, stage)
        record = IntradayIngestionRecord(
            run_id=run_id,
            dataset_name=dataset_name,
            interval=interval,
            provider=provider,
            source_id=source_id,
            source_uri=str(path),
            incremental=incremental,
            is_synthetic=is_synthetic,
            rows_read=rows_read,
            rows_received=rows_read,
            rows_validated=rows_validated,
            rows_rejected=rows_rejected,
            rows_inserted=0,
            rows_updated=0,
            rows_skipped_duplicates=0,
            rows_written=0,
            rows_quarantined=rows_rejected,
            duplicates_detected=int(dup_in_batch),
            quality_status=IntradayQualityStatus.FAILED,
            partial_failure=False,
            failed_stage=stage,
            started_at=started,
            completed_at=completed,
            error_message=error_msg,
        )
        report = IntradayValidationReport(
            dataset_name=dataset_name,
            interval=interval,
            status=IntradayQualityStatus.FAILED,
            row_count=rows_read,
            quarantined_count=rows_rejected,
            checked_at=completed,
            issues=[],
        )
        if catalog is not None:
            catalog.record_run(record)
        return record, report

    completed = datetime.now(timezone.utc)
    partial_failure = rows_rejected > 0 and rows_validated > 0
    total_dups = dup_in_batch + dups_skipped

    record = IntradayIngestionRecord(
        run_id=run_id,
        dataset_name=dataset_name,
        interval=interval,
        provider=provider,
        source_id=source_id,
        source_uri=str(path),
        incremental=incremental,
        is_synthetic=is_synthetic,
        rows_read=rows_read,
        rows_received=rows_read,
        rows_validated=rows_validated,
        rows_rejected=rows_rejected,
        rows_inserted=rows_inserted,
        rows_updated=rows_updated,
        rows_skipped_duplicates=dups_skipped,
        rows_written=rows_written,
        rows_quarantined=rows_rejected,
        duplicates_detected=int(total_dups),
        quality_status=report.status,
        partial_failure=partial_failure,
        failed_stage=None,
        started_at=started,
        completed_at=completed,
    )

    if catalog is not None:
        catalog.record_run(record)
        if not valid_df.empty:
            t_dates = sorted(valid_df["trading_date"].dropna().unique().tolist())
            catalog.upsert_entry(
                IntradayCatalogEntry(
                    dataset_name=dataset_name,
                    instrument_id=instrument_id,
                    symbol=symbol.strip().upper(),
                    interval=interval,
                    trading_date_start=t_dates[0] if t_dates else None,
                    trading_date_end=t_dates[-1] if t_dates else None,
                    provider=provider,
                    record_count=rows_written,
                    last_ingestion_at=completed,
                    quality_status=report.status,
                    storage_path=str(storage.base_dir),
                    is_synthetic=is_synthetic,
                )
            )

    return record, report
