"""Deterministic Phase 11.4.2.2 reconciliation script for 2024 Nifty 500 event ledger.

Integrates the official intervening revocation notice `ind_prs19032024.pdf` into a
reconciled 2024 evidence manifest and event-chain CSV WITHOUT modifying any original
raw files, WITHOUT modifying the Phase 11.4.2 manifest, and WITHOUT changing any
event's review status (`PENDING_REVIEW`).
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_MANIFEST_PATH = REPO_ROOT / "data/manifests/phase_11_4_2_2024_evidence_manifest.json"
REVOCATION_PDF_PATH = REPO_ROOT / "data/raw/nifty_indices/evidence_archive/2024/ind_prs19032024.pdf"
EXPECTED_REVOCATION_PDF_SHA256 = "1bef44dabdf594b9390b15329de1d9f38a8ab96af2abea243e99311b6d61587e"

OUT_MANIFEST_DOCS = REPO_ROOT / "docs/PHASE_11_4_2_2_RECONCILIATION_MANIFEST.json"
OUT_MANIFEST_DATA = REPO_ROOT / "data/manifests/phase_11_4_2_2_2024_reconciliation_manifest.json"
OUT_CHAIN_CSV = REPO_ROOT / "docs/PHASE_11_4_2_2_EVENT_CHAIN.csv"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reconcile_2024_ledger(
    repo_root: Path = REPO_ROOT,
    write_outputs: bool = True,
) -> dict[str, Any]:
    source_manifest_path = repo_root / "data/manifests/phase_11_4_2_2024_evidence_manifest.json"
    revocation_pdf_path = repo_root / "data/raw/nifty_indices/evidence_archive/2024/ind_prs19032024.pdf"

    source_manifest = json.loads(source_manifest_path.read_text(encoding="utf-8"))

    # 1. Verify all original 2024 PDFs and bhavcopy ZIPs against their recorded SHA-256 hashes
    hash_checks: list[dict[str, Any]] = []
    for entry in source_manifest["pdfs"] + source_manifest["bhavcopies"]:
        fp = repo_root / entry["path"]
        actual = sha256_file(fp)
        expected = entry["sha256"]
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {entry['path']}: expected {expected}, got {actual}")
        hash_checks.append(
            {
                "path": entry["path"],
                "expected_sha256": expected,
                "actual_sha256": actual,
                "verified": True,
            }
        )

    # 2. Verify the March 19, 2024 revocation notice PDF
    rev_actual_sha = sha256_file(revocation_pdf_path)
    if rev_actual_sha != EXPECTED_REVOCATION_PDF_SHA256:
        raise ValueError(
            f"SHA-256 mismatch for ind_prs19032024.pdf: "
            f"expected {EXPECTED_REVOCATION_PDF_SHA256}, got {rev_actual_sha}"
        )
    rev_size = revocation_pdf_path.stat().st_size
    hash_checks.append(
        {
            "path": "data/raw/nifty_indices/evidence_archive/2024/ind_prs19032024.pdf",
            "expected_sha256": EXPECTED_REVOCATION_PDF_SHA256,
            "actual_sha256": rev_actual_sha,
            "verified": True,
        }
    )

    rev_source_record = {
        "source_id": "NSEI_PR_20240319_N500_REV",
        "filename": "ind_prs19032024.pdf",
        "path": "data/raw/nifty_indices/evidence_archive/2024/ind_prs19032024.pdf",
        "title": "Replacements in indices w.e.f. March 28 2024",
        "url": "https://www.niftyindices.com/Press_Release/ind_prs19032024.pdf",
        "size_bytes": rev_size,
        "sha256": rev_actual_sha,
        "publication_date": "2024-03-19",
        "close_of_date": "2024-03-27",
        "effective_date": "2024-03-28",
        "supersedes_source_id": "NSEI_PR_20240228_N500",
        "stated_reason": (
            "As IREDA breached one of the requirements of SEBI Portfolio Concentration Norms "
            "for Equity Exchange Traded Funds (ETFs) and Index Funds related to impact cost, "
            "the Committee has decided to revoke its earlier decision to include IREDA "
            "announced on February 28, 2024."
        ),
    }

    # 3. Copy all 122 original events verbatim without changing review_status or dropping any event
    original_events: list[dict[str, Any]] = []
    superseded_map = {
        "N500_202403_ADD_15_IREDA": "N500_202403_REV_01_IREDA",
        "N500_202403_REM_31_VGUARD": "N500_202403_REV_02_VGUARD",
    }

    for ev in source_manifest["events"]:
        ev_copy = dict(ev)
        # Preserve original review posture strictly
        ev_copy["review_status"] = "PENDING_REVIEW"
        ev_copy["human_approved"] = False
        ev_copy["registry_accepted"] = False
        ev_copy["supersedes_event_id"] = ""
        ev_copy["superseded_by_event_id"] = superseded_map.get(ev["event_id"], "")
        ev_copy["revocation_action"] = ""
        ev_copy["revocation_reason"] = ""
        ev_copy["linked_notice_pdf"] = "ind_prs19032024.pdf" if ev["event_id"] in superseded_map else ""
        original_events.append(ev_copy)

    # 4. Construct the 2 explicit revocation events (both remain PENDING_REVIEW)
    revocation_events: list[dict[str, Any]] = [
        {
            "event_id": "N500_202403_REV_01_IREDA",
            "cycle": "2024-03",
            "source_id": "NSEI_PR_20240319_N500_REV",
            "source_pdf": "ind_prs19032024.pdf",
            "source_pdf_sha256": rev_actual_sha,
            "event_type": "REVOCATION",
            "company_name": "Indian Renewable Energy Dev. Agency Ltd.",
            "symbol": "IREDA",
            "publication_date": "2024-03-19",
            "close_of_date": "2024-03-27",
            "effective_date": "2024-03-28",
            "verification_date": "2024-03-28",
            "verification_direction": "EFFECTIVE_DATE",
            "bhavcopy_file": "cm28MAR2024bhav.csv.zip",
            "bhavcopy_schema": "LEGACY",
            "historical_isin": "INE202E01016",
            "security_series": "EQ",
            "identity_status": "VERIFIED_IDENTITY",
            "review_status": "PENDING_REVIEW",
            "human_approved": False,
            "registry_accepted": False,
            "supersedes_event_id": "N500_202403_ADD_15_IREDA",
            "superseded_by_event_id": "",
            "revocation_action": "INCLUSION_REVOKED",
            "revocation_reason": (
                "SEBI Portfolio Concentration Norms for Equity ETFs and Index Funds "
                "(impact cost breach); Inclusion revoked before March 28, 2024 effective date."
            ),
            "linked_notice_pdf": "ind_prs19032024.pdf",
            "notes": "revokes_N500_202403_ADD_15_IREDA_prior_to_effective_date;do_not_invent_exclusion",
        },
        {
            "event_id": "N500_202403_REV_02_VGUARD",
            "cycle": "2024-03",
            "source_id": "NSEI_PR_20240319_N500_REV",
            "source_pdf": "ind_prs19032024.pdf",
            "source_pdf_sha256": rev_actual_sha,
            "event_type": "REVOCATION",
            "company_name": "V-Guard Industries Ltd.",
            "symbol": "VGUARD",
            "publication_date": "2024-03-19",
            "close_of_date": "2024-03-27",
            "effective_date": "2024-03-28",
            "verification_date": "2024-03-27",
            "verification_direction": "PRE_EFFECTIVE_CLOSE",
            "bhavcopy_file": "cm27MAR2024bhav.csv.zip",
            "bhavcopy_schema": "LEGACY",
            "historical_isin": "INE951I01027",
            "security_series": "EQ",
            "identity_status": "VERIFIED_IDENTITY",
            "review_status": "PENDING_REVIEW",
            "human_approved": False,
            "registry_accepted": False,
            "supersedes_event_id": "N500_202403_REM_31_VGUARD",
            "superseded_by_event_id": "",
            "revocation_action": "EXCLUSION_REVOKED",
            "revocation_reason": (
                "Consequential revocation following IREDA inclusion revocation; "
                "VGUARD exclusion revoked before March 28, 2024 effective date."
            ),
            "linked_notice_pdf": "ind_prs19032024.pdf",
            "notes": "revokes_N500_202403_REM_31_VGUARD_prior_to_effective_date",
        },
    ]

    all_events = original_events + revocation_events

    # Safety assertions
    event_ids = [e["event_id"] for e in all_events]
    if len(event_ids) != len(set(event_ids)):
        raise ValueError("Duplicate event_id detected in reconciled 2024 ledger")
    assert all(e["review_status"] == "PENDING_REVIEW" for e in all_events)
    assert all(e["human_approved"] is False for e in all_events)
    assert all(e["registry_accepted"] is False for e in all_events)

    event_type_counts = dict(sorted(Counter(e["event_type"] for e in all_events).items()))
    review_status_counts = dict(sorted(Counter(e["review_status"] for e in all_events).items()))
    identity_status_counts = dict(sorted(Counter(e["identity_status"] for e in all_events).items()))

    # Build deterministic reconciliation manifest (no wall-clock drift)
    reconciliation_manifest: dict[str, Any] = {
        "manifest_id": "phase_11_4_2_2_2024_reconciliation_ledger",
        "source_manifest_path": "data/manifests/phase_11_4_2_2024_evidence_manifest.json",
        "source_manifest_sha256": sha256_file(source_manifest_path),
        "original_event_count": len(original_events),
        "new_revocation_event_count": len(revocation_events),
        "total_event_count": len(all_events),
        "event_type_counts": event_type_counts,
        "identity_status_counts": identity_status_counts,
        "review_status_counts": review_status_counts,
        "human_approved_count": 0,
        "registry_accepted_count": 0,
        "all_source_hashes_verified": True,
        "revocation_source_pdf": rev_source_record,
        "event_chains": [
            {
                "chain_id": "CHAIN_2024_IREDA",
                "symbol": "IREDA",
                "historical_isin": "INE202E01016",
                "steps": [
                    {
                        "step": 1,
                        "event_id": "N500_202403_ADD_15_IREDA",
                        "date": "2024-02-28",
                        "effective_date": "2024-03-28",
                        "event_type": "ADDITION",
                        "source_pdf": "ind_prs28022024.pdf",
                        "review_status": "PENDING_REVIEW",
                    },
                    {
                        "step": 2,
                        "event_id": "N500_202403_REV_01_IREDA",
                        "date": "2024-03-19",
                        "effective_date": "2024-03-28",
                        "event_type": "REVOCATION",
                        "revocation_action": "INCLUSION_REVOKED",
                        "supersedes_event_id": "N500_202403_ADD_15_IREDA",
                        "source_pdf": "ind_prs19032024.pdf",
                        "review_status": "PENDING_REVIEW",
                    },
                    {
                        "step": 3,
                        "event_id": "N500_202409_ADD_12_IREDA",
                        "date": "2024-08-23",
                        "effective_date": "2024-09-30",
                        "event_type": "ADDITION",
                        "source_pdf": "ind_prs23082024.pdf",
                        "review_status": "PENDING_REVIEW",
                    },
                ],
            },
            {
                "chain_id": "CHAIN_2024_VGUARD",
                "symbol": "VGUARD",
                "historical_isin": "INE951I01027",
                "steps": [
                    {
                        "step": 1,
                        "event_id": "N500_202403_REM_31_VGUARD",
                        "date": "2024-02-28",
                        "effective_date": "2024-03-28",
                        "event_type": "REMOVAL",
                        "source_pdf": "ind_prs28022024.pdf",
                        "review_status": "PENDING_REVIEW",
                    },
                    {
                        "step": 2,
                        "event_id": "N500_202403_REV_02_VGUARD",
                        "date": "2024-03-19",
                        "effective_date": "2024-03-28",
                        "event_type": "REVOCATION",
                        "revocation_action": "EXCLUSION_REVOKED",
                        "supersedes_event_id": "N500_202403_REM_31_VGUARD",
                        "source_pdf": "ind_prs19032024.pdf",
                        "review_status": "PENDING_REVIEW",
                    },
                ],
            },
        ],
        "hash_checks": hash_checks,
        "events": all_events,
    }

    if write_outputs:
        serialized = json.dumps(reconciliation_manifest, indent=2) + "\n"
        (repo_root / "docs/PHASE_11_4_2_2_RECONCILIATION_MANIFEST.json").write_text(
            serialized, encoding="utf-8"
        )
        (repo_root / "data/manifests/phase_11_4_2_2_2024_reconciliation_manifest.json").write_text(
            serialized, encoding="utf-8"
        )

        # Write event-chain CSV (focused on the 5 linked chain events for clean human review)
        csv_cols = [
            "chain_id",
            "step",
            "event_id",
            "symbol",
            "historical_isin",
            "event_type",
            "revocation_action",
            "publication_date",
            "effective_date",
            "supersedes_event_id",
            "superseded_by_event_id",
            "source_pdf",
            "source_pdf_sha256",
            "bhavcopy_file",
            "identity_status",
            "review_status",
            "human_approved",
            "registry_accepted",
            "revocation_reason",
        ]
        ev_by_id = {e["event_id"]: e for e in all_events}
        csv_path = repo_root / "docs/PHASE_11_4_2_2_EVENT_CHAIN.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=csv_cols)
            w.writeheader()
            for chain in reconciliation_manifest["event_chains"]:
                for st in chain["steps"]:
                    ev = ev_by_id[st["event_id"]]
                    w.writerow(
                        {
                            "chain_id": chain["chain_id"],
                            "step": st["step"],
                            "event_id": ev["event_id"],
                            "symbol": ev["symbol"],
                            "historical_isin": ev["historical_isin"],
                            "event_type": ev["event_type"],
                            "revocation_action": ev.get("revocation_action", ""),
                            "publication_date": ev["publication_date"],
                            "effective_date": ev["effective_date"],
                            "supersedes_event_id": ev.get("supersedes_event_id", ""),
                            "superseded_by_event_id": ev.get("superseded_by_event_id", ""),
                            "source_pdf": ev["source_pdf"],
                            "source_pdf_sha256": ev["source_pdf_sha256"],
                            "bhavcopy_file": ev["bhavcopy_file"],
                            "identity_status": ev["identity_status"],
                            "review_status": ev["review_status"],
                            "human_approved": ev["human_approved"],
                            "registry_accepted": ev["registry_accepted"],
                            "revocation_reason": ev.get("revocation_reason", ""),
                        }
                    )

    return reconciliation_manifest


if __name__ == "__main__":
    result = reconcile_2024_ledger(write_outputs=True)
    print(
        f"RECONCILED | original={result['original_event_count']} "
        f"| revocations={result['new_revocation_event_count']} "
        f"| total={result['total_event_count']} "
        f"| review_statuses={result['review_status_counts']} "
        f"| hashes_verified={result['all_source_hashes_verified']}"
    )
