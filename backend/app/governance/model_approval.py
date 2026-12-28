"""Formal model governance lifecycle registry — explicit human authorization required."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.governance.schemas import (
    ALLOWED_TRANSITIONS,
    GovernanceAuditEvent,
    GovernedModelManifest,
    ModelLifecycleState,
    TrackIdentity,
)


class ModelGovernanceRegistry:
    """Tracks model manifests, sequential lifecycle transitions, and immutable audit logs."""

    def __init__(self) -> None:
        self._models: dict[str, GovernedModelManifest] = {}

    def register(
        self,
        *,
        model_id: str,
        track: TrackIdentity,
        model_name: str,
        dataset_version: str,
        feature_version: str,
        target_definition: str,
        training_period: str,
        validation_period: str,
        hyperparameters: dict | None = None,
        cost_assumptions: dict | None = None,
        metrics: dict | None = None,
        limitations: list[str] | None = None,
        actor: str = "researcher",
    ) -> GovernedModelManifest:
        if model_id in self._models:
            raise ValueError(f"Model ID '{model_id}' already registered.")
        manifest = GovernedModelManifest(
            model_id=model_id,
            track=track,
            model_name=model_name,
            dataset_version=dataset_version,
            feature_version=feature_version,
            target_definition=target_definition,
            training_period=training_period,
            validation_period=validation_period,
            hyperparameters=hyperparameters or {},
            cost_assumptions=cost_assumptions or {},
            metrics=metrics or {},
            limitations=limitations or [],
            state=ModelLifecycleState.RESEARCH,
            audit_history=[
                GovernanceAuditEvent(
                    event_id=uuid.uuid4().hex[:12],
                    model_id=model_id,
                    timestamp=datetime.now(timezone.utc),
                    from_state=None,
                    to_state=ModelLifecycleState.RESEARCH.value,
                    approver=actor,
                    rationale="Initial registration in RESEARCH state.",
                )
            ],
        )
        self._models[model_id] = manifest
        return manifest

    def transition(
        self,
        model_id: str,
        target_state: ModelLifecycleState,
        *,
        approver: str,
        rationale: str,
        holdout_exposed: bool = False,
    ) -> GovernedModelManifest:
        if model_id not in self._models:
            raise KeyError(f"Unknown model_id '{model_id}'.")
        if not approver.strip() or approver.strip().lower() in {"auto", "system", "model", "self"}:
            raise PermissionError("Model lifecycle transitions require explicit human approver identity.")
        if not rationale.strip():
            raise ValueError("Transition requires a non-empty rationale.")

        manifest = self._models[model_id]
        if target_state not in ALLOWED_TRANSITIONS[manifest.state]:
            raise ValueError(
                f"Invalid transition for '{model_id}': {manifest.state.value} -> {target_state.value}."
            )
        if target_state == ModelLifecycleState.APPROVED_FOR_PAPER_TRADING:
            if holdout_exposed:
                raise PermissionError(
                    f"Cannot approve '{model_id}' for paper trading: final holdout was exposed."
                )
            if not manifest.metrics:
                raise PermissionError(
                    f"Cannot approve '{model_id}' for paper trading: missing empirical validation metrics."
                )

        event = GovernanceAuditEvent(
            event_id=uuid.uuid4().hex[:12],
            model_id=model_id,
            timestamp=datetime.now(timezone.utc),
            from_state=manifest.state.value,
            to_state=target_state.value,
            approver=approver.strip(),
            rationale=rationale.strip(),
        )
        updated = manifest.model_copy(
            update={
                "state": target_state,
                "audit_history": [*manifest.audit_history, event],
            }
        )
        self._models[model_id] = updated
        return updated

    def require_track(self, model_id: str, expected_track: TrackIdentity) -> GovernedModelManifest:
        """Fail closed if a Track A model is requested for Track B or vice versa."""
        manifest = self._models[model_id]
        if manifest.track != expected_track:
            raise ValueError(
                f"Track mismatch for model '{model_id}': expected {expected_track.value}, got {manifest.track.value}."
            )
        return manifest

    def get(self, model_id: str) -> GovernedModelManifest:
        return self._models[model_id]
