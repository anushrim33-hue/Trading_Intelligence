"""Phase 11.10 Part A — Corporate-Action Investigation Queue & Evidence Acquisition Store.

Strictly additive & non-destructive:
- Uses an isolated DeclarativeBase (_CAEvidenceBase) matching Phase 11.8.13 convention.
- Never touches existing human-review or Phase 11.9 tables.
- Never auto-verifies or auto-resolves any ISIN transition merely because a document exists.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    String,
    Text,
    UniqueConstraint,
    create_engine,
    select,
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class _CAEvidenceBase(DeclarativeBase):
    pass


class EvidenceClassification(StrEnum):
    VERIFIED_PRIMARY_EVIDENCE = "VERIFIED_PRIMARY_EVIDENCE"
    SECONDARY_REFERENCE_ONLY = "SECONDARY_REFERENCE_ONLY"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"
    NOT_FOUND = "NOT_FOUND"


class CAQueueStatus(StrEnum):
    NOT_YET_INVESTIGATED = "NOT_YET_INVESTIGATED"
    IN_PROGRESS = "IN_PROGRESS"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"
    NOT_FOUND = "NOT_FOUND"
    ACTION_FOUND_PENDING_VERIFICATION = "ACTION_FOUND_PENDING_VERIFICATION"
    VERIFIED_ACTION = "VERIFIED_ACTION"


class CAInvestigationQueueORM(_CAEvidenceBase):
    __tablename__ = "ca_investigation_queue"

    queue_id = Column(String(64), primary_key=True)
    transition_id = Column(String(80), nullable=True, index=True, unique=True)
    isin = Column(String(24), nullable=False, index=True)
    resulting_isin = Column(String(24), nullable=True, index=True)
    symbol_hint = Column(String(40), nullable=True, index=True)
    priority_tier = Column(String(20), nullable=False, index=True, default="TIER_1_CRITICAL")
    status = Column(String(48), nullable=False, index=True, default=CAQueueStatus.INSUFFICIENT_EVIDENCE.value)
    attempt_count = Column(Integer, nullable=False, default=0)
    evidence_doc_id = Column(String(64), nullable=True)
    notes = Column(Text, nullable=False, default="")
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class EvidenceAcquisitionRecordORM(_CAEvidenceBase):
    __tablename__ = "evidence_acquisition_record"
    __table_args__ = (
        UniqueConstraint("file_name", "sha256", name="uq_evidence_file_sha256"),
    )

    record_id = Column(String(64), primary_key=True)
    transition_id = Column(String(80), nullable=True, index=True)
    isin = Column(String(24), nullable=True, index=True)
    authority_tier = Column(String(40), nullable=False, index=True)
    source_institution = Column(String(120), nullable=False, default="UNKNOWN")
    source_url = Column(Text, nullable=False)
    file_name = Column(String(255), nullable=False)
    relative_path = Column(Text, nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    sha256 = Column(String(64), nullable=False, index=True)
    is_primary = Column(Boolean, nullable=False, default=False)
    classification = Column(String(40), nullable=False, default=EvidenceClassification.INSUFFICIENT_EVIDENCE.value)
    verification_status = Column(String(40), nullable=False, default="DOWNLOADED_PENDING_REVIEW")
    retrieval_date = Column(String(32), nullable=False)
    publication_date = Column(String(32), nullable=True)
    effective_date = Column(String(32), nullable=True)
    conflict_group_id = Column(String(64), nullable=True, index=True)
    notes = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class CAEvidenceRepository:
    """Resumable, idempotent repository for Phase 11.10 Part A evidence tracking."""

    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, future=True)
        _CAEvidenceBase.metadata.create_all(self.engine, checkfirst=True)
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def seed_transition_pairs_from_audit_json(self, audit_json_path: Path) -> dict[str, int]:
        """Idempotently seed ONLY the 41 unresolved ISIN transition pairs (never auto-resolving)."""
        rows = json.loads(audit_json_path.read_text(encoding="utf-8"))
        inserted = 0
        skipped = 0
        with self._session_factory() as session:
            for r in rows:
                tid = str(r["transition_id"])
                existing = session.execute(
                    select(CAInvestigationQueueORM).where(CAInvestigationQueueORM.transition_id == tid)
                ).scalar_one_or_none()
                if existing is not None:
                    skipped += 1
                    continue
                session.add(
                    CAInvestigationQueueORM(
                        queue_id=f"Q_{tid}",
                        transition_id=tid,
                        isin=str(r["old_isin"]).upper(),
                        resulting_isin=str(r["new_isin"]).upper(),
                        symbol_hint=str(r["symbol"]).upper(),
                        priority_tier="TIER_1_CRITICAL",
                        status=CAQueueStatus.INSUFFICIENT_EVIDENCE.value,
                        attempt_count=1,
                        notes=(
                            f"Seeded from {audit_json_path.name}; "
                            f"primary_circular_status={r.get('primary_circular_status', 'NOT_FOUND_LOCALLY')}; "
                            f"evidence_confidence={r.get('evidence_confidence', 'EXCHANGE_OBSERVED_ONLY')}."
                        ),
                        last_checked_at=datetime.now(timezone.utc),
                    )
                )
                inserted += 1
            session.commit()
        return {"inserted": inserted, "skipped_existing": skipped, "total_source_rows": len(rows)}

    def register_evidence(
        self,
        *,
        transition_id: str | None,
        isin: str | None,
        authority_tier: str,
        source_institution: str,
        source_url: str,
        file_name: str,
        relative_path: str,
        file_size_bytes: int,
        sha256: str,
        is_primary: bool,
        retrieval_date: str,
        publication_date: str | None = None,
        effective_date: str | None = None,
        classification: EvidenceClassification = EvidenceClassification.INSUFFICIENT_EVIDENCE,
        notes: str = "",
    ) -> dict[str, Any]:
        """Insert immutable evidence metadata; never auto-promotes to VERIFIED_PRIMARY_EVIDENCE."""
        norm_sha = sha256.strip().lower()
        if len(norm_sha) != 64 or any(c not in "0123456789abcdef" for c in norm_sha):
            raise ValueError("sha256 must be a valid 64-character hex string.")
        if file_size_bytes <= 0:
            raise ValueError("file_size_bytes must be > 0.")
        # Hard governance rule: downloaded evidence starts DOWNLOADED_PENDING_REVIEW
        if classification == EvidenceClassification.VERIFIED_PRIMARY_EVIDENCE and not is_primary:
            raise ValueError("Non-primary document cannot be classified VERIFIED_PRIMARY_EVIDENCE.")

        with self._session_factory() as session:
            dup = session.execute(
                select(EvidenceAcquisitionRecordORM).where(
                    EvidenceAcquisitionRecordORM.file_name == file_name,
                    EvidenceAcquisitionRecordORM.sha256 == norm_sha,
                )
            ).scalar_one_or_none()
            if dup is not None:
                raise ValueError(f"Duplicate evidence record for {file_name} ({norm_sha[:12]}).")

            # Detect conflicting records for same transition_id with different sha256
            conflict_group_id = None
            if transition_id:
                others = session.execute(
                    select(EvidenceAcquisitionRecordORM).where(
                        EvidenceAcquisitionRecordORM.transition_id == transition_id,
                        EvidenceAcquisitionRecordORM.sha256 != norm_sha,
                    )
                ).scalars().all()
                if others:
                    conflict_group_id = f"CONFLICT_{transition_id}"
                    classification = EvidenceClassification.CONFLICTING_EVIDENCE
                    for o in others:
                        o.conflict_group_id = conflict_group_id
                        o.classification = EvidenceClassification.CONFLICTING_EVIDENCE.value

            rec = EvidenceAcquisitionRecordORM(
                record_id=f"EV_{uuid.uuid4().hex[:16].upper()}",
                transition_id=transition_id,
                isin=isin.upper() if isin else None,
                authority_tier=authority_tier,
                source_institution=source_institution,
                source_url=source_url,
                file_name=file_name,
                relative_path=relative_path,
                file_size_bytes=file_size_bytes,
                sha256=norm_sha,
                is_primary=is_primary,
                classification=classification.value,
                verification_status="DOWNLOADED_PENDING_REVIEW",
                retrieval_date=retrieval_date,
                publication_date=publication_date,
                effective_date=effective_date,
                conflict_group_id=conflict_group_id,
                notes=notes,
            )
            session.add(rec)
            session.commit()
            return {
                "record_id": rec.record_id,
                "transition_id": rec.transition_id,
                "file_name": rec.file_name,
                "sha256": rec.sha256,
                "classification": rec.classification,
                "verification_status": rec.verification_status,
                "conflict_group_id": rec.conflict_group_id,
            }

    def list_queue(self, limit: int = 100) -> list[dict[str, Any]]:
        with self._session_factory() as session:
            rows = session.execute(
                select(CAInvestigationQueueORM).order_by(CAInvestigationQueueORM.transition_id).limit(limit)
            ).scalars().all()
            return [
                {
                    "queue_id": r.queue_id,
                    "transition_id": r.transition_id,
                    "isin": r.isin,
                    "resulting_isin": r.resulting_isin,
                    "symbol_hint": r.symbol_hint,
                    "priority_tier": r.priority_tier,
                    "status": r.status,
                    "attempt_count": r.attempt_count,
                }
                for r in rows
            ]
