"""Repository for research experiments, backtest runs, governance logs, audit events, and preferences."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from pydantic import BaseModel
from sqlalchemy import Engine, create_engine, select
from sqlalchemy.orm import sessionmaker

from app.shared.db.models import Base
from app.shared.db.paper_models import (
    AuditEventORM,
    BacktestRunORM,
    GovernanceDecisionORM,
    ResearchExperimentORM,
    UserPreferenceORM,
)


class ExperimentView(BaseModel):
    experiment_id: str
    name: str
    track: str
    model_name: str
    dataset_version: str
    status: str
    metrics: dict
    notes: str | None
    created_at: datetime


class BacktestRunView(BaseModel):
    run_id: str
    strategy_id: str
    track: str
    date_start: str | None
    date_end: str | None
    status: str
    is_synthetic: bool
    metrics: dict
    notes: str | None
    created_at: datetime


class GovernanceDecisionView(BaseModel):
    decision_id: str
    model_id: str
    track: str
    from_state: str | None
    to_state: str
    approver: str
    rationale: str
    holdout_exposed: bool
    created_at: datetime


class AuditEventView(BaseModel):
    event_id: str
    category: str
    action: str
    actor: str
    entity_type: str
    entity_id: str
    details: dict
    created_at: datetime


def _now() -> datetime:
    return datetime.now(timezone.utc)


class WorkspaceRepository:
    """SQLAlchemy-backed persistence for Phase 10 research workspace metadata."""

    def __init__(self, database_url: str) -> None:
        self.engine: Engine = create_engine(database_url, future=True)
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)
        Base.metadata.create_all(self.engine)

    def create_experiment(
        self,
        *,
        name: str,
        track: str,
        model_name: str,
        dataset_version: str = "unassigned",
        status: str = "RECORDED",
        metrics: dict | None = None,
        notes: str | None = None,
        actor: str = "researcher",
    ) -> ExperimentView:
        now = _now()
        exp_id = f"exp_{uuid.uuid4().hex[:10]}"
        with self._session_factory() as session:
            row = ResearchExperimentORM(
                experiment_id=exp_id,
                name=name.strip(),
                track=track,
                model_name=model_name.strip(),
                dataset_version=dataset_version.strip(),
                status=status,
                metrics_json=json.dumps(metrics or {}, default=str),
                notes=notes,
                created_at=now,
            )
            session.add(row)
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="experiments",
                    action="EXPERIMENT_CREATED",
                    actor=actor,
                    entity_type="research_experiment",
                    entity_id=exp_id,
                    details_json=json.dumps({"name": name, "track": track}),
                    created_at=now,
                )
            )
            session.commit()
            return ExperimentView(
                experiment_id=row.experiment_id,
                name=row.name,
                track=row.track,
                model_name=row.model_name,
                dataset_version=row.dataset_version,
                status=row.status,
                metrics=metrics or {},
                notes=row.notes,
                created_at=row.created_at,
            )

    def list_experiments(self, track: str | None = None) -> list[ExperimentView]:
        with self._session_factory() as session:
            stmt = select(ResearchExperimentORM).order_by(ResearchExperimentORM.created_at.desc())
            if track:
                stmt = stmt.where(ResearchExperimentORM.track == track)
            return [
                ExperimentView(
                    experiment_id=r.experiment_id,
                    name=r.name,
                    track=r.track,
                    model_name=r.model_name,
                    dataset_version=r.dataset_version,
                    status=r.status,
                    metrics=json.loads(r.metrics_json),
                    notes=r.notes,
                    created_at=r.created_at,
                )
                for r in session.scalars(stmt).all()
            ]

    def create_backtest_run(
        self,
        *,
        strategy_id: str,
        track: str,
        date_start: str | None = None,
        date_end: str | None = None,
        status: str = "PENDING_DATA",
        is_synthetic: bool = False,
        metrics: dict | None = None,
        notes: str | None = None,
        actor: str = "researcher",
    ) -> BacktestRunView:
        now = _now()
        run_id = f"bt_{uuid.uuid4().hex[:10]}"
        with self._session_factory() as session:
            row = BacktestRunORM(
                run_id=run_id,
                strategy_id=strategy_id.strip(),
                track=track,
                date_start=date_start,
                date_end=date_end,
                status=status,
                is_synthetic=is_synthetic,
                metrics_json=json.dumps(metrics or {}, default=str),
                notes=notes,
                created_at=now,
            )
            session.add(row)
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="backtests",
                    action="BACKTEST_RECORDED",
                    actor=actor,
                    entity_type="backtest_run",
                    entity_id=run_id,
                    details_json=json.dumps({"strategy_id": strategy_id, "track": track}),
                    created_at=now,
                )
            )
            session.commit()
            return BacktestRunView(
                run_id=row.run_id,
                strategy_id=row.strategy_id,
                track=row.track,
                date_start=row.date_start,
                date_end=row.date_end,
                status=row.status,
                is_synthetic=row.is_synthetic,
                metrics=metrics or {},
                notes=row.notes,
                created_at=row.created_at,
            )

    def list_backtest_runs(self, track: str | None = None) -> list[BacktestRunView]:
        with self._session_factory() as session:
            stmt = select(BacktestRunORM).order_by(BacktestRunORM.created_at.desc())
            if track:
                stmt = stmt.where(BacktestRunORM.track == track)
            return [
                BacktestRunView(
                    run_id=r.run_id,
                    strategy_id=r.strategy_id,
                    track=r.track,
                    date_start=r.date_start,
                    date_end=r.date_end,
                    status=r.status,
                    is_synthetic=r.is_synthetic,
                    metrics=json.loads(r.metrics_json),
                    notes=r.notes,
                    created_at=r.created_at,
                )
                for r in session.scalars(stmt).all()
            ]

    def record_governance_decision(
        self,
        *,
        model_id: str,
        track: str,
        from_state: str | None,
        to_state: str,
        approver: str,
        rationale: str,
        holdout_exposed: bool = False,
    ) -> GovernanceDecisionView:
        now = _now()
        decision_id = f"gov_{uuid.uuid4().hex[:10]}"
        with self._session_factory() as session:
            row = GovernanceDecisionORM(
                decision_id=decision_id,
                model_id=model_id,
                track=track,
                from_state=from_state,
                to_state=to_state,
                approver=approver,
                rationale=rationale,
                holdout_exposed=holdout_exposed,
                created_at=now,
            )
            session.add(row)
            session.add(
                AuditEventORM(
                    event_id=f"aud_{uuid.uuid4().hex[:12]}",
                    category="governance",
                    action="MODEL_LIFECYCLE_DECISION",
                    actor=approver,
                    entity_type="governed_model",
                    entity_id=model_id,
                    details_json=json.dumps(
                        {"from_state": from_state, "to_state": to_state, "holdout_exposed": holdout_exposed}
                    ),
                    created_at=now,
                )
            )
            session.commit()
            return GovernanceDecisionView(
                decision_id=row.decision_id,
                model_id=row.model_id,
                track=row.track,
                from_state=row.from_state,
                to_state=row.to_state,
                approver=row.approver,
                rationale=row.rationale,
                holdout_exposed=row.holdout_exposed,
                created_at=row.created_at,
            )

    def list_governance_decisions(self, model_id: str | None = None) -> list[GovernanceDecisionView]:
        with self._session_factory() as session:
            stmt = select(GovernanceDecisionORM).order_by(GovernanceDecisionORM.created_at.desc())
            if model_id:
                stmt = stmt.where(GovernanceDecisionORM.model_id == model_id)
            return [
                GovernanceDecisionView(
                    decision_id=r.decision_id,
                    model_id=r.model_id,
                    track=r.track,
                    from_state=r.from_state,
                    to_state=r.to_state,
                    approver=r.approver,
                    rationale=r.rationale,
                    holdout_exposed=r.holdout_exposed,
                    created_at=r.created_at,
                )
                for r in session.scalars(stmt).all()
            ]

    def list_audit_events(self, limit: int = 100, category: str | None = None) -> list[AuditEventView]:
        with self._session_factory() as session:
            stmt = select(AuditEventORM).order_by(AuditEventORM.created_at.desc()).limit(limit)
            if category:
                stmt = stmt.where(AuditEventORM.category == category)
            return [
                AuditEventView(
                    event_id=r.event_id,
                    category=r.category,
                    action=r.action,
                    actor=r.actor,
                    entity_type=r.entity_type,
                    entity_id=r.entity_id,
                    details=json.loads(r.details_json),
                    created_at=r.created_at,
                )
                for r in session.scalars(stmt).all()
            ]

    def set_preference(self, key: str, value: str) -> dict[str, str]:
        now = _now()
        with self._session_factory() as session:
            row = session.get(UserPreferenceORM, key)
            if row is None:
                session.add(UserPreferenceORM(pref_key=key, pref_value=value, updated_at=now))
            else:
                row.pref_value = value
                row.updated_at = now
            session.commit()
        return self.get_preferences()

    def get_preferences(self) -> dict[str, str]:
        with self._session_factory() as session:
            rows = session.scalars(select(UserPreferenceORM)).all()
            return {r.pref_key: r.pref_value for r in rows}
