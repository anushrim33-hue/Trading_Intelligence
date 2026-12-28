"""Anchor-gated historical index membership reconstruction workflow (Phase 11.5).

Reuses HistoricalUniverseRegistry directly. Strictly enforces:
- No reconstruction without an explicitly verified AnchorSnapshot.
- Never accepts PENDING_REVIEW, REJECTED, CONFLICTED, or unverified events.
- Handles ADDITION, REMOVAL, and REVOCATION (supersedes_event_id) chronologically.
- Preserves ISIN-primary identity and half-open [effective_from, effective_to) intervals.
- Produces a full auditable trail distinguishing real vs. synthetic fixtures.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field

from app.shared.data.pit import ensure_utc_timestamp
from app.shared.security_master.historical_universe import (
    HistoricalMembershipRecord,
    HistoricalUniverseRegistry,
    MembershipChangeType,
    MembershipVerificationStatus,
)


class EventReviewStatus(StrEnum):
    PENDING_REVIEW = "PENDING_REVIEW"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"
    CONFLICTED = "CONFLICTED"


class ReconstructionEventType(StrEnum):
    ADDITION = "ADDITION"
    REMOVAL = "REMOVAL"
    REVOCATION = "REVOCATION"
    CORRECTION = "CORRECTION"


class ReconstructionCoverageStatus(StrEnum):
    VERIFIED_COMPLETE = "VERIFIED_COMPLETE"
    VERIFIED_PARTIAL = "VERIFIED_PARTIAL"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONFLICTED = "CONFLICTED"
    NOT_RECONSTRUCTABLE = "NOT_RECONSTRUCTABLE"


class AnchorConstituent(BaseModel):
    isin: str
    symbol: str
    company_name: str = ""


class AnchorSnapshot(BaseModel):
    index_name: str
    snapshot_date: date
    publication_date: date
    source_id: str
    sha256: str
    verification_status: MembershipVerificationStatus
    is_synthetic: bool = False
    constituents: list[AnchorConstituent] = Field(default_factory=list)


class ReconstructionEvent(BaseModel):
    event_id: str
    index_name: str
    isin: str
    symbol: str
    event_type: ReconstructionEventType
    effective_date: date
    announcement_date: date | None = None
    available_at: datetime | None = None
    source_id: str
    review_status: EventReviewStatus = EventReviewStatus.PENDING_REVIEW
    supersedes_event_id: str | None = None
    notes: str | None = None


class ReconstructionAuditEntry(BaseModel):
    event_id: str
    action: str
    isin: str
    effective_date: date
    reason: str


class ReconstructionResult(BaseModel):
    index_name: str
    anchor_date: date
    is_synthetic: bool
    coverage_status: ReconstructionCoverageStatus = ReconstructionCoverageStatus.INSUFFICIENT_EVIDENCE
    training_eligible: bool = False
    active_constituents_count: int
    total_intervals: int
    applied_event_ids: list[str] = Field(default_factory=list)
    revoked_event_ids: list[str] = Field(default_factory=list)
    skipped_unapproved_event_ids: list[str] = Field(default_factory=list)
    audit_trail: list[ReconstructionAuditEntry] = Field(default_factory=list)


def reconstruct_historical_universe(
    anchor: AnchorSnapshot,
    events: list[ReconstructionEvent],
    *,
    allow_synthetic: bool = False,
) -> tuple[HistoricalUniverseRegistry, ReconstructionResult]:
    """Reconstruct an ISIN-primary HistoricalUniverseRegistry from a verified anchor + verified events."""
    if anchor.is_synthetic and not allow_synthetic:
        raise ValueError("Synthetic anchor snapshots are blocked unless allow_synthetic=True.")
    if anchor.verification_status != MembershipVerificationStatus.VERIFIED:
        raise ValueError(
            f"Anchor snapshot must be VERIFIED before reconstruction; got {anchor.verification_status}."
        )
    if not anchor.constituents:
        raise ValueError("Anchor snapshot must contain at least one constituent.")
    if not anchor.sha256.strip():
        raise ValueError("Anchor snapshot must include a non-empty SHA-256 provenance hash.")

    idx = anchor.index_name.strip().upper()

    # Check duplicate event IDs
    seen_ids: set[str] = set()
    for ev in events:
        if ev.event_id in seen_ids:
            raise ValueError(f"Duplicate event_id in reconstruction input: {ev.event_id}")
        seen_ids.add(ev.event_id)

    # Check duplicate ISINs in anchor
    anchor_isins: set[str] = set()
    active_open: dict[str, HistoricalMembershipRecord] = {}
    closed_records: list[HistoricalMembershipRecord] = []

    for c in anchor.constituents:
        isin = c.isin.strip().upper()
        if not isin:
            raise ValueError("Anchor constituent ISIN cannot be empty.")
        if isin in anchor_isins:
            raise ValueError(f"Duplicate ISIN in anchor snapshot: {isin}")
        anchor_isins.add(isin)
        active_open[isin] = HistoricalMembershipRecord(
            index_name=idx,
            isin=isin,
            symbol_at_event=c.symbol.strip().upper(),
            effective_from=anchor.snapshot_date,
            effective_to=None,
            announcement_date=anchor.publication_date,
            available_at=datetime(
                anchor.publication_date.year,
                anchor.publication_date.month,
                anchor.publication_date.day,
                0,
                0,
                tzinfo=timezone.utc,
            ),
            change_type=MembershipChangeType.INITIAL_SNAPSHOT,
            source_id=anchor.source_id,
            verification_status=MembershipVerificationStatus.VERIFIED,
            notes="synthetic_anchor" if anchor.is_synthetic else None,
        )

    # Identify explicitly VERIFIED revocations so superseded events are not applied
    revoked_targets: set[str] = set()
    revoked_event_ids: list[str] = []
    skipped_unapproved: list[str] = []
    audit_trail: list[ReconstructionAuditEntry] = []

    verified_events: list[ReconstructionEvent] = []
    for ev in events:
        if ev.index_name.strip().upper() != idx:
            raise ValueError(
                f"Event {ev.event_id} targets index {ev.index_name}, expected {idx}."
            )
        if ev.review_status != EventReviewStatus.VERIFIED:
            skipped_unapproved.append(ev.event_id)
            audit_trail.append(
                ReconstructionAuditEntry(
                    event_id=ev.event_id,
                    action="SKIPPED_UNAPPROVED",
                    isin=ev.isin.strip().upper(),
                    effective_date=ev.effective_date,
                    reason=f"review_status={ev.review_status}",
                )
            )
            continue
        if ev.event_type == ReconstructionEventType.REVOCATION:
            if not ev.supersedes_event_id:
                raise ValueError(f"REVOCATION event {ev.event_id} must set supersedes_event_id.")
            revoked_targets.add(ev.supersedes_event_id)
            revoked_event_ids.append(ev.event_id)
            audit_trail.append(
                ReconstructionAuditEntry(
                    event_id=ev.event_id,
                    action="REVOCATION_REGISTERED",
                    isin=ev.isin.strip().upper(),
                    effective_date=ev.effective_date,
                    reason=f"revokes={ev.supersedes_event_id}",
                )
            )
            continue
        verified_events.append(ev)

    # Sort chronologically; apply removals before additions on identical dates
    ordered = sorted(
        verified_events,
        key=lambda e: (e.effective_date, 0 if e.event_type == ReconstructionEventType.REMOVAL else 1, e.event_id),
    )

    applied_ids: list[str] = []
    for ev in ordered:
        isin = ev.isin.strip().upper()
        if ev.event_id in revoked_targets:
            audit_trail.append(
                ReconstructionAuditEntry(
                    event_id=ev.event_id,
                    action="SKIPPED_REVOKED",
                    isin=isin,
                    effective_date=ev.effective_date,
                    reason="superseded_by_verified_revocation",
                )
            )
            continue
        if ev.effective_date < anchor.snapshot_date:
            raise ValueError(
                f"Event {ev.event_id} effective_date {ev.effective_date} precedes anchor {anchor.snapshot_date}."
            )

        avail = ensure_utc_timestamp(ev.available_at).to_pydatetime() if ev.available_at else None

        if ev.event_type == ReconstructionEventType.ADDITION:
            if isin in active_open:
                raise ValueError(f"ADDITION {ev.event_id} conflicts with active membership for {isin}.")
            active_open[isin] = HistoricalMembershipRecord(
                index_name=idx,
                isin=isin,
                symbol_at_event=ev.symbol.strip().upper(),
                effective_from=ev.effective_date,
                effective_to=None,
                announcement_date=ev.announcement_date,
                available_at=avail,
                change_type=MembershipChangeType.ADDITION,
                source_id=ev.source_id,
                verification_status=MembershipVerificationStatus.VERIFIED,
                notes=ev.notes,
            )
            applied_ids.append(ev.event_id)
            audit_trail.append(
                ReconstructionAuditEntry(
                    event_id=ev.event_id,
                    action="APPLIED_ADDITION",
                    isin=isin,
                    effective_date=ev.effective_date,
                    reason="verified_addition",
                )
            )
        elif ev.event_type == ReconstructionEventType.REMOVAL:
            if isin not in active_open:
                raise ValueError(f"REMOVAL {ev.event_id} has no active membership for {isin}.")
            current = active_open.pop(isin)
            if ev.effective_date <= current.effective_from:
                raise ValueError(
                    f"REMOVAL {ev.event_id} effective_date {ev.effective_date} must be > "
                    f"effective_from {current.effective_from} for {isin}."
                )
            closed_records.append(current.model_copy(update={"effective_to": ev.effective_date}))
            applied_ids.append(ev.event_id)
            audit_trail.append(
                ReconstructionAuditEntry(
                    event_id=ev.event_id,
                    action="APPLIED_REMOVAL",
                    isin=isin,
                    effective_date=ev.effective_date,
                    reason="verified_removal",
                )
            )

    all_records = closed_records + list(active_open.values())
    registry = HistoricalUniverseRegistry(all_records)
    if skipped_unapproved:
        cov_status = ReconstructionCoverageStatus.VERIFIED_PARTIAL
    else:
        cov_status = ReconstructionCoverageStatus.VERIFIED_COMPLETE
    training_eligible = (not anchor.is_synthetic) and (cov_status == ReconstructionCoverageStatus.VERIFIED_COMPLETE)
    result = ReconstructionResult(
        index_name=idx,
        anchor_date=anchor.snapshot_date,
        is_synthetic=anchor.is_synthetic,
        coverage_status=cov_status,
        training_eligible=training_eligible,
        active_constituents_count=len(active_open),
        total_intervals=len(all_records),
        applied_event_ids=applied_ids,
        revoked_event_ids=revoked_event_ids,
        skipped_unapproved_event_ids=skipped_unapproved,
        audit_trail=audit_trail,
    )
    return registry, result
