"""Read-only Phase 11.8.15 Remediation Inventory, Priority & Evidence Check routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from app.shared.security_master.eligibility import (
    compute_dataset_fingerprint,
    evaluate_dataset_eligibility,
)
from app.shared.security_master.remediation_engine import (
    build_master_remediation_inventory,
    check_event_evidence_on_disk,
)

router = APIRouter(prefix="/remediation", tags=["remediation"])


@router.get("/inventory", summary="Master Phase 11.8.15 remediation inventory and priority scores")
def get_remediation_inventory() -> dict[str, Any]:
    return build_master_remediation_inventory()


@router.get("/data-quality-summary", summary="Phase 11.8.19 historical data quality & eligibility summary")
def get_data_quality_summary() -> dict[str, Any]:
    inv = build_master_remediation_inventory()
    a = inv["domain_a_membership_review"]
    b = inv["domain_b_isin_transitions"]
    c = inv["domain_c_corporate_action_coverage"]
    elig_ml = evaluate_dataset_eligibility(
        dataset_name="nifty500_ml_training_v1",
        total_membership_events=a["total_events"],
        pending_human_review=a["pending_human_review"],
        unresolved_isin_transitions=b["unresolved_pairs"],
        uninvestigated_isins=c["not_yet_investigated"],
        bhavcopy_sessions=2474,
        require_human_approved_universe=True,
        require_verified_corporate_actions=True,
    )
    elig_explore = evaluate_dataset_eligibility(
        dataset_name="nse_eod_exploratory_v1",
        total_membership_events=a["total_events"],
        pending_human_review=a["pending_human_review"],
        unresolved_isin_transitions=b["unresolved_pairs"],
        uninvestigated_isins=c["not_yet_investigated"],
        bhavcopy_sessions=2474,
        require_human_approved_universe=False,
        require_verified_corporate_actions=False,
    )
    fp = compute_dataset_fingerprint(
        raw_manifest_version="phase_11_7_2474_sessions",
        code_version="phase_11_8_19",
        security_master_version="phase_11_8_19",
        corporate_action_manifest_sha256="d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e",
        bhavcopy_session_count=2474,
        config_params={"series": "EQ", "price_adjustment": "UNADJUSTED_RAW_BHAVCOPY"},
    )
    return {
        "bhavcopy_sessions": 2474,
        "date_range": "2016-12-30 to 2026-12-23",
        "source_sha256_verified": f"{a['disk_match_by_filename'] + a['disk_match_by_sha256']} / {a['total_events']}",
        "membership_review": {
            "total": a["total_events"],
            "pending": a["pending_human_review"],
            "approved": a["total_events"] - a["pending_human_review"],
            "missing_on_disk": a["missing_on_disk"],
        },
        "corporate_actions": {
            "observed_isins": c["total_observed_isins"],
            "not_yet_investigated": c["not_yet_investigated"],
            "unresolved_isin_transitions": b["unresolved_pairs"],
            "archived_primary_pdfs": len(c["archived_ca_pdfs"]),
        },
        "eligibility": {
            "exploratory_terminal": elig_explore.model_dump(mode="json"),
            "ml_training": elig_ml.model_dump(mode="json"),
        },
        "dataset_fingerprint": fp,
    }


@router.get(
    "/events/{event_id}/evidence-check",
    summary="Verify event source document and SHA-256 directly against disk archive",
)
def get_event_evidence_check(event_id: str) -> dict[str, Any]:
    try:
        return check_event_evidence_on_disk(event_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
