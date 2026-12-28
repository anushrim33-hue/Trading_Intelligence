"""Track A corporate-action integrity schema & point-in-time registry (Phase 11.8).

Strictly independent from Track B intraday corporate actions.
Never invents resulting ISINs, conversion ratios, or effective dates.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, Field

from app.shared.data.pit import ensure_utc_timestamp


class CorporateActionType(StrEnum):
    SPLIT = "SPLIT"
    CONSOLIDATION = "CONSOLIDATION"
    BONUS = "BONUS"
    RIGHTS = "RIGHTS"
    DIVIDEND = "DIVIDEND"
    MERGER = "MERGER"
    AMALGAMATION = "AMALGAMATION"
    DEMERGER = "DEMERGER"
    SYMBOL_CHANGE = "SYMBOL_CHANGE"
    ISIN_CHANGE = "ISIN_CHANGE"
    DELISTING = "DELISTING"
    SUSPENSION = "SUSPENSION"
    OTHER = "OTHER"


class CorporateActionReviewStatus(StrEnum):
    PENDING_REVIEW = "PENDING_REVIEW"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"
    CONFLICTED = "CONFLICTED"


class CorporateActionEvidenceStatus(StrEnum):
    PRIMARY_CIRCULAR_VERIFIED = "PRIMARY_CIRCULAR_VERIFIED"
    OFFICIAL_COMPANY_NOTICE_VERIFIED = "OFFICIAL_COMPANY_NOTICE_VERIFIED"
    OFFICIAL_EXCHANGE_EVIDENCE_ONLY = "OFFICIAL_EXCHANGE_EVIDENCE_ONLY"
    OBSERVED_TRANSITION_PRIMARY_NOTICE_PENDING = "OBSERVED_TRANSITION_PRIMARY_NOTICE_PENDING"
    CONFLICTED_EVIDENCE = "CONFLICTED_EVIDENCE"
    UNRESOLVED = "UNRESOLVED"


class CorporateActionRecord(BaseModel):
    action_id: str
    isin: str
    symbol_at_event: str | None = None
    action_type: CorporateActionType
    announcement_date: date | None = None
    available_at: datetime | None = None
    ex_date: date | None = None
    record_date: date | None = None
    effective_date: date | None = None
    payment_date: date | None = None
    ratio_or_terms: str | None = None
    ratio_numerator: float | None = None
    ratio_denominator: float | None = None
    cash_component: float | None = None
    currency: str = "INR"
    resulting_isin: str | None = None
    source_doc_id: str
    source_url: str | None = None
    source_publisher: str | None = None
    source_sha256: str
    source_file_size: int | None = None
    page_reference: str | None = None
    evidence_status: CorporateActionEvidenceStatus = CorporateActionEvidenceStatus.OBSERVED_TRANSITION_PRIMARY_NOTICE_PENDING
    review_status: CorporateActionReviewStatus = CorporateActionReviewStatus.PENDING_REVIEW
    reviewer_identity: str | None = None
    reviewed_at: datetime | None = None
    supersedes_action_id: str | None = None
    correction_reason: str | None = None
    related_event_id: str | None = None
    notes: str | None = None


class CorporateActionRegistry:
    """Immutable, provenance-backed corporate-action ledger with PIT queries."""

    def __init__(self, records: list[CorporateActionRecord] | None = None) -> None:
        self._records: list[CorporateActionRecord] = []
        self._by_id: dict[str, CorporateActionRecord] = {}
        for r in records or []:
            self.add(r)

    def add(self, record: CorporateActionRecord) -> None:
        sha = record.source_sha256.strip().lower()
        if len(sha) != 64 or any(ch not in "0123456789abcdef" for ch in sha):
            raise ValueError(f"Corporate action {record.action_id} requires a valid 64-char hex source_sha256.")
        if record.action_id in self._by_id:
            raise ValueError(f"Duplicate corporate action_id: {record.action_id}")
        if (
            record.announcement_date is not None
            and record.effective_date is not None
            and record.announcement_date > record.effective_date
        ):
            raise ValueError(
                f"Corporate action {record.action_id} has announcement_date {record.announcement_date} > effective_date {record.effective_date}."
            )
        if record.review_status == CorporateActionReviewStatus.VERIFIED and not (record.reviewer_identity or "").strip():
            raise ValueError(
                f"VERIFIED corporate action {record.action_id} requires an explicit reviewer_identity."
            )
        if record.ratio_numerator is not None and record.ratio_numerator <= 0:
            raise ValueError(f"Corporate action {record.action_id} ratio_numerator must be > 0.")
        if record.ratio_denominator is not None and record.ratio_denominator <= 0:
            raise ValueError(f"Corporate action {record.action_id} ratio_denominator must be > 0.")
        if record.supersedes_action_id is not None:
            if record.supersedes_action_id == record.action_id:
                raise ValueError(f"Circular supersession detected for {record.action_id}.")
            cur = record.supersedes_action_id
            visited = {record.action_id}
            while cur is not None:
                if cur in visited:
                    raise ValueError(f"Circular supersession chain detected involving {record.action_id}.")
                visited.add(cur)
                prev_rec = self._by_id.get(cur)
                cur = prev_rec.supersedes_action_id if prev_rec is not None else None
        if record.available_at is not None:
            record = record.model_copy(
                update={"available_at": ensure_utc_timestamp(record.available_at).to_pydatetime()}
            )
        if record.reviewed_at is not None:
            record = record.model_copy(
                update={"reviewed_at": ensure_utc_timestamp(record.reviewed_at).to_pydatetime()}
            )
        self._records.append(record)
        self._by_id[record.action_id] = record

    def list_all(self) -> list[CorporateActionRecord]:
        return list(self._records)

    def get_for_isin_as_of(
        self,
        isin: str,
        as_of: datetime,
        *,
        verified_only: bool = True,
    ) -> list[CorporateActionRecord]:
        target_isin = isin.strip().upper()
        as_of_utc = ensure_utc_timestamp(as_of).to_pydatetime()
        superseded = {
            r.supersedes_action_id
            for r in self._records
            if r.supersedes_action_id and (not verified_only or r.review_status == CorporateActionReviewStatus.VERIFIED)
        }
        out: list[CorporateActionRecord] = []
        for r in self._records:
            if r.isin.strip().upper() != target_isin:
                continue
            if verified_only and r.review_status != CorporateActionReviewStatus.VERIFIED:
                continue
            if r.action_id in superseded:
                continue
            if r.available_at is None or r.available_at > as_of_utc:
                continue
            out.append(r)
        return out
