"""Phase 11.9 Remediation — Distinct Deterministic SHA-256 Fingerprint Identities.

Separates source-data identity from generated research-dataset, feature-config,
target-config, and validation-config identities. Zero volatile values (no timestamps,
UUIDs, temp paths, or PIDs) are ever hashed.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from app.shared.security_master.eligibility import compute_dataset_fingerprint

BASELINE_CA_SHA = "d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e"


def canonical_sha256(payload: dict[str, Any]) -> str:
    """Hash a canonical key-sorted JSON payload with SHA-256."""
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def compute_source_data_fingerprint() -> str:
    """Preserve the exact Phase 11.8 immutable source-data fingerprint."""
    return compute_dataset_fingerprint(
        raw_manifest_version="phase_11_7_2474_sessions",
        code_version="phase_11_8_19",
        security_master_version="phase_11_8_19",
        corporate_action_manifest_sha256=BASELINE_CA_SHA,
        bhavcopy_session_count=2474,
        config_params={"series": "EQ", "price_adjustment": "UNADJUSTED_RAW_BHAVCOPY"},
    )


def compute_feature_configuration_fingerprint(
    *,
    feature_set_version: str,
    track: str,
    feature_specs: list[dict[str, Any]],
) -> str:
    """Deterministic hash of a feature set's identity, formulas, and lookbacks."""
    ordered = sorted(
        [
            {
                "name": str(f.get("name", "")),
                "group": str(f.get("group", "")),
                "definition": str(f.get("definition", "")),
                "lookback_days": f.get("lookback_days"),
                "pit_safe": bool(f.get("pit_safe", False)),
            }
            for f in feature_specs
        ],
        key=lambda x: x["name"],
    )
    return canonical_sha256({
        "kind": "feature_configuration",
        "track": track,
        "feature_set_version": feature_set_version,
        "features": ordered,
    })


def compute_target_configuration_fingerprint(
    *,
    target_version: str,
    track: str,
    target_specs: list[dict[str, Any]],
    horizon_days: int | None = None,
    outperf_threshold: float | None = None,
) -> str:
    """Deterministic hash of a target definition set and horizon parameters."""
    ordered = sorted(
        [
            {
                "name": str(t.get("name", "")),
                "track": str(t.get("track", "")),
                "horizon": str(t.get("horizon", "")),
                "definition": str(t.get("definition", "")),
            }
            for t in target_specs
        ],
        key=lambda x: x["name"],
    )
    return canonical_sha256({
        "kind": "target_configuration",
        "track": track,
        "target_version": target_version,
        "horizon_days": horizon_days,
        "outperf_threshold": outperf_threshold,
        "targets": ordered,
    })


def compute_research_dataset_fingerprint(
    *,
    source_data_fingerprint: str,
    track: str,
    dataset_id: str,
    dataset_schema_version: str,
    date_coverage: str,
    universe_definition: str,
    eligibility_policy: str,
    feature_configuration_fingerprint: str,
    target_configuration_fingerprint: str,
    generation_config: dict[str, Any],
    content_digest: str | None = None,
) -> str:
    """Deterministic hash uniquely identifying a generated research dataset."""
    return canonical_sha256({
        "kind": "research_dataset",
        "source_data_fingerprint": source_data_fingerprint.lower(),
        "track": track,
        "dataset_id": dataset_id,
        "dataset_schema_version": dataset_schema_version,
        "date_coverage": date_coverage,
        "universe_definition": universe_definition,
        "eligibility_policy": eligibility_policy,
        "feature_configuration_fingerprint": feature_configuration_fingerprint.lower(),
        "target_configuration_fingerprint": target_configuration_fingerprint.lower(),
        "generation_config": generation_config,
        "content_digest": content_digest.lower() if content_digest else None,
    })


def compute_validation_configuration_fingerprint(
    *,
    source_data_fingerprint: str,
    mode: str,
    horizon_days: int,
    train_days: int,
    val_days: int,
    test_days: int,
    purge_days: int,
    step_days: int,
    calendar_id: str = "NSE_TRADING_CALENDAR_TRI_2017_2026",
) -> str:
    """Deterministic hash of a walk-forward validation configuration."""
    return canonical_sha256({
        "kind": "validation_configuration",
        "source_data_fingerprint": source_data_fingerprint.lower(),
        "split_policy": "CHRONOLOGICAL_ONLY_NO_RANDOM_SPLIT",
        "mode": mode,
        "horizon_days": int(horizon_days),
        "train_days": int(train_days),
        "val_days": int(val_days),
        "test_days": int(test_days),
        "purge_days": int(purge_days),
        "step_days": int(step_days),
        "calendar_id": calendar_id,
    })
