"""Shared experiment tracking and model registry (reusable by Track A and Track B).

Governance rule: models NEVER become `approved` automatically after training.
All newly registered models default to `pending_review`.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
from pydantic import BaseModel, Field


class ModelRegistryEntry(BaseModel):
    """Persistent governance metadata record for a trained model artifact."""

    model_id: str
    model_name: str
    model_version: str
    track: str
    task_type: str
    hyperparameters: dict[str, Any] = Field(default_factory=dict)
    train_date_start: str
    train_date_end: str
    feature_registry_version: str
    feature_ids: list[str] = Field(default_factory=list)
    validation_results: dict[str, Any] = Field(default_factory=dict)
    random_seed: int
    artifact_path: str | None = None
    approval_status: str = "pending_review"
    registered_at: datetime
    notes: str | None = None


class ModelRegistry:
    """File-backed JSON model & experiment registry under `artifacts/models/`."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._index_file = self.base_dir / "registry.json"

    def _load_all(self) -> list[dict[str, Any]]:
        if not self._index_file.exists():
            return []
        return json.loads(self._index_file.read_text(encoding="utf-8"))

    def _save_all(self, rows: list[dict[str, Any]]) -> None:
        self._index_file.write_text(
            json.dumps(rows, indent=2, default=str),
            encoding="utf-8",
        )

    def register(
        self,
        *,
        model_name: str,
        model_version: str,
        track: str,
        task_type: str,
        train_date_start: str,
        train_date_end: str,
        feature_registry_version: str,
        feature_ids: list[str],
        validation_results: dict[str, Any],
        random_seed: int,
        hyperparameters: dict[str, Any] | None = None,
        artifact_path: str | None = None,
        notes: str | None = None,
    ) -> ModelRegistryEntry:
        """Register a trained model strictly as `pending_review` (never auto-approved)."""
        entry = ModelRegistryEntry(
            model_id=uuid.uuid4().hex[:12],
            model_name=model_name,
            model_version=model_version,
            track=track,
            task_type=task_type,
            hyperparameters=hyperparameters or {},
            train_date_start=train_date_start,
            train_date_end=train_date_end,
            feature_registry_version=feature_registry_version,
            feature_ids=feature_ids,
            validation_results=validation_results,
            random_seed=random_seed,
            artifact_path=artifact_path,
            approval_status="pending_review",  # strict governance: never auto-approve
            registered_at=datetime.now(timezone.utc),
            notes=notes,
        )
        rows = self._load_all()
        rows.append(entry.model_dump(mode="json"))
        self._save_all(rows)
        return entry

    def list_entries(self, track: str | None = None) -> list[ModelRegistryEntry]:
        entries = [ModelRegistryEntry.model_validate(r) for r in self._load_all()]
        if track is not None:
            entries = [e for e in entries if e.track == track]
        return entries

    def get(self, model_id: str) -> ModelRegistryEntry | None:
        for entry in self.list_entries():
            if entry.model_id == model_id:
                return entry
        return None

    def save_artifact(self, model_id: str, model_obj: Any) -> Path:
        """Persist a trained model object as a joblib artifact under the registry directory."""
        artifact_path = self.base_dir / f"{model_id}.joblib"
        joblib.dump(model_obj, artifact_path)
        return artifact_path

    def load_artifact(self, model_id: str) -> Any:
        """Reload a persisted model artifact for a registered model."""
        entry = self.get(model_id)
        if entry is None:
            raise KeyError(f"Unknown model_id '{model_id}'.")
        path = Path(entry.artifact_path) if entry.artifact_path else (self.base_dir / f"{model_id}.joblib")
        if not path.exists():
            raise FileNotFoundError(f"Artifact file not found for model_id '{model_id}': {path}")
        return joblib.load(path)

    def require_approved(self, model_id: str) -> ModelRegistryEntry:
        """Fail closed if an unapproved model is requested for production use."""
        entry = self.get(model_id)
        if entry is None:
            raise KeyError(f"Unknown model_id '{model_id}'.")
        if entry.approval_status != "approved":
            raise PermissionError(
                f"Model '{model_id}' ({entry.model_name}) has approval_status="
                f"'{entry.approval_status}' and cannot be used as production-approved."
            )
        return entry
