"""Data catalog repository backed by SQLAlchemy.

Target production database: PostgreSQL (configured via `Settings.database_url`).
Note: PostgreSQL integration is UNVERIFIED until tested against a live PostgreSQL
instance with `psycopg` installed. Automated unit tests currently use SQLite.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy import Engine, create_engine, select
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, get_settings
from app.shared.data.schemas import (
    CatalogEntry,
    DataFrequency,
    DatasetPartition,
    IngestionRecord,
    MarketTrack,
    QualityIssue,
    QualityStatus,
)
from app.shared.db.models import Base, DataCatalogORM, DataQualityIssueORM, IngestionRunORM


class DataCatalogRepository:
    """CRUD interface for dataset catalog metadata, ingestion runs, and quality issues."""

    def __init__(self, database_url: str) -> None:
        self.engine: Engine = create_engine(database_url, future=True)
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def create_schema(self) -> None:
        """Create metadata tables if they do not exist."""
        Base.metadata.create_all(self.engine)

    def upsert_catalog_entry(self, entry: CatalogEntry) -> None:
        """Insert or update a dataset metadata entry."""
        with self._session_factory() as session:
            existing = session.get(DataCatalogORM, entry.dataset_name)
            if existing is None:
                row = DataCatalogORM(
                    dataset_name=entry.dataset_name,
                    partition=entry.partition.value,
                    track=entry.track.value,
                    provider=entry.provider,
                    frequency=entry.frequency.value,
                    date_range_start=entry.date_range_start,
                    date_range_end=entry.date_range_end,
                    symbol_count=entry.symbol_count,
                    last_ingestion_at=entry.last_ingestion_at,
                    record_count=entry.record_count,
                    quality_status=entry.quality_status.value,
                    schema_version=entry.schema_version,
                    storage_path=entry.storage_path,
                    is_synthetic=entry.is_synthetic,
                    notes=entry.notes,
                )
                session.add(row)
            else:
                existing.partition = entry.partition.value
                existing.track = entry.track.value
                existing.provider = entry.provider
                existing.frequency = entry.frequency.value
                existing.date_range_start = entry.date_range_start
                existing.date_range_end = entry.date_range_end
                existing.symbol_count = entry.symbol_count
                existing.last_ingestion_at = entry.last_ingestion_at
                existing.record_count = entry.record_count
                existing.quality_status = entry.quality_status.value
                existing.schema_version = entry.schema_version
                existing.storage_path = entry.storage_path
                existing.is_synthetic = entry.is_synthetic
                existing.notes = entry.notes
            session.commit()

    def get_entry(self, dataset_name: str) -> CatalogEntry | None:
        with self._session_factory() as session:
            row = session.get(DataCatalogORM, dataset_name)
            if row is None:
                return None
            return self._to_catalog_entry(row)

    def list_entries(self, track: MarketTrack | None = None) -> list[CatalogEntry]:
        with self._session_factory() as session:
            stmt = select(DataCatalogORM).order_by(DataCatalogORM.dataset_name)
            if track is not None:
                stmt = stmt.where(DataCatalogORM.track == track.value)
            rows = session.scalars(stmt).all()
            return [self._to_catalog_entry(r) for r in rows]

    def record_ingestion_run(self, record: IngestionRecord) -> None:
        with self._session_factory() as session:
            session.add(
                IngestionRunORM(
                    run_id=record.run_id,
                    dataset_name=record.dataset_name,
                    partition=record.partition.value,
                    track=record.track.value,
                    provider=record.provider,
                    source_id=record.source_id,
                    source_uri=record.source_uri,
                    is_synthetic=record.is_synthetic,
                    incremental=record.incremental,
                    content_sha256=record.content_sha256,
                    schema_version=record.schema_version,
                    started_at=record.started_at,
                    completed_at=record.completed_at,
                    rows_read=record.rows_read,
                    rows_written=record.rows_written,
                    duplicates_detected=record.duplicates_detected,
                    quality_status=record.quality_status.value,
                    storage_path=record.storage_path,
                    error_message=record.error_message,
                )
            )
            session.commit()

    def record_quality_issues(
        self,
        *,
        run_id: str,
        dataset_name: str,
        issues: list[QualityIssue],
        detected_at: datetime | None = None,
    ) -> None:
        if not issues:
            return
        timestamp = detected_at or datetime.now(timezone.utc)
        with self._session_factory() as session:
            for issue in issues:
                session.add(
                    DataQualityIssueORM(
                        run_id=run_id,
                        dataset_name=dataset_name,
                        rule_name=issue.rule_name,
                        severity=issue.severity.value,
                        message=issue.message,
                        affected_count=issue.affected_count,
                        sample_details_json=json.dumps(issue.sample_details, default=str),
                        detected_at=timestamp,
                    )
                )
            session.commit()

    def list_quality_issues(self, dataset_name: str) -> list[DataQualityIssueORM]:
        with self._session_factory() as session:
            stmt = (
                select(DataQualityIssueORM)
                .where(DataQualityIssueORM.dataset_name == dataset_name)
                .order_by(DataQualityIssueORM.id.asc())
            )
            return list(session.scalars(stmt).all())

    def list_ingestion_runs(self, dataset_name: str | None = None) -> list[IngestionRunORM]:
        with self._session_factory() as session:
            stmt = select(IngestionRunORM).order_by(IngestionRunORM.started_at.desc())
            if dataset_name:
                stmt = stmt.where(IngestionRunORM.dataset_name == dataset_name)
            return list(session.scalars(stmt).all())

    @staticmethod
    def _to_catalog_entry(row: DataCatalogORM) -> CatalogEntry:
        return CatalogEntry(
            dataset_name=row.dataset_name,
            partition=DatasetPartition(row.partition),
            track=MarketTrack(row.track),
            provider=row.provider,
            frequency=DataFrequency(row.frequency),
            date_range_start=row.date_range_start,
            date_range_end=row.date_range_end,
            symbol_count=row.symbol_count,
            last_ingestion_at=row.last_ingestion_at,
            record_count=row.record_count,
            quality_status=QualityStatus(row.quality_status),
            schema_version=row.schema_version,
            storage_path=row.storage_path,
            is_synthetic=row.is_synthetic,
            notes=row.notes,
        )


def resolve_database_url(settings: Settings | None = None) -> str:
    """Resolve SQLAlchemy database URL from application settings."""
    cfg = settings or get_settings()
    if cfg.database_url:
        return cfg.database_url
    return (
        f"postgresql+psycopg://{cfg.postgres_user}:{cfg.postgres_password}"
        f"@{cfg.postgres_host}:{cfg.postgres_port}/{cfg.postgres_db}"
    )


def get_catalog_repository(settings: Settings | None = None) -> DataCatalogRepository:
    """Create a DataCatalogRepository wired to application `DATABASE_URL` settings."""
    return DataCatalogRepository(database_url=resolve_database_url(settings))
