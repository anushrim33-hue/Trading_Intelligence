"""Append-only multiple-testing trial ledger preventing selective reporting."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from pydantic import BaseModel

from app.governance.schemas import TrackIdentity


class TrialRecord(BaseModel):
    trial_id: str
    track: TrackIdentity
    trial_kind: str  # factor, model, strategy, pattern, parameter
    entity_id: str
    succeeded: bool
    summary_metric: float | None = None
    recorded_at: datetime


class ExperimentTrialLedger:
    """Records EVERY attempted research trial (including failures) for honest DSR/PBO."""

    def __init__(self) -> None:
        self._trials: list[TrialRecord] = []

    def record_trial(
        self,
        *,
        track: TrackIdentity,
        trial_kind: str,
        entity_id: str,
        succeeded: bool,
        summary_metric: float | None = None,
    ) -> TrialRecord:
        rec = TrialRecord(
            trial_id=uuid.uuid4().hex[:12],
            track=track,
            trial_kind=trial_kind,
            entity_id=entity_id,
            succeeded=succeeded,
            summary_metric=summary_metric,
            recorded_at=datetime.now(timezone.utc),
        )
        self._trials.append(rec)
        return rec

    def total_trials(self, track: TrackIdentity | None = None) -> int:
        if track is None:
            return len(self._trials)
        return sum(1 for t in self._trials if t.track == track)

    def all_trials(self, track: TrackIdentity | None = None) -> list[TrialRecord]:
        if track is None:
            return list(self._trials)
        return [t for t in self._trials if t.track == track]
