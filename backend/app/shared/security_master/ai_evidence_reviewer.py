"""Deterministic, rule-based AI-assisted evidence reviewer for historical Nifty 500 events (Phase 11.8.12).

Strict governance:
- Clearly labeled evaluator_mode='RULE_BASED_BASELINE' — NEVER pretends an LLM ran.
- Recommendations remain strictly separate from human decisions.
- Never approves, rejects, or mutates any historical event or human-review status.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field

from app.shared.security_master.human_review_queue import ReviewQueueEvent

_ISIN_RE = re.compile(r"^IN[A-Z0-9]{10}$")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_VALID_TYPES = {"ADDITION", "REMOVAL", "REVOCATION"}


class AIRecommendationCategory(StrEnum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    POTENTIAL_CONFLICT = "POTENTIAL_CONFLICT"
    NOT_EVALUATED = "NOT_EVALUATED"


class AIEvidenceRecommendation(BaseModel):
    recommendation_id: str
    event_id: str
    evaluator_mode: str = "RULE_BASED_BASELINE"
    evaluator_version: str = "v1.0.0"
    recommendation: AIRecommendationCategory
    confidence: float = Field(ge=0.0, le=1.0)
    checks: dict[str, bool] = Field(default_factory=dict)
    explanation: str
    corporate_action_note: str | None = None
    evaluated_at_utc: datetime
    human_decision_altered: bool = False


def evaluate_event(event: ReviewQueueEvent) -> AIEvidenceRecommendation:
    """Run deterministic rule-based evidence checks on a single membership event."""
    isin = (event.isin or "").strip().upper()
    etype = (event.event_type or "").strip().upper()
    eff = (event.effective_date or "").strip()
    sha = (event.sha256 or "").strip().lower()
    src = (event.source_document or "").strip()
    conflict = (event.conflict_status or "NONE").strip()

    checks = {
        "isin_format_valid": bool(_ISIN_RE.match(isin)),
        "event_type_valid": etype in _VALID_TYPES,
        "effective_date_valid": bool(_DATE_RE.match(eff)),
        "sha256_valid": bool(_SHA256_RE.match(sha)),
        "source_doc_present": bool(src),
        "conflict_status_clear": conflict in ("NONE", "RESOLVED_FROM_SOURCE_MANIFEST"),
        "not_revocation_event": not event.is_revoked and etype != "REVOCATION",
    }

    corp_note: str | None = None
    if not checks["not_revocation_event"]:
        corp_note = "Revocation event: verify superseding official notice before any human decision."
    elif conflict == "RESOLVED_FROM_SOURCE_MANIFEST":
        corp_note = "Event type resolved from yearly official source manifest; verify against source PDF."

    reasons: list[str] = []
    if not checks["isin_format_valid"] or not checks["event_type_valid"]:
        rec = AIRecommendationCategory.CONTRADICTED
        conf = 0.2
        reasons.append("Invalid ISIN format or unrecognized event_type.")
    elif not checks["conflict_status_clear"] or not checks["not_revocation_event"]:
        rec = AIRecommendationCategory.POTENTIAL_CONFLICT
        conf = 0.55
        reasons.append("Revocation or unresolved conflict flag requires prioritized human inspection.")
    elif not checks["sha256_valid"] or not checks["source_doc_present"] or not checks["effective_date_valid"]:
        rec = AIRecommendationCategory.INSUFFICIENT_EVIDENCE
        conf = 0.35
        reasons.append("Missing valid 64-char SHA-256 hash, source document reference, or effective date.")
    else:
        rec = AIRecommendationCategory.SUPPORTED
        conf = 0.85
        reasons.append("All deterministic identity, date, source, and SHA-256 checks passed (human PDF inspection still required).")

    return AIEvidenceRecommendation(
        recommendation_id=f"AIREC_{uuid.uuid4().hex[:12].upper()}",
        event_id=event.event_id,
        evaluator_mode="RULE_BASED_BASELINE",
        evaluator_version="v1.0.0",
        recommendation=rec,
        confidence=conf,
        checks=checks,
        explanation=" ".join(reasons),
        corporate_action_note=corp_note,
        evaluated_at_utc=datetime.now(timezone.utc),
        human_decision_altered=False,
    )
