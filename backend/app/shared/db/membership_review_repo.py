"""Persistent, append-only SQLAlchemy repository for historical Nifty 500 membership review (Phase 11.8.6).

Guarantees:
- Append-only MembershipReviewDecision and MembershipReviewAudit tables.
- Optimistic concurrency control via expected_version on MembershipReviewEventState.
- Idempotent duplicate request prevention via unique request_id.
- Never modifies original source events or deletes prior decisions.
- Never trusts caller-supplied reviewer identity in API routes (always derived from JWT).
"""

from __future__ import annotations

import json
import uuid
from collections import Counter
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    DateTime,
    Integer,
    String,
    Text,
    create_engine,
    select,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from app.shared.security_master.evidence_ingestion import _DISALLOWED_REVIEWERS
from app.shared.security_master.human_review_queue import (
    HumanReviewItemStatus,
    HumanReviewQueue,
    ReviewDecisionAction,
)


class _ReviewBase(DeclarativeBase):
    pass


class MembershipReviewEventStateRow(_ReviewBase):
    __tablename__ = "membership_review_event_state"

    event_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    current_review_status: Mapped[str] = mapped_column(String(48), nullable=False)
    latest_decision_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class MembershipReviewDecisionRow(_ReviewBase):
    __tablename__ = "membership_review_decision"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    event_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    decision: Mapped[str] = mapped_column(String(48), nullable=False)
    reviewer_user_id: Mapped[str] = mapped_column(String(128), nullable=False)
    reviewer_role: Mapped[str] = mapped_column(String(64), nullable=False)
    reviewer_reason: Mapped[str] = mapped_column(Text, nullable=False)
    reviewer_comments: Mapped[str] = mapped_column(Text, nullable=False, default="")
    evidence_reference: Mapped[str | None] = mapped_column(Text, nullable=True)
    correction_proposal_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    request_id: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)
    decision_version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class MembershipReviewAuditRow(_ReviewBase):
    __tablename__ = "membership_review_audit"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    event_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    actor_user_id: Mapped[str] = mapped_column(String(128), nullable=False)
    actor_role: Mapped[str] = mapped_column(String(64), nullable=False)
    previous_status: Mapped[str] = mapped_column(String(48), nullable=False)
    new_status: Mapped[str] = mapped_column(String(48), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    request_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


_ACTION_TO_STATUS = {
    ReviewDecisionAction.APPROVE: HumanReviewItemStatus.APPROVED.value,
    ReviewDecisionAction.REJECT: HumanReviewItemStatus.REJECTED.value,
    ReviewDecisionAction.REQUEST_MORE_EVIDENCE: HumanReviewItemStatus.MORE_EVIDENCE_REQUESTED.value,
    ReviewDecisionAction.MARK_CONFLICTED: HumanReviewItemStatus.CONFLICTED.value,
    ReviewDecisionAction.REQUEST_CORRECTION: HumanReviewItemStatus.CORRECTION_REQUESTED.value,
}


class MembershipReviewRepository:
    """Thread-safe, transactional repository for persistent human review decisions."""

    def __init__(self, database_url: str) -> None:
        connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
        self.engine = create_engine(database_url, connect_args=connect_args, future=True)
        self._session_factory = sessionmaker(bind=self.engine, class_=Session, expire_on_commit=False)

    def create_schema(self) -> None:
        _ReviewBase.metadata.create_all(self.engine)

    def get_state(self, event_id: str) -> dict[str, Any]:
        with self._session_factory() as session:
            row = session.get(MembershipReviewEventStateRow, event_id)
            if row is None:
                return {
                    "event_id": event_id,
                    "current_review_status": HumanReviewItemStatus.PENDING_REVIEW.value,
                    "latest_decision_id": None,
                    "version": 0,
                    "updated_at": None,
                }
            return {
                "event_id": row.event_id,
                "current_review_status": row.current_review_status,
                "latest_decision_id": row.latest_decision_id,
                "version": row.version,
                "updated_at": row.updated_at.isoformat() if row.updated_at else None,
            }

    def get_history(self, event_id: str) -> list[dict[str, Any]]:
        with self._session_factory() as session:
            rows = session.scalars(
                select(MembershipReviewDecisionRow)
                .where(MembershipReviewDecisionRow.event_id == event_id)
                .order_by(MembershipReviewDecisionRow.decision_version.asc())
            ).all()
            return [
                {
                    "id": r.id,
                    "event_id": r.event_id,
                    "decision": r.decision,
                    "reviewer_user_id": r.reviewer_user_id,
                    "reviewer_role": r.reviewer_role,
                    "reviewer_reason": r.reviewer_reason,
                    "reviewer_comments": r.reviewer_comments,
                    "evidence_reference": r.evidence_reference,
                    "correction_proposal": json.loads(r.correction_proposal_json) if r.correction_proposal_json else None,
                    "request_id": r.request_id,
                    "decision_version": r.decision_version,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in rows
            ]

    def get_audit_log(self, event_id: str) -> list[dict[str, Any]]:
        with self._session_factory() as session:
            rows = session.scalars(
                select(MembershipReviewAuditRow)
                .where(MembershipReviewAuditRow.event_id == event_id)
                .order_by(MembershipReviewAuditRow.timestamp.asc())
            ).all()
            return [
                {
                    "id": r.id,
                    "event_id": r.event_id,
                    "action": r.action,
                    "actor_user_id": r.actor_user_id,
                    "actor_role": r.actor_role,
                    "previous_status": r.previous_status,
                    "new_status": r.new_status,
                    "reason": r.reason,
                    "metadata": json.loads(r.metadata_json) if r.metadata_json else None,
                    "request_id": r.request_id,
                    "timestamp": r.timestamp.isoformat() if r.timestamp else None,
                }
                for r in rows
            ]

    def submit_decision(
        self,
        *,
        event_id: str,
        action: ReviewDecisionAction,
        reviewer_user_id: str,
        reviewer_role: str,
        reason: str,
        comments: str = "",
        evidence_reference: str | None = None,
        evidence_inspected: bool = False,
        request_id: str | None = None,
        expected_version: int | None = None,
        is_revoked: bool = False,
        is_superseded: bool = False,
        is_conflicted: bool = False,
        has_verified_isin: bool = True,
        correction_proposal: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        uid = reviewer_user_id.strip()
        role = reviewer_role.strip().lower()
        why = reason.strip()

        if not uid or uid.lower() in _DISALLOWED_REVIEWERS:
            raise ValueError(f"Disallowed or empty reviewer_user_id: {reviewer_user_id!r}")
        if not why or len(why) < 3:
            raise ValueError("A meaningful reviewer reason (min 3 characters) is required.")

        if action == ReviewDecisionAction.APPROVE:
            if not evidence_inspected:
                raise ValueError("Evidence inspection confirmation is required before APPROVE.")
            if is_revoked:
                raise ValueError(f"Cannot approve REVOKED event {event_id}.")
            if is_superseded:
                raise ValueError(f"Cannot approve SUPERSEDED event {event_id}.")
            if is_conflicted:
                raise ValueError(f"Cannot approve CONFLICTED event {event_id}.")
            if not has_verified_isin:
                raise ValueError(f"Cannot approve event {event_id} without a verified ISIN.")

        with self._session_factory.begin() as session:
            # Idempotent duplicate request_id check
            if request_id:
                existing = session.scalar(
                    select(MembershipReviewDecisionRow).where(
                        MembershipReviewDecisionRow.request_id == request_id
                    )
                )
                if existing is not None:
                    return {
                        "idempotent_replay": True,
                        "decision_id": existing.id,
                        "event_id": existing.event_id,
                        "decision": existing.decision,
                        "decision_version": existing.decision_version,
                    }

            state = session.get(MembershipReviewEventStateRow, event_id)
            prev_status = (
                state.current_review_status
                if state is not None
                else HumanReviewItemStatus.PENDING_REVIEW.value
            )
            current_ver = state.version if state is not None else 0

            if expected_version is not None and current_ver != expected_version:
                raise RuntimeError(
                    f"Optimistic concurrency conflict for {event_id}: expected version {expected_version}, got {current_ver}."
                )
            if action == ReviewDecisionAction.APPROVE and prev_status == HumanReviewItemStatus.APPROVED.value:
                raise ValueError(f"Duplicate approval blocked for already-APPROVED event {event_id}.")

            new_status = _ACTION_TO_STATUS[action]
            new_ver = current_ver + 1
            now_utc = datetime.now(timezone.utc)
            dec_id = f"DEC_{uuid.uuid4().hex[:12].upper()}"
            aud_id = f"AUD_{uuid.uuid4().hex[:12].upper()}"

            dec_row = MembershipReviewDecisionRow(
                id=dec_id,
                event_id=event_id,
                decision=action.value,
                reviewer_user_id=uid,
                reviewer_role=role,
                reviewer_reason=why,
                reviewer_comments=comments,
                evidence_reference=evidence_reference,
                correction_proposal_json=json.dumps(correction_proposal) if correction_proposal else None,
                request_id=request_id,
                decision_version=new_ver,
                created_at=now_utc,
            )
            aud_row = MembershipReviewAuditRow(
                id=aud_id,
                event_id=event_id,
                action=f"DECISION_{action.value}",
                actor_user_id=uid,
                actor_role=role,
                previous_status=prev_status,
                new_status=new_status,
                reason=why,
                metadata_json=json.dumps({"decision_id": dec_id, "version": new_ver}),
                request_id=request_id,
                timestamp=now_utc,
            )
            session.add(dec_row)
            session.add(aud_row)

            if state is None:
                session.add(
                    MembershipReviewEventStateRow(
                        event_id=event_id,
                        current_review_status=new_status,
                        latest_decision_id=dec_id,
                        version=new_ver,
                        updated_at=now_utc,
                    )
                )
            else:
                state.current_review_status = new_status
                state.latest_decision_id = dec_id
                state.version = new_ver
                state.updated_at = now_utc

            return {
                "idempotent_replay": False,
                "decision_id": dec_id,
                "audit_id": aud_id,
                "event_id": event_id,
                "decision": action.value,
                "previous_status": prev_status,
                "new_status": new_status,
                "decision_version": new_ver,
                "reviewer_user_id": uid,
                "created_at": now_utc.isoformat(),
            }

    def get_merged_stats(self, queue: HumanReviewQueue) -> dict[str, Any]:
        with self._session_factory() as session:
            states = {
                s.event_id: s.current_review_status
                for s in session.scalars(select(MembershipReviewEventStateRow)).all()
            }
        status_cnt: Counter[str] = Counter()
        year_cnt: Counter[int] = Counter()
        type_cnt: Counter[str] = Counter()
        for ev in queue.list_events():
            st = states.get(ev.event_id, HumanReviewItemStatus.PENDING_REVIEW.value)
            status_cnt[st] += 1
            year_cnt[ev.year] += 1
            type_cnt[ev.event_type] += 1
        return {
            "total_events": len(queue.list_events()),
            "by_review_status": dict(status_cnt),
            "by_year": dict(sorted(year_cnt.items())),
            "by_event_type": dict(type_cnt),
            "persisted_event_states_count": len(states),
            "persistence": "database",
        }
