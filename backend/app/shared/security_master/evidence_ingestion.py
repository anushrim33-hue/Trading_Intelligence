"""Provenance-first historical universe evidence ingestion pipeline (Phase 11.3.3).

Strict governance rules:
- Immutable raw evidence archive (never overwrites existing files).
- SHA-256 checksum verification & duplicate-document rejection.
- Extracted events ALWAYS start as PENDING_REVIEW (never auto-approved).
- Missing-ISIN events are quarantined (never guessed).
- Conflicting events are marked CONFLICTED and never silently resolved.
- Only manually VERIFIED events feed into HistoricalUniverseRegistry.
"""

from __future__ import annotations

import hashlib
import shutil
import uuid
from datetime import date, datetime, timezone
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel

from app.shared.data.pit import ensure_utc_timestamp
from app.shared.security_master.historical_universe import (
    HistoricalMembershipRecord,
    HistoricalUniverseRegistry,
    MembershipChangeType,
    MembershipVerificationStatus,
)


class EvidenceReviewStatus(StrEnum):
    PENDING_REVIEW = "PENDING_REVIEW"
    REMAIN_PENDING = "REMAIN_PENDING"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"
    CONFLICTED = "CONFLICTED"


_DISALLOWED_REVIEWERS = {"auto", "system", "model", "self", "script", "bot", "automated"}


class ReviewDecisionLogEntry(BaseModel):
    decision_id: str
    event_id: str
    from_status: EvidenceReviewStatus
    to_status: EvidenceReviewStatus
    reviewer_id: str
    reviewed_at: datetime
    decision_reason: str
    approval_reference: str | None = None


class SourceDocumentRecord(BaseModel):
    source_id: str
    publisher: str
    document_title: str
    original_url: str
    publication_date: date
    retrieval_date: datetime
    available_at: datetime
    sha256: str
    document_type: str
    raw_archive_path: str


class UniverseEvidenceEvent(BaseModel):
    event_id: str
    source_id: str
    index_name: str
    change_type: MembershipChangeType
    isin: str | None = None
    symbol: str
    effective_date: date | None = None
    raw_excerpt: str = ""
    review_status: EvidenceReviewStatus = EvidenceReviewStatus.PENDING_REVIEW
    reviewer: str | None = None
    review_rationale: str | None = None
    quarantine_reason: str | None = None


class EvidenceConflictRecord(BaseModel):
    conflict_id: str
    event_id_a: str
    event_id_b: str
    reason: str
    detected_at: datetime


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class UniverseEvidencePipeline:
    """Manages immutable evidence documents, review workflow, conflicts, and registry export."""

    def __init__(self, archive_dir: Path) -> None:
        self.archive_dir = archive_dir
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        self._documents: dict[str, SourceDocumentRecord] = {}
        self._doc_hashes: set[str] = set()
        self._events: dict[str, UniverseEvidenceEvent] = {}
        self._quarantine: list[UniverseEvidenceEvent] = []
        self._conflicts: list[EvidenceConflictRecord] = []
        self._review_history: list[ReviewDecisionLogEntry] = []

    def register_source_document(
        self,
        *,
        source_id: str,
        source_file: Path,
        publisher: str,
        document_title: str,
        original_url: str,
        publication_date: date,
        retrieval_date: datetime,
        document_type: str,
        expected_sha256: str | None = None,
        available_at: datetime | None = None,
    ) -> SourceDocumentRecord:
        if not source_file.exists():
            raise FileNotFoundError(f"Source evidence file not found: {source_file}")
        clean_id = source_id.strip()
        if clean_id in self._documents:
            raise ValueError(f"Duplicate source_id '{clean_id}'.")

        digest = _sha256_file(source_file)
        if expected_sha256 is not None and digest != expected_sha256.lower():
            raise ValueError(
                f"SHA-256 checksum mismatch for '{source_file.name}': expected {expected_sha256}, got {digest}."
            )
        if digest in self._doc_hashes:
            raise ValueError(f"Duplicate document content (SHA-256 already registered): {digest}.")

        dest = self.archive_dir / f"{clean_id}__{source_file.name}"
        if dest.exists():
            raise FileExistsError(f"Immutable archive refused to overwrite existing file: {dest}")
        shutil.copy2(source_file, dest)

        ret_utc = ensure_utc_timestamp(retrieval_date).to_pydatetime()
        avail_utc = (
            ensure_utc_timestamp(available_at).to_pydatetime()
            if available_at is not None
            else datetime(
                publication_date.year,
                publication_date.month,
                publication_date.day,
                0,
                0,
                tzinfo=timezone.utc,
            )
        )
        doc = SourceDocumentRecord(
            source_id=clean_id,
            publisher=publisher.strip(),
            document_title=document_title.strip(),
            original_url=original_url.strip(),
            publication_date=publication_date,
            retrieval_date=ret_utc,
            available_at=avail_utc,
            sha256=digest,
            document_type=document_type.strip(),
            raw_archive_path=str(dest),
        )
        self._documents[clean_id] = doc
        self._doc_hashes.add(digest)
        return doc

    def submit_extracted_event(
        self,
        *,
        source_id: str,
        index_name: str,
        change_type: MembershipChangeType,
        symbol: str,
        isin: str | None = None,
        effective_date: date | None = None,
        raw_excerpt: str = "",
    ) -> UniverseEvidenceEvent:
        if source_id not in self._documents:
            raise KeyError(f"Unknown source_id '{source_id}'. Register the source document first.")

        doc = self._documents[source_id]
        clean_isin = isin.strip().upper() if isin and isin.strip() else None
        clean_sym = symbol.strip().upper()
        clean_idx = index_name.strip().upper()
        event_id = f"uev_{uuid.uuid4().hex[:10]}"

        quarantine_reason: str | None = None
        if clean_isin is None:
            quarantine_reason = "MISSING_ISIN: Quarantined; ISIN must not be guessed."
        elif effective_date is None:
            quarantine_reason = "MISSING_EFFECTIVE_DATE: Effective date absent from source."
        elif effective_date < doc.publication_date:
            # Conservative sanity guard: flag unexpected pre-publication effective date for manual review
            quarantine_reason = (
                f"INVALID_EFFECTIVE_DATE: effective_date ({effective_date}) precedes "
                f"publication_date ({doc.publication_date})."
            )

        ev = UniverseEvidenceEvent(
            event_id=event_id,
            source_id=source_id,
            index_name=clean_idx,
            change_type=change_type,
            isin=clean_isin,
            symbol=clean_sym,
            effective_date=effective_date,
            raw_excerpt=raw_excerpt,
            review_status=EvidenceReviewStatus.PENDING_REVIEW,  # NEVER auto-approved
            quarantine_reason=quarantine_reason,
        )

        if quarantine_reason is not None:
            self._quarantine.append(ev)
            self._events[event_id] = ev
            return ev

        # Detect conflicting evidence against existing non-rejected events
        for other in self._events.values():
            if other.review_status == EvidenceReviewStatus.REJECTED or other.quarantine_reason is not None:
                continue
            if other.index_name == clean_idx and other.effective_date == effective_date:
                same_isin = other.isin == clean_isin
                same_sym = other.symbol == clean_sym
                if (same_isin or same_sym) and (
                    other.change_type != change_type or other.isin != clean_isin
                ):
                    ev = ev.model_copy(update={"review_status": EvidenceReviewStatus.CONFLICTED})
                    self._events[other.event_id] = other.model_copy(
                        update={"review_status": EvidenceReviewStatus.CONFLICTED}
                    )
                    self._conflicts.append(
                        EvidenceConflictRecord(
                            conflict_id=f"cnf_{uuid.uuid4().hex[:10]}",
                            event_id_a=other.event_id,
                            event_id_b=ev.event_id,
                            reason=(
                                f"Conflict on {clean_idx} {effective_date}: "
                                f"({other.isin}, {other.symbol}, {other.change_type.value}) vs "
                                f"({clean_isin}, {clean_sym}, {change_type.value})."
                            ),
                            detected_at=datetime.now(timezone.utc),
                        )
                    )
                    break

        self._events[event_id] = ev
        return ev

    def review_event(
        self,
        event_id: str,
        target_status: EvidenceReviewStatus,
        *,
        reviewer: str,
        rationale: str,
        approval_reference: str | None = None,
    ) -> UniverseEvidenceEvent:
        if event_id not in self._events:
            raise KeyError(f"Unknown event_id '{event_id}'.")
        clean_reviewer = reviewer.strip()
        if not clean_reviewer or clean_reviewer.lower() in _DISALLOWED_REVIEWERS:
            raise PermissionError("Manual human reviewer identity required.")
        clean_reason = rationale.strip()
        if not clean_reason:
            raise ValueError("Review decision requires a non-empty rationale.")

        ev = self._events[event_id]
        prev_status = ev.review_status
        if prev_status == EvidenceReviewStatus.VERIFIED and target_status == EvidenceReviewStatus.VERIFIED:
            raise ValueError(f"Duplicate approval prevented: event '{event_id}' is already VERIFIED.")
        if prev_status == EvidenceReviewStatus.REJECTED and target_status == EvidenceReviewStatus.VERIFIED:
            raise ValueError(f"Invalid transition: REJECTED event '{event_id}' cannot become VERIFIED directly.")
        if target_status == EvidenceReviewStatus.VERIFIED:
            if ev.quarantine_reason is not None:
                raise ValueError(f"Cannot verify quarantined event '{event_id}': {ev.quarantine_reason}")
            if ev.review_status == EvidenceReviewStatus.CONFLICTED:
                raise ValueError(f"Cannot verify conflicted event '{event_id}' without resolving conflict.")

        now_utc = datetime.now(timezone.utc)
        updated = ev.model_copy(
            update={
                "review_status": target_status,
                "reviewer": clean_reviewer,
                "review_rationale": clean_reason,
            }
        )
        self._events[event_id] = updated
        self._review_history.append(
            ReviewDecisionLogEntry(
                decision_id=f"rev_{uuid.uuid4().hex[:10]}",
                event_id=event_id,
                from_status=prev_status,
                to_status=target_status,
                reviewer_id=clean_reviewer,
                reviewed_at=now_utc,
                decision_reason=clean_reason,
                approval_reference=approval_reference,
            )
        )
        return updated

    def build_verified_universe_registry(self, index_name: str) -> HistoricalUniverseRegistry:
        """Convert ONLY manually VERIFIED events into a HistoricalUniverseRegistry."""
        target_idx = index_name.strip().upper()
        verified = [
            e
            for e in self._events.values()
            if e.index_name == target_idx
            and e.review_status == EvidenceReviewStatus.VERIFIED
            and e.isin is not None
            and e.effective_date is not None
        ]
        verified.sort(key=lambda e: (e.effective_date, e.isin, e.change_type.value))

        # Build [effective_from, effective_to) intervals per ISIN
        open_intervals: dict[str, dict] = {}
        closed_records: list[HistoricalMembershipRecord] = []

        for ev in verified:
            doc = self._documents[ev.source_id]
            assert ev.isin is not None and ev.effective_date is not None
            if ev.change_type in (MembershipChangeType.INITIAL_SNAPSHOT, MembershipChangeType.ADDITION):
                if ev.isin in open_intervals:
                    raise ValueError(f"Overlapping ADDITION/SNAPSHOT for already-active ISIN '{ev.isin}'.")
                open_intervals[ev.isin] = {
                    "index_name": target_idx,
                    "isin": ev.isin,
                    "symbol_at_event": ev.symbol,
                    "effective_from": ev.effective_date,
                    "announcement_date": doc.publication_date,
                    "available_at": doc.available_at,
                    "change_type": ev.change_type,
                    "source_id": ev.source_id,
                    "verification_status": MembershipVerificationStatus.VERIFIED,
                }
            elif ev.change_type in (
                MembershipChangeType.REMOVAL,
                MembershipChangeType.DELISTING,
                MembershipChangeType.SUSPENSION,
            ):
                if ev.isin not in open_intervals:
                    raise ValueError(
                        f"Cannot apply {ev.change_type.value} for '{ev.isin}' on {ev.effective_date}: no active interval."
                    )
                rec_data = open_intervals.pop(ev.isin)
                closed_records.append(
                    HistoricalMembershipRecord(
                        **rec_data,
                        effective_to=ev.effective_date,
                    )
                )

        for rec_data in open_intervals.values():
            closed_records.append(HistoricalMembershipRecord(**rec_data, effective_to=None))

        return HistoricalUniverseRegistry(closed_records)

    @property
    def quarantine(self) -> list[UniverseEvidenceEvent]:
        return list(self._quarantine)

    @property
    def conflicts(self) -> list[EvidenceConflictRecord]:
        return list(self._conflicts)

    @property
    def review_history(self) -> list[ReviewDecisionLogEntry]:
        return list(self._review_history)

    def coverage_report(self) -> dict:
        counts = {s.value: 0 for s in EvidenceReviewStatus}
        for ev in self._events.values():
            counts[ev.review_status.value] += 1
        return {
            "documents_registered": len(self._documents),
            "total_events": len(self._events),
            "events_by_status": counts,
            "quarantined_events": len(self._quarantine),
            "conflict_records": len(self._conflicts),
        }
