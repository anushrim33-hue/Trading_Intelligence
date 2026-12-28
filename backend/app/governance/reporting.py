"""Unified governance reporting separating software correctness from real-market evidence."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from app.governance.schemas import TrackIdentity, ValidationReport


def build_validation_report(
    *,
    track: TrackIdentity,
    entity_id: str,
    software_correctness: str,
    statistical_validity: str,
    oos_predictive_evidence: str,
    net_trading_performance: str,
    paper_trading_readiness: str,
    details: dict[str, Any] | None = None,
) -> ValidationReport:
    return ValidationReport(
        report_id=uuid.uuid4().hex[:12],
        track=track,
        entity_id=entity_id,
        generated_at=datetime.now(timezone.utc),
        software_correctness=software_correctness,
        statistical_validity=statistical_validity,
        oos_predictive_evidence=oos_predictive_evidence,
        net_trading_performance=net_trading_performance,
        paper_trading_readiness=paper_trading_readiness,
        details=details or {},
    )
