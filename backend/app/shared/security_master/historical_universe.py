"""ISIN-primary historical index universe registry & survivorship-bias checks (Phase 11.3.1).

Infrastructure only: does NOT fabricate historical constituents, does NOT backfill
current index snapshots, and NEVER infers delistings from missing price records.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum

import pandas as pd
from pydantic import BaseModel, Field

from app.shared.data.pit import ensure_utc_timestamp


class MembershipVerificationStatus(StrEnum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    UNVERIFIED = "UNVERIFIED"


class MembershipChangeType(StrEnum):
    INITIAL_SNAPSHOT = "INITIAL_SNAPSHOT"
    ADDITION = "ADDITION"
    REMOVAL = "REMOVAL"
    SUSPENSION = "SUSPENSION"
    DELISTING = "DELISTING"
    RECONSTITUTION = "RECONSTITUTION"


_STATUS_RANK = {
    MembershipVerificationStatus.UNVERIFIED: 0,
    MembershipVerificationStatus.PARTIALLY_VERIFIED: 1,
    MembershipVerificationStatus.VERIFIED: 2,
}


class HistoricalMembershipRecord(BaseModel):
    """Effective-dated index membership record keyed primarily on ISIN."""

    index_name: str
    isin: str
    symbol_at_event: str
    effective_from: date
    effective_to: date | None = None  # exclusive upper bound; None = still active as of last verified snapshot
    announcement_date: date | None = None
    available_at: datetime | None = None  # UTC point-in-time availability timestamp
    change_type: MembershipChangeType = MembershipChangeType.INITIAL_SNAPSHOT
    source_id: str
    verification_status: MembershipVerificationStatus = MembershipVerificationStatus.UNVERIFIED
    notes: str | None = None


class SurvivorshipAuditResult(BaseModel):
    """Explicit result of survivorship-bias and coverage checks."""

    index_name: str
    start_date: date
    end_date: date
    is_survivorship_safe: bool
    issues: list[str] = Field(default_factory=list)
    status_counts: dict[str, int] = Field(default_factory=dict)
    price_absent_not_inferred_delisting: dict[str, list[str]] = Field(default_factory=dict)


class HistoricalUniverseRegistry:
    """Point-in-time, ISIN-keyed historical index constituent registry."""

    def __init__(self, records: list[HistoricalMembershipRecord]) -> None:
        normalized: list[HistoricalMembershipRecord] = []
        for r in records:
            avail = ensure_utc_timestamp(r.available_at).to_pydatetime() if r.available_at is not None else None
            normalized.append(
                r.model_copy(
                    update={
                        "index_name": r.index_name.strip().upper(),
                        "isin": r.isin.strip().upper(),
                        "symbol_at_event": r.symbol_at_event.strip().upper(),
                        "source_id": r.source_id.strip(),
                        "available_at": avail,
                    }
                )
            )
        self._records = sorted(
            normalized,
            key=lambda r: (r.index_name, r.isin, r.effective_from),
        )
        self._validate()

    def _validate(self) -> None:
        seen_keys: set[tuple[str, str, date]] = set()
        grouped: dict[tuple[str, str], list[HistoricalMembershipRecord]] = {}

        for rec in self._records:
            if not rec.index_name or not rec.isin or not rec.source_id:
                raise ValueError("index_name, isin, and source_id must be non-empty.")
            if rec.effective_to is not None and rec.effective_to <= rec.effective_from:
                raise ValueError(
                    f"Invalid membership interval for {rec.index_name}/{rec.isin}: "
                    f"effective_to ({rec.effective_to}) must be > effective_from ({rec.effective_from})."
                )
            key = (rec.index_name, rec.isin, rec.effective_from)
            if key in seen_keys:
                raise ValueError(f"Duplicate membership record detected: {key}")
            seen_keys.add(key)
            grouped.setdefault((rec.index_name, rec.isin), []).append(rec)

        for (idx_name, isin), recs in grouped.items():
            ordered = sorted(recs, key=lambda r: r.effective_from)
            for prev, curr in zip(ordered, ordered[1:]):
                if prev.effective_to is None or prev.effective_to > curr.effective_from:
                    raise ValueError(
                        f"Overlapping membership period for {idx_name}/{isin}: "
                        f"[{prev.effective_from}, {prev.effective_to}) overlaps "
                        f"[{curr.effective_from}, {curr.effective_to})."
                    )

    @property
    def records(self) -> list[HistoricalMembershipRecord]:
        return list(self._records)

    def get_members(
        self,
        index_name: str,
        as_of: date | datetime | pd.Timestamp,
        *,
        enforce_availability: bool = True,
        require_min_status: MembershipVerificationStatus | None = None,
        reject_unverified: bool = False,
    ) -> list[str]:
        """Return sorted constituent ISINs active at ``as_of``."""
        target_index = index_name.strip().upper()
        as_of_dt = ensure_utc_timestamp(as_of)
        as_of_date = as_of_dt.date()

        min_rank = -1
        if require_min_status is not None:
            min_rank = max(min_rank, _STATUS_RANK[require_min_status])
        if reject_unverified:
            min_rank = max(min_rank, _STATUS_RANK[MembershipVerificationStatus.PARTIALLY_VERIFIED])

        members: set[str] = set()
        for rec in self._records:
            if rec.index_name != target_index:
                continue
            if not (rec.effective_from <= as_of_date and (rec.effective_to is None or as_of_date < rec.effective_to)):
                continue
            if enforce_availability:
                if rec.available_at is None or ensure_utc_timestamp(rec.available_at) > as_of_dt:
                    continue
            if _STATUS_RANK[rec.verification_status] < min_rank:
                if reject_unverified and rec.verification_status == MembershipVerificationStatus.UNVERIFIED:
                    raise ValueError(
                        f"Unverified membership record rejected for {target_index}/{rec.isin} on {as_of_date}."
                    )
                continue
            members.add(rec.isin)
        return sorted(members)

    def is_member(
        self,
        index_name: str,
        isin: str,
        as_of: date | datetime | pd.Timestamp,
        *,
        enforce_availability: bool = True,
        require_min_status: MembershipVerificationStatus | None = None,
        reject_unverified: bool = False,
    ) -> bool:
        return isin.strip().upper() in set(
            self.get_members(
                index_name,
                as_of,
                enforce_availability=enforce_availability,
                require_min_status=require_min_status,
                reject_unverified=reject_unverified,
            )
        )

    def status_summary(self, index_name: str) -> dict[str, int]:
        target_index = index_name.strip().upper()
        counts = {s.value: 0 for s in MembershipVerificationStatus}
        for rec in self._records:
            if rec.index_name == target_index:
                counts[rec.verification_status.value] += 1
        return counts

    def audit_survivorship_safety(
        self,
        index_name: str,
        start_date: date,
        end_date: date,
        *,
        expected_count: int | None = None,
        observed_isins_by_date: dict[date, set[str]] | None = None,
    ) -> SurvivorshipAuditResult:
        """Detect current-only universe backfill, unverified data, and incomplete coverage."""
        if end_date < start_date:
            raise ValueError("end_date must be >= start_date.")
        target_index = index_name.strip().upper()
        idx_recs = [r for r in self._records if r.index_name == target_index]
        counts = self.status_summary(target_index)
        issues: list[str] = []
        price_absent: dict[str, list[str]] = {}

        if not idx_recs:
            issues.append("NO_MEMBERSHIP_EVIDENCE: No membership records found for index.")
            return SurvivorshipAuditResult(
                index_name=target_index,
                start_date=start_date,
                end_date=end_date,
                is_survivorship_safe=False,
                issues=issues,
                status_counts=counts,
            )

        earliest = min(r.effective_from for r in idx_recs)
        if start_date < earliest:
            issues.append(
                f"UNSUPPORTED_HISTORICAL_DATE: Requested start_date {start_date} precedes "
                f"earliest membership effective_from {earliest}."
            )

        unique_starts = {r.effective_from for r in idx_recs}
        if len(unique_starts) == 1 and all(r.effective_to is None for r in idx_recs):
            issues.append(
                "CURRENT_ONLY_SNAPSHOT_RISK: All records share a single effective_from with open-ended "
                "validity; cannot establish survivorship-safe historical membership."
            )

        if counts[MembershipVerificationStatus.UNVERIFIED.value] > 0:
            issues.append(
                f"UNVERIFIED_RECORDS_PRESENT: {counts[MembershipVerificationStatus.UNVERIFIED.value]} "
                "records are UNVERIFIED."
            )
        if counts[MembershipVerificationStatus.PARTIALLY_VERIFIED.value] > 0:
            issues.append(
                f"PARTIALLY_VERIFIED_RECORDS_PRESENT: "
                f"{counts[MembershipVerificationStatus.PARTIALLY_VERIFIED.value]} records are PARTIALLY_VERIFIED."
            )

        if observed_isins_by_date:
            for dt in sorted(observed_isins_by_date.keys()):
                if dt < start_date or dt > end_date:
                    continue
                active = self.get_members(target_index, dt, enforce_availability=False)
                if expected_count is not None and len(active) != expected_count:
                    issues.append(
                        f"INCOMPLETE_COVERAGE_{dt.isoformat()}: active_count={len(active)} != expected={expected_count}."
                    )
                missing_prices = sorted(set(active) - set(observed_isins_by_date[dt]))
                if missing_prices:
                    # Explicitly DO NOT infer delisting from missing prices
                    price_absent[dt.isoformat()] = missing_prices

        return SurvivorshipAuditResult(
            index_name=target_index,
            start_date=start_date,
            end_date=end_date,
            is_survivorship_safe=len(issues) == 0,
            issues=issues,
            status_counts=counts,
            price_absent_not_inferred_delisting=price_absent,
        )
