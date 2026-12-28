"""Persistent SQLAlchemy-backed model governance registry (Phase 10.2).

Preserves Phase 9 sequential lifecycle rules and manual-only approval:
- Never automatically approves a model.
- Prevents duplicate ``(model_type, model_version, track)``.
- Persists full manifests across restarts in ``governed_models``.
- Appends immutable transition events to ``governance_decisions`` and ``audit_events``.
- Blocks self-approval by the model creator unless approver role is ``ADMIN``.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from pydantic import BaseModel
from sqlalchemy import Engine, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.shared.db.models import Base
from app.shared.db.paper_models import (
    AuditEventORM,
    GovernanceDecisionORM,
    GovernedModelORM,
)

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "RESEARCH": {"DEVELOPMENT", "REJECTED"},
    "DEVELOPMENT": {"INTERNAL_VALIDATION", "REJECTED"},
    "INTERNAL_VALIDATION": {"INDEPENDENT_VALIDATION", "REJECTED"},
    "INDEPENDENT_VALIDATION": {"APPROVED_FOR_PAPER_TRADING", "REJECTED"},
    "APPROVED_FOR_PAPER_TRADING": {"PAPER_MONITORING", "RETIRED"},
    "PAPER_MONITORING": {"RETIRED"},
    "RETIRED": set(),
    "REJECTED": set(),
}


class PersistedModelView(BaseModel):
    model_id: str
    track: str
    model_name: str
    model_type: str
    model_version: str
    dataset_version: str
    feature_registry_version: str
    target_definition: str
    training_period: str
    validation_period: str
    validation_report_ref: str | None
    manifest: dict
    metrics: dict
    limitations: list[str]
    state: str
    created_by: str
    approved_by: str | None
    approved_at: datetime | None
    rejection_reason: str | None
    created_at: datetime
    updated_at: datetime
    audit_history: list[dict]


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _to_view(row: GovernedModelORM, history: list[GovernanceDecisionORM]) -> PersistedModelView:
    return PersistedModelView(
        model_id=row.model_id,
        track=row.track,
        model_name=row.model_name,
        model_type=row.model_type,
        model_version=row.model_version,
        dataset_version=row.dataset_version,
        feature_registry_version=row.feature_registry_version,
        target_definition=row.target_definition,
        training_period=row.training_period,
        validation_period=row.validation_period,
        validation_report_ref=row.validation_report_ref,
        manifest=json.loads(row.manifest_json or "{}"),
        metrics=json.loads(row.metrics_json or "{}"),
        limitations=json.loads(row.limitations_json or "[]"),
        state=row.state,
        created_by=row.created_by,
        approved_by=row.approved_by,
        approved_at=row.approved_at,
        rejection_reason=row.rejection_reason,
        created_at=row.created_at,
        updated_at=row.updated_at,
        audit_history=[
            {
                "event_id": h.decision_id,
                "from_state": h.from_state,
                "to_state": h.to_state,
                "approver": h.approver,
                "rationale": h.rationale,
                "holdout_exposed": h.holdout_exposed,
                "timestamp": h.created_at.isoformat(),
            }
            for h in history
        ],
    )


class PersistentGovernanceService:
    """SQLAlchemy-backed governance registry surviving process restarts."""

    def __init__(self, database_url: str) -> None:
        self.engine: Engine = create_engine(database_url, future=True)
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)
        Base.metadata.create_all(self.engine)

    def register(
        self,
        *,
        model_id: str,
        track: str,
        model_name: str,
        dataset_version: str,
        feature_version: str,
        target_definition: str,
        training_period: str,
        validation_period: str,
        model_type: str = "research_model",
        model_version: str = "v1",
        validation_report_ref: str | None = None,
        manifest: dict | None = None,
        metrics: dict | None = None,
        limitations: list[str] | None = None,
        actor: str = "researcher",
    ) -> PersistedModelView:
        if track not in ("positional", "intraday"):
            raise ValueError("track must be 'positional' or 'intraday'.")
        now = _now()
        with self._session_factory() as session:
            if session.get(GovernedModelORM, model_id) is not None:
                raise ValueError(f"Model ID '{model_id}' already registered.")
            row = GovernedModelORM(
                model_id=model_id,
                track=track,
                model_name=model_name,
                model_type=model_type,
                model_version=model_version,
                dataset_version=dataset_version,
                feature_registry_version=feature_version,
                target_definition=target_definition,
                training_period=training_period,
                validation_period=validation_period,
                validation_report_ref=validation_report_ref,
                manifest_json=json.dumps(manifest or {}, default=str),
                metrics_json=json.dumps(metrics or {}, default=str),
                limitations_json=json.dumps(limitations or [], default=str),
                state="RESEARCH",
                created_by=actor,
                created_at=now,
                updated_at=now,
            )
            session.add(row)
            dec = GovernanceDecisionORM(
                decision_id=f"gov_{uuid.uuid4().hex[:10]}",
                model_id=model_id,
                track=track,
                from_state=None,
                to_state="RESEARCH",
                approver=actor,
                rationale="Initial registration in RESEARCH state.",
                holdout_exposed=False,
                created_at=now,
            )
            session.add(dec)
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="governance",
                    action="MODEL_REGISTERED",
                    actor=actor,
                    entity_type="governed_model",
                    entity_id=model_id,
                    details_json=json.dumps(
                        {"track": track, "model_type": model_type, "model_version": model_version}
                    ),
                    created_at=now,
                )
            )
            try:
                session.commit()
            except IntegrityError as exc:
                session.rollback()
                raise ValueError(
                    f"Duplicate model version '{model_type}:{model_version}' for track '{track}'."
                ) from exc
            return _to_view(row, [dec])

    def transition(
        self,
        model_id: str,
        target_state: str,
        *,
        approver: str,
        approver_role: str = "ADMIN",
        rationale: str,
        holdout_exposed: bool = False,
        rejection_reason: str | None = None,
    ) -> PersistedModelView:
        if not approver.strip() or approver.strip().lower() in {"auto", "system", "model", "self"}:
            raise PermissionError("Model lifecycle transitions require explicit human approver identity.")
        if not rationale.strip():
            raise ValueError("Transition requires a non-empty rationale.")

        now = _now()
        with self._session_factory() as session:
            row = session.get(GovernedModelORM, model_id)
            if row is None:
                raise KeyError(f"Unknown model_id '{model_id}'.")
            allowed = ALLOWED_TRANSITIONS.get(row.state, set())
            if target_state not in allowed:
                raise ValueError(
                    f"Invalid transition for '{model_id}': {row.state} -> {target_state}."
                )
            if target_state == "APPROVED_FOR_PAPER_TRADING":
                if approver.strip().lower() == row.created_by.strip().lower() and approver_role != "ADMIN":
                    raise PermissionError(
                        f"Self-approval blocked: '{approver}' created '{model_id}' and requires ADMIN or independent reviewer."
                    )
                if holdout_exposed:
                    raise PermissionError(
                        f"Cannot approve '{model_id}' for paper trading: final holdout was exposed."
                    )
                metrics = json.loads(row.metrics_json or "{}")
                if not metrics:
                    raise PermissionError(
                        f"Cannot approve '{model_id}' for paper trading: missing empirical validation metrics."
                    )
                row.approved_by = approver.strip()
                row.approved_at = now
            if target_state == "REJECTED":
                row.rejection_reason = rejection_reason or rationale.strip()

            prev_state = row.state
            row.state = target_state
            row.updated_at = now

            dec = GovernanceDecisionORM(
                decision_id=f"gov_{uuid.uuid4().hex[:10]}",
                model_id=model_id,
                track=row.track,
                from_state=prev_state,
                to_state=target_state,
                approver=approver.strip(),
                rationale=rationale.strip(),
                holdout_exposed=holdout_exposed,
                created_at=now,
            )
            session.add(dec)
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="governance",
                    action="MODEL_LIFECYCLE_DECISION",
                    actor=approver.strip(),
                    entity_type="governed_model",
                    entity_id=model_id,
                    details_json=json.dumps(
                        {
                            "from_state": prev_state,
                            "to_state": target_state,
                            "holdout_exposed": holdout_exposed,
                        }
                    ),
                    created_at=now,
                )
            )
            session.commit()
            history = list(
                session.scalars(
                    select(GovernanceDecisionORM)
                    .where(GovernanceDecisionORM.model_id == model_id)
                    .order_by(GovernanceDecisionORM.created_at.asc())
                ).all()
            )
            return _to_view(row, history)

    def get(self, model_id: str) -> PersistedModelView:
        with self._session_factory() as session:
            row = session.get(GovernedModelORM, model_id)
            if row is None:
                raise KeyError(f"Unknown model_id '{model_id}'.")
            history = list(
                session.scalars(
                    select(GovernanceDecisionORM)
                    .where(GovernanceDecisionORM.model_id == model_id)
                    .order_by(GovernanceDecisionORM.created_at.asc())
                ).all()
            )
            return _to_view(row, history)

    def list_models(self, track: str | None = None) -> list[PersistedModelView]:
        with self._session_factory() as session:
            stmt = select(GovernedModelORM).order_by(GovernedModelORM.created_at.desc())
            if track:
                stmt = stmt.where(GovernedModelORM.track == track)
            rows = list(session.scalars(stmt).all())
            out: list[PersistedModelView] = []
            for row in rows:
                history = list(
                    session.scalars(
                        select(GovernanceDecisionORM)
                        .where(GovernanceDecisionORM.model_id == row.model_id)
                        .order_by(GovernanceDecisionORM.created_at.asc())
                    ).all()
                )
                out.append(_to_view(row, history))
            return out
