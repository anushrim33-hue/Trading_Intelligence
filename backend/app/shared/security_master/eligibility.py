"""Phase 11.8.17 & 11.8.18 — Corporate-Action Coverage, Dataset Eligibility & Reproducibility.

Ensures unverified corporate-action histories and pending human-review records
cannot silently enter research datasets where they could distort returns or labels.
"""

from __future__ import annotations

import hashlib
import json
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class CoverageClassification(StrEnum):
    NO_ACTION_IDENTIFIED_AFTER_REVIEW = "NO_ACTION_IDENTIFIED_AFTER_REVIEW"
    NOT_YET_INVESTIGATED = "NOT_YET_INVESTIGATED"
    ACTION_FOUND_PENDING_VERIFICATION = "ACTION_FOUND_PENDING_VERIFICATION"
    VERIFIED_ACTION = "VERIFIED_ACTION"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class DatasetEligibilityStatus(StrEnum):
    RESEARCH_READY = "RESEARCH_READY"
    RESEARCH_READY_WITH_LIMITATIONS = "RESEARCH_READY_WITH_LIMITATIONS"
    QUARANTINED = "QUARANTINED"
    BLOCKED = "BLOCKED"


class SecurityEligibilityDecision(BaseModel):
    isin: str
    coverage_classification: CoverageClassification
    eligibility: DatasetEligibilityStatus
    allowed_for_unadjusted_exploration: bool
    allowed_for_adjusted_return_modeling: bool
    quarantine_reason: str | None = None


class DatasetEligibilityReport(BaseModel):
    dataset_name: str
    status: DatasetEligibilityStatus
    reasons: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    allowed_uses: list[str] = Field(default_factory=list)
    prohibited_uses: list[str] = Field(default_factory=list)


def classify_security_eligibility(
    *,
    isin: str,
    coverage: CoverageClassification,
    has_unresolved_isin_transition: bool = False,
) -> SecurityEligibilityDecision:
    """Explicit security-level eligibility gate preventing silent contamination."""
    norm_isin = isin.strip().upper()
    if has_unresolved_isin_transition:
        return SecurityEligibilityDecision(
            isin=norm_isin,
            coverage_classification=CoverageClassification.INSUFFICIENT_EVIDENCE,
            eligibility=DatasetEligibilityStatus.QUARANTINED,
            allowed_for_unadjusted_exploration=True,
            allowed_for_adjusted_return_modeling=False,
            quarantine_reason=(
                "Unresolved same-issuer ISIN transition lacks verified primary corporate-action circular."
            ),
        )
    if coverage in (
        CoverageClassification.CONFLICTING_EVIDENCE,
        CoverageClassification.INSUFFICIENT_EVIDENCE,
    ):
        return SecurityEligibilityDecision(
            isin=norm_isin,
            coverage_classification=coverage,
            eligibility=DatasetEligibilityStatus.QUARANTINED,
            allowed_for_unadjusted_exploration=True,
            allowed_for_adjusted_return_modeling=False,
            quarantine_reason=f"Corporate-action status is {coverage.value}.",
        )
    if coverage in (
        CoverageClassification.NOT_YET_INVESTIGATED,
        CoverageClassification.ACTION_FOUND_PENDING_VERIFICATION,
    ):
        return SecurityEligibilityDecision(
            isin=norm_isin,
            coverage_classification=coverage,
            eligibility=DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS,
            allowed_for_unadjusted_exploration=True,
            allowed_for_adjusted_return_modeling=False,
            quarantine_reason=(
                f"Corporate-action status is {coverage.value}; excluded from adjusted-return training."
            ),
        )
    return SecurityEligibilityDecision(
        isin=norm_isin,
        coverage_classification=coverage,
        eligibility=DatasetEligibilityStatus.RESEARCH_READY,
        allowed_for_unadjusted_exploration=True,
        allowed_for_adjusted_return_modeling=True,
        quarantine_reason=None,
    )


def evaluate_dataset_eligibility(
    *,
    dataset_name: str,
    total_membership_events: int,
    pending_human_review: int,
    unresolved_isin_transitions: int,
    uninvestigated_isins: int,
    bhavcopy_sessions: int,
    require_human_approved_universe: bool = False,
    require_verified_corporate_actions: bool = False,
) -> DatasetEligibilityReport:
    """Classify overall dataset eligibility with explicit rationale and guardrails."""
    blockers: list[str] = []
    reasons: list[str] = [
        f"Archived NSE daily EQ bhavcopy sessions: {bhavcopy_sessions}.",
        f"Pending human review events: {pending_human_review}/{total_membership_events}.",
        f"Unresolved ISIN transition pairs: {unresolved_isin_transitions}.",
        f"ISINs not yet investigated for corporate actions: {uninvestigated_isins}.",
    ]
    if require_human_approved_universe and pending_human_review > 0:
        blockers.append(
            f"{pending_human_review} membership events remain PENDING_HUMAN_REVIEW."
        )
    if require_verified_corporate_actions and (unresolved_isin_transitions > 0 or uninvestigated_isins > 0):
        blockers.append(
            f"{unresolved_isin_transitions} ISIN transitions and {uninvestigated_isins} ISINs lack verified CA circulars."
        )

    if blockers:
        return DatasetEligibilityReport(
            dataset_name=dataset_name,
            status=DatasetEligibilityStatus.BLOCKED,
            reasons=reasons,
            blockers=blockers,
            allowed_uses=[
                "Exploratory unadjusted charting",
                "Human evidence review and QA",
                "Synthetic/infrastructure regression tests",
            ],
            prohibited_uses=[
                "Production predictive model training",
                "Survivorship-safe backtest claims",
                "Live trading or order execution",
            ],
        )

    if pending_human_review > 0 or unresolved_isin_transitions > 0 or uninvestigated_isins > 0:
        return DatasetEligibilityReport(
            dataset_name=dataset_name,
            status=DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS,
            reasons=reasons,
            blockers=[],
            allowed_uses=[
                "Unadjusted historical EOD charting & screening",
                "Point-in-time infrastructure & pipeline validation",
                "Controlled human review workflow",
            ],
            prohibited_uses=[
                "Claims of survivorship-bias-free profitability",
                "Adjusted-return factor training on quarantined ISINs",
                "Live trading or broker execution",
            ],
        )

    return DatasetEligibilityReport(
        dataset_name=dataset_name,
        status=DatasetEligibilityStatus.RESEARCH_READY,
        reasons=reasons,
        blockers=[],
        allowed_uses=[
            "Controlled empirical model research",
            "Point-in-time backtesting with governance approval",
        ],
        prohibited_uses=["Live broker execution without separate authorization"],
    )


def compute_dataset_fingerprint(
    *,
    raw_manifest_version: str,
    code_version: str,
    security_master_version: str,
    corporate_action_manifest_sha256: str,
    bhavcopy_session_count: int,
    config_params: dict[str, Any],
) -> str:
    """Deterministic SHA-256 fingerprint for exact dataset reproducibility."""
    payload = {
        "raw_manifest_version": raw_manifest_version,
        "code_version": code_version,
        "security_master_version": security_master_version,
        "corporate_action_manifest_sha256": corporate_action_manifest_sha256.lower(),
        "bhavcopy_session_count": int(bhavcopy_session_count),
        "config_params": config_params,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
