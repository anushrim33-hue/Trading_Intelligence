"""Phase 11.8.15 — Historical Data Gap Remediation Inventory, Priority Engine & Acquisition Workflow.

Strictly read-only over existing raw datasets and manifests.
- Never modifies original NSE/Nifty raw files or manifests.
- Never auto-approves or auto-rejects membership events.
- Never marks a downloaded document VERIFIED merely because it was downloaded.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

REPO_ROOT = Path(__file__).resolve().parents[4]
DOCS_DIR = REPO_ROOT / "docs"
RAW_NIFTY_DIR = REPO_ROOT / "data" / "raw" / "nifty_indices"
RAW_CA_DIR = REPO_ROOT / "data" / "raw" / "nse" / "corporate_actions"
MANIFESTS_DIR = REPO_ROOT / "data" / "manifests"

EVENTS_CSV = DOCS_DIR / "PHASE_11_8_10_EVENT_REVIEW_STATUS_WITH_SHA256.csv"
PILOT_CSV = DOCS_DIR / "PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv"
TRANSITIONS_INV_CSV = DOCS_DIR / "PHASE_11_8_4_ISIN_TRANSITION_INVENTORY.csv"
TRANSITIONS_UNRES_CSV = DOCS_DIR / "PHASE_11_8_4B_UNRESOLVED_TRANSITIONS.csv"
CA_COVERAGE_CSV = DOCS_DIR / "PHASE_11_8_4_CORPORATE_ACTION_COVERAGE_MATRIX.csv"
ACQUISITION_LEDGER = MANIFESTS_DIR / "phase_11_8_15_evidence_acquisition_ledger.json"


class SourceAuthorityTier(StrEnum):
    NSE_CIRCULAR = "NSE_CIRCULAR"
    NIFTY_INDICES_NOTICE = "NIFTY_INDICES_NOTICE"
    COMPANY_ANNOUNCEMENT = "COMPANY_ANNOUNCEMENT"
    OTHER_AUTHORITATIVE = "OTHER_AUTHORITATIVE"


class EvidenceVerificationStatus(StrEnum):
    DOWNLOADED_PENDING_REVIEW = "DOWNLOADED_PENDING_REVIEW"
    HUMAN_VERIFIED = "HUMAN_VERIFIED"
    REJECTED = "REJECTED"
    UNRESOLVED = "UNRESOLVED"


class PriorityTier(StrEnum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class PriorityBreakdown(BaseModel):
    research_impact: int = Field(ge=0, le=30)
    affected_events: int = Field(ge=0, le=20)
    evidence_availability: int = Field(ge=0, le=20)
    corporate_action_relevance: int = Field(ge=0, le=15)
    data_integrity_risk: int = Field(ge=0, le=15)
    total_score: int = Field(ge=0, le=100)
    tier: PriorityTier
    explanation: str


class EvidenceAcquisitionRecord(BaseModel):
    record_id: str
    authority_tier: SourceAuthorityTier
    source_url: str = Field(min_length=8)
    retrieval_date: str
    publication_date: str | None = None
    effective_date: str | None = None
    file_name: str
    relative_path: str
    file_size_bytes: int = Field(gt=0)
    sha256: str = Field(min_length=64, max_length=64)
    linked_security: str | None = None
    linked_event_id: str | None = None
    notes: str = ""
    # Strictly enforced: downloaded != verified
    verification_status: EvidenceVerificationStatus = EvidenceVerificationStatus.DOWNLOADED_PENDING_REVIEW


def _tier_for_score(score: int) -> PriorityTier:
    if score >= 75:
        return PriorityTier.CRITICAL
    if score >= 55:
        return PriorityTier.HIGH
    if score >= 35:
        return PriorityTier.MEDIUM
    return PriorityTier.LOW


def compute_priority_score(
    *,
    research_impact: int,
    affected_events: int,
    evidence_availability: int,
    corporate_action_relevance: int,
    data_integrity_risk: int,
    reasons: list[str],
) -> PriorityBreakdown:
    """Transparent deterministic 0–100 priority score with explicit explanation."""
    ri = max(0, min(30, int(research_impact)))
    ae = max(0, min(20, int(affected_events)))
    ea = max(0, min(20, int(evidence_availability)))
    ca = max(0, min(15, int(corporate_action_relevance)))
    dr = max(0, min(15, int(data_integrity_risk)))
    total = ri + ae + ea + ca + dr
    return PriorityBreakdown(
        research_impact=ri,
        affected_events=ae,
        evidence_availability=ea,
        corporate_action_relevance=ca,
        data_integrity_risk=dr,
        total_score=total,
        tier=_tier_for_score(total),
        explanation="; ".join(reasons) if reasons else "Baseline remediation priority.",
    )


def _compute_file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _index_nifty_pdfs_by_name() -> dict[str, Path]:
    out: dict[str, Path] = {}
    if not RAW_NIFTY_DIR.exists():
        return out
    for p in RAW_NIFTY_DIR.rglob("*.pdf"):
        out[p.name] = p
    return out


def _index_nifty_pdfs_by_sha256() -> dict[str, Path]:
    out: dict[str, Path] = {}
    if not RAW_NIFTY_DIR.exists():
        return out
    for p in RAW_NIFTY_DIR.rglob("*.pdf"):
        out[_compute_file_sha256(p).lower()] = p
    return out


def check_event_evidence_on_disk(event_id: str) -> dict[str, Any]:
    """Verify an event's source document and SHA-256 directly against disk archives."""
    if not EVENTS_CSV.exists():
        raise FileNotFoundError(f"Missing events CSV: {EVENTS_CSV}")
    with EVENTS_CSV.open("r", encoding="utf-8-sig") as f:
        row = next((r for r in csv.DictReader(f) if r["event_id"] == event_id), None)
    if row is None:
        raise KeyError(f"Event '{event_id}' not found.")

    doc_label = (row.get("source_document") or "").strip()
    expected_sha = (row.get("sha256") or "").strip().lower()
    pdf_by_name = _index_nifty_pdfs_by_name()

    matched_path: Path | None = pdf_by_name.get(doc_label)
    match_method = "EXACT_FILENAME" if matched_path else None

    if matched_path is None and len(expected_sha) == 64:
        sha_map = _index_nifty_pdfs_by_sha256()
        if expected_sha in sha_map:
            matched_path = sha_map[expected_sha]
            match_method = "EXACT_SHA256_CONTENT_MATCH"

    if matched_path is not None:
        disk_sha = _compute_file_sha256(matched_path).lower()
        sha_verified = bool(expected_sha and disk_sha == expected_sha)
        return {
            "event_id": event_id,
            "source_document": doc_label,
            "resolved_file_name": matched_path.name,
            "relative_path": str(matched_path.relative_to(REPO_ROOT)).replace("\\", "/"),
            "file_size_bytes": matched_path.stat().st_size,
            "expected_sha256": expected_sha,
            "disk_sha256": disk_sha,
            "sha256_verified": sha_verified,
            "match_method": match_method,
            "evidence_on_disk": True,
            "status": "DISK_VERIFIED_EXACT" if sha_verified else "SHA256_MISMATCH",
        }

    return {
        "event_id": event_id,
        "source_document": doc_label,
        "resolved_file_name": None,
        "relative_path": None,
        "file_size_bytes": None,
        "expected_sha256": expected_sha,
        "disk_sha256": None,
        "sha256_verified": False,
        "match_method": None,
        "evidence_on_disk": False,
        "status": "MANIFEST_HASH_ONLY_FILENAME_UNRESOLVED",
    }


def build_master_remediation_inventory() -> dict[str, Any]:
    """Audit and prioritize all three remediation domains without modifying raw data."""
    pdf_by_name = _index_nifty_pdfs_by_name()
    pdf_by_sha = _index_nifty_pdfs_by_sha256()

    # Domain A: Membership Review Events (1,125)
    ev_rows = (
        list(csv.DictReader(EVENTS_CSV.open("r", encoding="utf-8-sig")))
        if EVENTS_CSV.exists()
        else []
    )
    pilot_ids = (
        {r["event_id"] for r in csv.DictReader(PILOT_CSV.open("r", encoding="utf-8-sig"))}
        if PILOT_CSV.exists()
        else set()
    )

    by_filename_match = 0
    by_sha_fallback_match = 0
    missing_from_disk = 0
    prioritized_events: list[dict[str, Any]] = []

    for r in ev_rows:
        doc = (r.get("source_document") or "").strip()
        sha = (r.get("sha256") or "").strip().lower()
        ev_type = (r.get("event_type") or "").strip().upper()
        conflict = (r.get("conflict_status") or "").strip().upper()
        in_pilot = r["event_id"] in pilot_ids

        if doc in pdf_by_name:
            disk_status = "DISK_MATCH_BY_NAME"
            by_filename_match += 1
        elif sha in pdf_by_sha:
            disk_status = "DISK_MATCH_BY_SHA256"
            by_sha_fallback_match += 1
        else:
            disk_status = "MISSING_ON_DISK"
            missing_from_disk += 1

        reasons: list[str] = []
        ri = 18
        if ev_type == "REVOCATION":
            ri = 30
            reasons.append("Revocation event directly alters index reconstitution outcome")
        elif in_pilot:
            ri = 24
            reasons.append("Selected in 25-event Phase 11.8.11 controlled pilot")
        else:
            reasons.append("Standard historical Nifty 500 membership event")

        ae = 12 if in_pilot else 8
        ea = 4 if disk_status == "DISK_MATCH_BY_NAME" else (10 if disk_status == "DISK_MATCH_BY_SHA256" else 20)
        if disk_status == "DISK_MATCH_BY_SHA256":
            reasons.append("Manifest source ID resolves to archived PDF via exact SHA-256")
        elif disk_status == "MISSING_ON_DISK":
            reasons.append("PDF file not located in local archive")

        ca = 10 if r.get("symbol") == "TATACOFFEE" or "DEMERGER" in (r.get("event_id") or "") else 4
        if ca >= 10:
            reasons.append("Linked to corporate-action / demerger investigation")

        dr = 15 if ev_type == "REVOCATION" else (10 if conflict not in ("NONE", "") else 5)
        if ev_type == "REVOCATION":
            reasons.append("High integrity risk: revocation supersedes prior notice")
        elif conflict not in ("NONE", ""):
            reasons.append(f"Conflict flag: {conflict}")

        p = compute_priority_score(
            research_impact=ri,
            affected_events=ae,
            evidence_availability=ea,
            corporate_action_relevance=ca,
            data_integrity_risk=dr,
            reasons=reasons,
        )
        prioritized_events.append({
            "event_id": r["event_id"],
            "year": r["year"],
            "symbol": r["symbol"],
            "isin": r["isin"],
            "event_type": ev_type,
            "effective_date": r["effective_date"],
            "source_document": doc,
            "sha256": sha,
            "in_pilot": in_pilot,
            "disk_status": disk_status,
            "review_status": r["reviewer_decision"],
            "priority": p.model_dump(mode="json"),
        })

    prioritized_events.sort(key=lambda x: (-x["priority"]["total_score"], x["event_id"]))
    tier_counts_events = Counter(e["priority"]["tier"] for e in prioritized_events)

    # Domain B: 41 Unresolved ISIN Transition Pairs
    tr_inv = (
        list(csv.DictReader(TRANSITIONS_INV_CSV.open("r", encoding="utf-8-sig")))
        if TRANSITIONS_INV_CSV.exists()
        else []
    )
    tr_unres = (
        list(csv.DictReader(TRANSITIONS_UNRES_CSV.open("r", encoding="utf-8-sig")))
        if TRANSITIONS_UNRES_CSV.exists()
        else []
    )
    inv_by_id = {r["transition_id"]: r for r in tr_inv}
    member_symbols = {r["symbol"] for r in ev_rows}

    prioritized_transitions: list[dict[str, Any]] = []
    for r in tr_unres:
        tid = r["transition_id"]
        inv = inv_by_id.get(tid, {})
        sym = r["symbol"]
        in_members = sym in member_symbols
        reasons = [
            "Observed same-issuer ISIN transition lacking primary corporate-action circular",
            "Impacts price continuity and survivorship-safe identity linkage",
        ]
        if in_members:
            reasons.append(f"Symbol {sym} appears in Nifty 500 membership event ledger")
        p = compute_priority_score(
            research_impact=26 if in_members else 20,
            affected_events=16 if in_members else 10,
            evidence_availability=18,
            corporate_action_relevance=15,
            data_integrity_risk=12,
            reasons=reasons,
        )
        prioritized_transitions.append({
            "transition_id": tid,
            "symbol": sym,
            "old_isin": r["old_isin"],
            "new_isin": r["new_isin"],
            "last_obs_old_isin": r["last_obs_old_isin"],
            "first_obs_new_isin": r["first_obs_new_isin"],
            "anchor_window": inv.get("anchor_window", ""),
            "in_membership_events": in_members,
            "evidence_status": r["evidence_status"],
            "priority": p.model_dump(mode="json"),
        })
    prioritized_transitions.sort(key=lambda x: (-x["priority"]["total_score"], x["transition_id"]))
    tier_counts_transitions = Counter(t["priority"]["tier"] for t in prioritized_transitions)

    # Domain C: 8,087 Observed ISINs Corporate-Action Coverage
    ca_rows = (
        list(csv.DictReader(CA_COVERAGE_CSV.open("r", encoding="utf-8-sig")))
        if CA_COVERAGE_CSV.exists()
        else []
    )
    ca_status_counts = Counter(r["coverage_status"] for r in ca_rows)
    ca_acquired_files = (
        [
            {
                "file_name": p.name,
                "size_bytes": p.stat().st_size,
                "sha256": _compute_file_sha256(p),
            }
            for p in sorted(RAW_CA_DIR.glob("*.pdf"))
        ]
        if RAW_CA_DIR.exists()
        else []
    )

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "governance_mode": "RESEARCH_REMEDIATION_READ_ONLY",
        "auto_approvals_performed": 0,
        "domain_a_membership_review": {
            "total_events": len(ev_rows),
            "pending_human_review": sum(1 for r in ev_rows if r.get("reviewer_decision") == "PENDING_HUMAN_REVIEW"),
            "pilot_events": len(pilot_ids),
            "valid_sha256_count": sum(1 for r in ev_rows if len((r.get("sha256") or "").strip()) == 64),
            "disk_match_by_filename": by_filename_match,
            "disk_match_by_sha256": by_sha_fallback_match,
            "missing_on_disk": missing_from_disk,
            "by_priority_tier": dict(tier_counts_events),
            "top_priority_events": prioritized_events[:25],
        },
        "domain_b_isin_transitions": {
            "total_pairs": len(tr_unres),
            "resolved_pairs": 0,
            "unresolved_pairs": len(tr_unres),
            "by_priority_tier": dict(tier_counts_transitions),
            "transitions": prioritized_transitions,
        },
        "domain_c_corporate_action_coverage": {
            "total_observed_isins": len(ca_rows),
            "not_yet_investigated": ca_status_counts.get("NOT_YET_INVESTIGATED", 0),
            "identity_transition_pending": ca_status_counts.get("IDENTITY_TRANSITION_OBSERVED_NOTICE_PENDING", 0),
            "official_notice_found_pending_review": ca_status_counts.get("OFFICIAL_NOTICE_FOUND_PENDING_REVIEW", 0),
            "status_breakdown": dict(ca_status_counts),
            "archived_ca_pdfs": ca_acquired_files,
        },
        "priority_weights": {
            "research_impact_max": 30,
            "affected_events_max": 20,
            "evidence_availability_max": 20,
            "corporate_action_relevance_max": 15,
            "data_integrity_risk_max": 15,
            "total_max": 100,
        },
    }


def register_acquired_document(
    *,
    file_path: Path,
    authority_tier: SourceAuthorityTier,
    source_url: str,
    publication_date: str | None = None,
    effective_date: str | None = None,
    linked_security: str | None = None,
    linked_event_id: str | None = None,
    notes: str = "",
    ledger_path: Path = ACQUISITION_LEDGER,
) -> EvidenceAcquisitionRecord:
    """Register an already-downloaded primary document without auto-verifying it."""
    if not file_path.exists() or not file_path.is_file():
        raise FileNotFoundError(f"Evidence file not found: {file_path}")
    sha = _compute_file_sha256(file_path)
    rec = EvidenceAcquisitionRecord(
        record_id=f"ACQ_{sha[:12].upper()}",
        authority_tier=authority_tier,
        source_url=source_url.strip(),
        retrieval_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        publication_date=publication_date,
        effective_date=effective_date,
        file_name=file_path.name,
        relative_path=str(file_path.relative_to(REPO_ROOT)).replace("\\", "/")
        if file_path.is_relative_to(REPO_ROOT)
        else str(file_path),
        file_size_bytes=file_path.stat().st_size,
        sha256=sha,
        linked_security=linked_security,
        linked_event_id=linked_event_id,
        notes=notes,
        verification_status=EvidenceVerificationStatus.DOWNLOADED_PENDING_REVIEW,
    )

    existing: list[dict[str, Any]] = []
    if ledger_path.exists():
        existing = json.loads(ledger_path.read_text(encoding="utf-8"))
    if any(r.get("sha256") == rec.sha256 and r.get("file_name") == rec.file_name for r in existing):
        raise ValueError(f"Duplicate evidence record already registered for {rec.file_name} ({rec.sha256[:12]}).")
    existing.append(rec.model_dump(mode="json"))
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    return rec
