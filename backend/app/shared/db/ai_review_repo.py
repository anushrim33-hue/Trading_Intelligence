"""Separate append-only SQLAlchemy repository for AI evidence recommendations (Phase 11.8.12).

Strictly isolated from human membership-review decision & audit tables.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from app.shared.security_master.ai_evidence_reviewer import AIEvidenceRecommendation


class _AIReviewBase(DeclarativeBase):
    pass


class AIEvidenceRecommendationRow(_AIReviewBase):
    __tablename__ = "ai_evidence_recommendation"

    recommendation_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    event_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    evaluator_mode: Mapped[str] = mapped_column(String(48), nullable=False)
    evaluator_version: Mapped[str] = mapped_column(String(32), nullable=False)
    recommendation: Mapped[str] = mapped_column(String(48), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    checks_json: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    corporate_action_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    evaluated_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AIReviewRepository:
    """Append-only storage for AI/rule-based evidence recommendations."""

    def __init__(self, database_url: str) -> None:
        connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
        self.engine = create_engine(database_url, connect_args=connect_args, future=True)
        self._session_factory = sessionmaker(bind=self.engine, class_=Session, expire_on_commit=False)

    def create_schema(self) -> None:
        _AIReviewBase.metadata.create_all(self.engine)

    def append(self, rec: AIEvidenceRecommendation) -> dict[str, Any]:
        with self._session_factory.begin() as session:
            row = AIEvidenceRecommendationRow(
                recommendation_id=rec.recommendation_id,
                event_id=rec.event_id,
                evaluator_mode=rec.evaluator_mode,
                evaluator_version=rec.evaluator_version,
                recommendation=rec.recommendation.value,
                confidence=rec.confidence,
                checks_json=json.dumps(rec.checks),
                explanation=rec.explanation,
                corporate_action_note=rec.corporate_action_note,
                evaluated_at_utc=rec.evaluated_at_utc,
            )
            session.add(row)
        return rec.model_dump(mode="json")

    def list_for_event(self, event_id: str) -> list[dict[str, Any]]:
        with self._session_factory() as session:
            rows = session.scalars(
                select(AIEvidenceRecommendationRow)
                .where(AIEvidenceRecommendationRow.event_id == event_id)
                .order_by(AIEvidenceRecommendationRow.evaluated_at_utc.asc())
            ).all()
            return [
                {
                    "recommendation_id": r.recommendation_id,
                    "event_id": r.event_id,
                    "evaluator_mode": r.evaluator_mode,
                    "evaluator_version": r.evaluator_version,
                    "recommendation": r.recommendation,
                    "confidence": r.confidence,
                    "checks": json.loads(r.checks_json),
                    "explanation": r.explanation,
                    "corporate_action_note": r.corporate_action_note,
                    "evaluated_at_utc": r.evaluated_at_utc.isoformat() if r.evaluated_at_utc else None,
                    "human_decision_altered": False,
                }
                for r in rows
            ]
