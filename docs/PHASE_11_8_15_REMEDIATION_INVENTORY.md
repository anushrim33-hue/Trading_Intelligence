# Phase 11.8.15 — Master Historical Data Remediation Inventory

**Date:** `2026-12-28`  
**Previous Phase Verdict:** `CONDITIONAL PASS` (Phase 11.8.14)  
**Mode:** Read-Only Remediation Audit & Prioritization (zero raw file modifications, zero auto-approvals)

## Summary of Blocker Counts

| Remediation Domain | Total Items | Initial Open | Resolved in 11.8.15 | Remaining Open | Integrity Status |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **A. Membership Review Events** | `1,125` | `1,125` `PENDING_HUMAN_REVIEW` | `0` *(human review required)* | `1,125` | **`1,125 / 1,125` disk SHA-256 verified** (`714` exact filename + `411` SHA-256 content match, **`0` missing on disk**) |
| **B. ISIN Transition Pairs** | `41` | `41` unresolved | `0` *(primary circulars pending)* | `41` | `41 / 41` prioritized **`CRITICAL`** |
| **C. Corporate-Action Coverage (ISINs)** | `8,087` | `8,005` `NOT_YET_INVESTIGATED`, `81` transition pending, `1` notice pending review | `0` *(bulk acquisition pending)* | `8,087` | `1` official PDF archived (`CML60172_TATACOFFEE.pdf`, SHA-256 `d1dbddc6...9ac7e`) |

---

## Domain A — Historical Nifty 500 Membership Review (`1,125` Events)
- **Source Ledger:** `docs/PHASE_11_8_10_EVENT_REVIEW_STATUS_WITH_SHA256.csv` (`1,125` rows, untouched)
- **Controlled Pilot:** `docs/PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv` (`25` events, untouched)
- **Event Types:** `562` `REMOVAL`, `561` `ADDITION`, `2` `REVOCATION`
- **Human Review Status:** `1,125 / 1,125` `PENDING_HUMAN_REVIEW` (`0` approved, `0` rejected, `0` fabricated)
- **Conflicts:** `1,029` `NONE`, `96` `RESOLVED_FROM_SOURCE_MANIFEST`
- **SHA-256 Traceability:** `1,125 / 1,125` valid 64-char hex hashes
- **Disk Archive Verification:**
  - `714` events matched directly by exact PDF filename (`53` unique PDFs under `data/raw/nifty_indices/`).
  - `411` events matched by exact SHA-256 content hash (rows whose `source_document` column holds a manifest source ID such as `NSEI_PR_20230217_N500` rather than a raw filename).
  - **`0` events missing from disk.**
- **Priority Tiers:** `13` `HIGH`, `1,112` `MEDIUM` (top items: `N500_202403_REV_01_IREDA` score `65`, `N500_202403_REV_02_VGUARD` score `65`, `ev2025_001` score `60`).

---

## Domain B — Unresolved ISIN Transition Pairs (`41` Pairs)
- **Source Ledgers:** `docs/PHASE_11_8_4_ISIN_TRANSITION_INVENTORY.csv` & `docs/PHASE_11_8_4B_UNRESOLVED_TRANSITIONS.csv`
- **Status:** `41 / 41` `OBSERVED_TRANSITION_PRIMARY_NOTICE_PENDING`
- **Priority Tiers:** `41 / 41` **`CRITICAL`** (top score `87 / 100`, e.g., `TR_006_INFIBEAM`, `TR_007_YESBANK`, `TR_008_SUNTECK`).
- **Action Required:** Acquire official NSE corporate-action circulars / issuer notices confirming split, bonus, consolidation, face-value change, or demerger for each transition pair.

---

## Domain C — Corporate-Action Adjustment Coverage (`8,087` Observed ISINs)
- **Source Ledger:** `docs/PHASE_11_8_4_CORPORATE_ACTION_COVERAGE_MATRIX.csv`
- **Breakdown:**
  - `NOT_YET_INVESTIGATED`: `8,005`
  - `IDENTITY_TRANSITION_OBSERVED_NOTICE_PENDING`: `81`
  - `OFFICIAL_NOTICE_FOUND_PENDING_REVIEW`: `1` (`TATACOFFEE` — `data/raw/nse/corporate_actions/CML60172_TATACOFFEE.pdf`, `468,415` bytes, SHA-256 `d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e`)
- **Action Required:** Controlled primary-source acquisition workflow starting with the `41` `CRITICAL` ISIN transition pairs and active Nifty 500 universe ISINs.
