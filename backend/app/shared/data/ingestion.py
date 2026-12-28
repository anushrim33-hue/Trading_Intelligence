"""Reproducible data ingestion pipeline with validation, PIT checks, and catalog logging."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone

import pandas as pd

from app.core.logging import get_logger
from app.shared.data.adapters import DataSourceAdapter
from app.shared.data.schemas import (
    CatalogEntry,
    IngestionRecord,
    PARTITION_SPECS,
    QualityStatus,
    SCHEMA_VERSION,
    ValidationReport,
)
from app.shared.data.storage import ParquetStorageManager
from app.shared.data.validation import validate_dataset
from app.shared.db.catalog import DataCatalogRepository

logger = get_logger("data.ingestion")


def _compute_dataframe_sha256(df: pd.DataFrame) -> str:
    """Compute a deterministic SHA-256 fingerprint of a DataFrame's content and columns."""
    hasher = hashlib.sha256()
    hasher.update(",".join(map(str, df.columns)).encode("utf-8"))
    if not df.empty:
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        hasher.update(csv_bytes)
    return hasher.hexdigest()


class DataIngestionPipeline:
    """Orchestrates adapter load -> validation -> Parquet write -> catalog & audit log."""

    def __init__(
        self,
        storage: ParquetStorageManager,
        catalog: DataCatalogRepository | None = None,
    ) -> None:
        self.storage = storage
        self.catalog = catalog

    def ingest(
        self,
        adapter: DataSourceAdapter,
        *,
        dataset_name: str,
        source_uri: str = "unspecified",
        filename: str = "data.parquet",
        incremental: bool = False,
        deduplicate_before_write: bool = False,
        write_on_error: bool = False,
        is_synthetic: bool = False,
        allowed_symbols: set[str] | None = None,
        expected_sessions: list[str | pd.Timestamp] | None = None,
    ) -> tuple[IngestionRecord, ValidationReport]:
        """Run a full reproducible ingestion cycle for the given adapter."""
        spec = PARTITION_SPECS[adapter.partition]
        run_id = uuid.uuid4().hex
        started_at = datetime.now(timezone.utc)
        storage_path: str | None = None
        error_message: str | None = None
        rows_written = 0
        duplicates_detected = 0

        try:
            df = adapter.load()
            rows_read = int(len(df))
            content_sha256 = _compute_dataframe_sha256(df)

            keys = [k for k in spec.key_columns if k in df.columns]
            if keys and not df.empty:
                duplicates_detected = int(df.duplicated(subset=keys, keep="first").sum())

            report = validate_dataset(
                df,
                partition=adapter.partition,
                dataset_name=dataset_name,
                allowed_symbols=allowed_symbols,
                expected_sessions=expected_sessions,
            )

            should_write = report.status != QualityStatus.FAILED or write_on_error
            if should_write and not df.empty:
                write_df = df
                if deduplicate_before_write and keys:
                    write_df = df.drop_duplicates(subset=keys, keep="first").reset_index(drop=True)
                target_path, total_rows, skipped_dups = self.storage.write(
                    write_df,
                    adapter.partition,
                    filename=filename,
                    incremental=incremental,
                )
                storage_path = str(target_path)
                rows_written = total_rows
                duplicates_detected += skipped_dups
                logger.info(
                    "Ingested dataset=%s partition=%s rows_read=%d rows_written=%d status=%s",
                    dataset_name,
                    adapter.partition.value,
                    rows_read,
                    rows_written,
                    report.status.value,
                )
            else:
                logger.warning(
                    "Skipped writing dataset=%s due to validation status=%s errors=%d",
                    dataset_name,
                    report.status.value,
                    report.error_count,
                )
        except Exception as exc:
            error_message = str(exc)
            logger.exception("Ingestion failed for dataset=%s", dataset_name)
            completed_at = datetime.now(timezone.utc)
            record = IngestionRecord(
                run_id=run_id,
                dataset_name=dataset_name,
                partition=adapter.partition,
                track=spec.track,
                provider=adapter.provider_name,
                source_id=adapter.source_id,
                source_uri=source_uri,
                is_synthetic=is_synthetic,
                incremental=incremental,
                content_sha256="",
                schema_version=SCHEMA_VERSION,
                started_at=started_at,
                completed_at=completed_at,
                rows_read=0,
                rows_written=0,
                duplicates_detected=0,
                quality_status=QualityStatus.FAILED,
                storage_path=None,
                error_message=error_message,
            )
            if self.catalog is not None:
                self.catalog.record_ingestion_run(record)
            report = ValidationReport(
                dataset_name=dataset_name,
                partition=adapter.partition,
                status=QualityStatus.FAILED,
                checked_at=completed_at,
                row_count=0,
                issues=[],
            )
            return record, report

        completed_at = datetime.now(timezone.utc)
        record = IngestionRecord(
            run_id=run_id,
            dataset_name=dataset_name,
            partition=adapter.partition,
            track=spec.track,
            provider=adapter.provider_name,
            source_id=adapter.source_id,
            source_uri=source_uri,
            is_synthetic=is_synthetic,
            incremental=incremental,
            content_sha256=content_sha256,
            schema_version=SCHEMA_VERSION,
            started_at=started_at,
            completed_at=completed_at,
            rows_read=rows_read,
            rows_written=rows_written,
            duplicates_detected=duplicates_detected,
            quality_status=report.status,
            storage_path=storage_path,
            error_message=error_message,
        )

        if self.catalog is not None:
            self.catalog.record_ingestion_run(record)
            self.catalog.record_quality_issues(
                run_id=run_id,
                dataset_name=dataset_name,
                issues=report.issues,
                detected_at=completed_at,
            )
            if storage_path is not None:
                # Compute catalog statistics from the complete stored/merged dataset
                # so incremental batches never shrink date ranges or symbol counts.
                catalog_df = (
                    self.storage.read(adapter.partition, filename=filename)
                    if incremental and self.storage.exists(adapter.partition, filename=filename)
                    else df
                )
                date_start: str | None = None
                date_end: str | None = None
                if spec.timestamp_column in catalog_df.columns and not catalog_df.empty:
                    ts_series = pd.to_datetime(
                        catalog_df[spec.timestamp_column], utc=True, errors="coerce"
                    ).dropna()
                    if not ts_series.empty:
                        date_start = ts_series.min().isoformat()
                        date_end = ts_series.max().isoformat()

                symbol_count = 0
                if spec.symbol_column and spec.symbol_column in catalog_df.columns:
                    symbol_count = int(catalog_df[spec.symbol_column].dropna().nunique())

                self.catalog.upsert_catalog_entry(
                    CatalogEntry(
                        dataset_name=dataset_name,
                        partition=adapter.partition,
                        track=spec.track,
                        provider=adapter.provider_name,
                        frequency=spec.frequency,
                        date_range_start=date_start,
                        date_range_end=date_end,
                        symbol_count=symbol_count,
                        last_ingestion_at=completed_at,
                        record_count=int(len(catalog_df)),
                        quality_status=report.status,
                        schema_version=SCHEMA_VERSION,
                        storage_path=storage_path,
                        is_synthetic=is_synthetic,
                    )
                )

        return record, report
