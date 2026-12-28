"""Controlled human-review queue & append-only approval engine for historical Nifty 500 events (Phase 11.8.5).

Strict governance rules:
- AI/automated scripts may ONLY validate, prioritize, and build review packets.
- Reuses _DISALLOWED_REVIEWERS from evidence_ingestion.py — blocks auto/bot/script/system/self reviewers.
- Never modifies original event records; decisions & correction proposals are append-only.
- Prevents duplicate approvals, approval of revoked events, and approval without reason/reviewer.
- Priority (HIGH/MEDIUM/NORMAL) is strictly for review ordering and NEVER triggers approval.
"""

from __future__ import annotations

import csv
import uuid
from collections import Counter
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from app.shared.security_master.evidence_ingestion import _DISALLOWED_REVIEWERS

_AUTHORIZED_ROLES = {"reviewer", "admin", "lead_researcher", "governance_officer"}


class ReviewDecisionAction(StrEnum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    REQUEST_MORE_EVIDENCE = "REQUEST_MORE_EVIDENCE"
    MARK_CONFLICTED = "MARK_CONFLICTED"
    REQUEST_CORRECTION = "REQUEST_CORRECTION"


class HumanReviewPriority(StrEnum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    NORMAL = "NORMAL"


class HumanReviewItemStatus(StrEnum):
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    MORE_EVIDENCE_REQUESTED = "MORE_EVIDENCE_REQUESTED"
    CONFLICTED = "CONFLICTED"
    CORRECTION_REQUESTED = "CORRECTION_REQUESTED"


class ReviewQueueEvent(BaseModel):
    event_id: str
    year: int
    event_type: str
    symbol: str
    isin: str
    effective_date: str
    announcement_date: str = ""
    source_document: str = ""
    sha256: str = ""
    identity_verification: str = ""
    evidence_status: str = "OFFICIAL_EVIDENCE_INCOMPLETE"
    review_status: HumanReviewItemStatus = HumanReviewItemStatus.PENDING_REVIEW
    priority: HumanReviewPriority = HumanReviewPriority.NORMAL
    conflict_status: str = "NONE"
    supersedes_event_id: str | None = None
    is_revoked: bool = False


class HumanDecisionRecord(BaseModel):
    decision_id: str
    event_id: str
    action: ReviewDecisionAction
    from_status: HumanReviewItemStatus
    to_status: HumanReviewItemStatus
    reviewer_id: str
    reviewer_role: str
    decided_at_utc: datetime
    reason: str
    comments: str = ""
    correction_proposal_id: str | None = None


class HumanReviewQueue:
    """In-memory / serializable review queue with strict authorization & append-only audit log."""

    def __init__(self, events: list[ReviewQueueEvent] | None = None) -> None:
        self._events: dict[str, ReviewQueueEvent] = {}
        self._history: list[HumanDecisionRecord] = []
        self._proposals: list[dict[str, Any]] = []
        for ev in events or []:
            if ev.event_id in self._events:
                raise ValueError(f"Duplicate event_id in review queue: {ev.event_id}")
            self._events[ev.event_id] = ev

    @classmethod
    def from_review_status_csv(cls, csv_path: Path) -> "HumanReviewQueue":
        events: list[ReviewQueueEvent] = []
        with csv_path.open(encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                etype = (r.get("event_type") or "").strip().upper()
                has_sha = bool((r.get("sha256") or "").strip())
                is_rev = etype == "REVOCATION"
                conflict = (r.get("conflict_status") or "NONE").strip()
                if is_rev or conflict not in ("NONE", "RESOLVED_FROM_SOURCE_MANIFEST"):
                    prio = HumanReviewPriority.HIGH
                elif not has_sha:
                    prio = HumanReviewPriority.MEDIUM
                else:
                    prio = HumanReviewPriority.NORMAL
                ev_status = "PRIMARY_EVIDENCE_VERIFIED" if has_sha else "OFFICIAL_EVIDENCE_INCOMPLETE"
                events.append(
                    ReviewQueueEvent(
                        event_id=r["event_id"],
                        year=int(r["year"]),
                        event_type=etype,
                        symbol=r["symbol"],
                        isin=r["isin"],
                        effective_date=r["effective_date"],
                        announcement_date=r.get("announcement_date", ""),
                        source_document=r.get("source_document", ""),
                        sha256=r.get("sha256", ""),
                        identity_verification=r.get("identity_verification", ""),
                        evidence_status=ev_status,
                        review_status=HumanReviewItemStatus.PENDING_REVIEW,
                        priority=prio,
                        conflict_status=conflict,
                        is_revoked=is_rev,
                    )
                )
        return cls(events)

    def list_events(
        self,
        *,
        year: int | None = None,
        event_type: str | None = None,
        symbol: str | None = None,
        isin: str | None = None,
        review_status: HumanReviewItemStatus | None = None,
        priority: HumanReviewPriority | None = None,
    ) -> list[ReviewQueueEvent]:
        out: list[ReviewQueueEvent] = []
        for ev in self._events.values():
            if year is not None and ev.year != year:
                continue
            if event_type and ev.event_type != event_type.upper():
                continue
            if symbol and ev.symbol.upper() != symbol.upper():
                continue
            if isin and ev.isin.upper() != isin.upper():
                continue
            if review_status is not None and ev.review_status != review_status:
                continue
            if priority is not None and ev.priority != priority:
                continue
            out.append(ev)
        return out

    def get_event(self, event_id: str) -> ReviewQueueEvent:
        if event_id not in self._events:
            raise KeyError(f"Unknown review event_id: {event_id}")
        return self._events[event_id]

    def get_history(self, event_id: str | None = None) -> list[HumanDecisionRecord]:
        if event_id is None:
            return list(self._history)
        return [h for h in self._history if h.event_id == event_id]

    def get_stats(self) -> dict[str, Any]:
        statuses = Counter(e.review_status.value for e in self._events.values())
        years = Counter(e.year for e in self._events.values())
        types = Counter(e.event_type for e in self._events.values())
        prios = Counter(e.priority.value for e in self._events.values())
        return {
            "total_events": len(self._events),
            "by_review_status": dict(statuses),
            "by_year": dict(sorted(years.items())),
            "by_event_type": dict(types),
            "by_priority": dict(prios),
            "decision_history_count": len(self._history),
            "correction_proposals_count": len(self._proposals),
        }

    def get_batch_progress(self) -> list[dict[str, Any]]:
        by_yr: dict[int, list[ReviewQueueEvent]] = {}
        for ev in self._events.values():
            by_yr.setdefault(ev.year, []).append(ev)
        rows = []
        for yr in sorted(by_yr.keys()):
            evs = by_yr[yr]
            c = Counter(e.review_status.value for e in evs)
            rows.append(
                {
                    "batch_year": yr,
                    "total_events": len(evs),
                    "pending_review": c.get(HumanReviewItemStatus.PENDING_REVIEW.value, 0),
                    "approved": c.get(HumanReviewItemStatus.APPROVED.value, 0),
                    "rejected": c.get(HumanReviewItemStatus.REJECTED.value, 0),
                    "conflicted": c.get(HumanReviewItemStatus.CONFLICTED.value, 0),
                    "more_evidence_requested": c.get(HumanReviewItemStatus.MORE_EVIDENCE_REQUESTED.value, 0),
                    "correction_requested": c.get(HumanReviewItemStatus.CORRECTION_REQUESTED.value, 0),
                    "high_priority": sum(1 for e in evs if e.priority == HumanReviewPriority.HIGH),
                    "medium_priority": sum(1 for e in evs if e.priority == HumanReviewPriority.MEDIUM),
                    "normal_priority": sum(1 for e in evs if e.priority == HumanReviewPriority.NORMAL),
                }
            )
        return rows

    def submit_decision(
        self,
        *,
        event_id: str,
        action: ReviewDecisionAction,
        reviewer_id: str,
        reviewer_role: str,
        reason: str,
        comments: str = "",
        proposed_changes: dict[str, Any] | None = None,
    ) -> HumanDecisionRecord:
        rid = reviewer_id.strip()
        role = reviewer_role.strip().lower()
        why = reason.strip()

        if not rid or rid.lower() in _DISALLOWED_REVIEWERS:
            raise ValueError(f"Invalid or disallowed automated reviewer_id: {reviewer_id!r}")
        if role not in _AUTHORIZED_ROLES:
            raise PermissionError(f"Unauthorized reviewer_role: {reviewer_role!r}")
        if not why:
            raise ValueError("Decision reason is required.")

        ev = self.get_event(event_id)
        prev_status = ev.review_status

        if action == ReviewDecisionAction.APPROVE:
            if prev_status == HumanReviewItemStatus.APPROVED:
                raise ValueError(f"Duplicate approval blocked for already-APPROVED event {event_id}.")
            if ev.is_revoked:
                raise ValueError(f"Cannot approve REVOKED event {event_id}.")
            if prev_status == HumanReviewItemStatus.CONFLICTED or ev.conflict_status not in ("NONE", "RESOLVED_FROM_SOURCE_MANIFEST"):
                raise ValueError(f"Cannot approve CONFLICTED event {event_id}.")
            if not ev.isin.strip():
                raise ValueError(f"Cannot approve event {event_id} without verified ISIN.")
            new_status = HumanReviewItemStatus.APPROVED
        elif action == ReviewDecisionAction.REJECT:
            new_status = HumanReviewItemStatus.REJECTED
        elif action == ReviewDecisionAction.REQUEST_MORE_EVIDENCE:
            new_status = HumanReviewItemStatus.MORE_EVIDENCE_REQUESTED
        elif action == ReviewDecisionAction.MARK_CONFLICTED:
            new_status = HumanReviewItemStatus.CONFLICTED
        elif action == ReviewDecisionAction.REQUEST_CORRECTION:
            new_status = HumanReviewItemStatus.CORRECTION_REQUESTED
        else:
            raise ValueError(f"Unsupported review action: {action}")

        proposal_id: str | None = None
        if action == ReviewDecisionAction.REQUEST_CORRECTION:
            proposal_id = f"CORR_{uuid.uuid4().hex[:10].upper()}"
            self._proposals.append(
                {
                    "proposal_id": proposal_id,
                    "supersedes_event_id": event_id,
                    "proposed_by": rid,
                    "reason": why,
                    "proposed_changes": proposed_changes or {},
                    "created_at_utc": datetime.now(timezone.utc).isoformat(),
                }
            )

        decision = HumanDecisionRecord(
            decision_id=f"DEC_{uuid.uuid4().hex[:12].upper()}",
            event_id=event_id,
            action=action,
            from_status=prev_status,
            to_status=new_status,
            reviewer_id=rid,
            reviewer_role=role,
            decided_at_utc=datetime.now(timezone.utc),
            reason=why,
            comments=comments,
            correction_proposal_id=proposal_id,
        )
        # Update status via immutable copy; never mutate original identity/evidence fields
        self._events[event_id] = ev.model_copy(update={"review_status": new_status})
        self._history.append(decision)
        return decision
