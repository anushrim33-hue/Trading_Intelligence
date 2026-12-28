# Phase 11.4.2.2 — 2024 Event Ledger Reconciliation Report

**Project:** Trading Intelligence System  
**Script:** `scripts/reconcile_2024_event_ledger.py`  
**Tests:** `backend/tests/test_phase_11_4_2_2_reconciliation.py`  
**Review Posture:** All `124` events remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero auto-rejections, zero registry admissions. Original raw evidence and Phase 11.4.2 manifest are completely untouched.

---

## 1. Reconciliation Summary

| Metric | Value |
| :--- | ---: |
| Original 2024 Events Preserved | **`122`** (`61` `ADDITION`, `61` `REMOVAL`) |
| New Revocation Events Added | **`2`** (`REVOCATION`) |
| **Total Reconciled Event Count** | **`124`** |
| Duplicate `event_id`s | **`0`** |
| `identity_status` Distribution | `VERIFIED_IDENTITY: 124` |
| **`review_status` Distribution** | **`PENDING_REVIEW: 124`** |
| Human-Approved Count | **`0`** |
| Registry-Accepted Count | **`0`** |
| All 2024 Source Hashes Verified | **`True`** (`7 / 7` files OK) |

---

## 2. Source Verification (`ind_prs19032024.pdf`)

- **Path:** `data/raw/nifty_indices/evidence_archive/2024/ind_prs19032024.pdf`
- **Size:** `260,711` bytes
- **Expected SHA-256:** `1bef44dabdf594b9390b15329de1d9f38a8ab96af2abea243e99311b6d61587e`
- **Actual SHA-256:** `1bef44dabdf594b9390b15329de1d9f38a8ab96af2abea243e99311b6d61587e` (**MATCH**)
- **Publication Date:** `2024-03-19` (`Mumbai, March 19, 2024`)
- **Effective Date:** `2024-03-28` (`close of March 27, 2024`)
- **Exact Stated Reason (Page 1):**
  > *"As IREDA breached one of the requirements of SEBI Portfolio Concentration Norms for Equity Exchange Traded Funds (ETFs) and Index Funds related to impact cost, the Committee has decided to revoke its earlier decision to include IREDA announced on February 28, 2024."*
- **Exact Nifty 500 Table Entries (Page 1, Sr. No. 1):**
  - `Indian Renewable Energy Dev. Agency Ltd.` | `IREDA` | **`Inclusion revoked`**
  - `V-Guard Industries Ltd.` | `VGUARD` | **`Exclusion revoked`**

---

## 3. Explicit Event Chains

Full machine-readable chain exported to `docs/PHASE_11_4_2_2_EVENT_CHAIN.csv`:

### `CHAIN_2024_IREDA` (`INE202E01016`)
| Step | Event ID | Type | Action | Pub Date | Effective Date | Links | Source PDF | Status |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `N500_202403_ADD_15_IREDA` | `ADDITION` | — | `2024-02-28` | `2024-03-28` | `superseded_by: N500_202403_REV_01_IREDA` | `ind_prs28022024.pdf` | `PENDING_REVIEW` |
| 2 | `N500_202403_REV_01_IREDA` | `REVOCATION` | `INCLUSION_REVOKED` | `2024-03-19` | `2024-03-28` | `supersedes: N500_202403_ADD_15_IREDA` | `ind_prs19032024.pdf` | `PENDING_REVIEW` |
| 3 | `N500_202409_ADD_12_IREDA` | `ADDITION` | — | `2024-08-23` | `2024-09-30` | *(separate event)* | `ind_prs23082024.pdf` | `PENDING_REVIEW` |

### `CHAIN_2024_VGUARD` (`INE951I01027`)
| Step | Event ID | Type | Action | Pub Date | Effective Date | Links | Source PDF | Status |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `N500_202403_REM_31_VGUARD` | `REMOVAL` | — | `2024-02-28` | `2024-03-28` | `superseded_by: N500_202403_REV_02_VGUARD` | `ind_prs28022024.pdf` | `PENDING_REVIEW` |
| 2 | `N500_202403_REV_02_VGUARD` | `REVOCATION` | `EXCLUSION_REVOKED` | `2024-03-19` | `2024-03-28` | `supersedes: N500_202403_REM_31_VGUARD` | `ind_prs19032024.pdf` | `PENDING_REVIEW` |

---

## 4. Schema Limitation & Backward-Compatible Extension

The Phase 11.4.2 flat manifest schema did not include revocation-link fields. Rather than running a risky database/model migration or mutating existing event statuses, the reconciliation ledger adds five optional, backward-compatible string fields:
- `supersedes_event_id`
- `superseded_by_event_id`
- `revocation_action` (`INCLUSION_REVOKED` / `EXCLUSION_REVOKED`)
- `revocation_reason`
- `linked_notice_pdf`

Original Phase 11.4.2 manifest (`data/manifests/phase_11_4_2_2024_evidence_manifest.json`) remains completely untouched.

---

## 5. Hash Verification & Reproducibility Tests

- **Hash check:** `7 / 7` 2024 files verified (`ind_prs28022024.pdf`, `ind_prs23082024.pdf`, `ind_prs19032024.pdf`, and all 4 2024 bhavcopy ZIPs). Zero mismatches.
- **Test command:**
  `pytest backend/tests/test_phase_11_4_2_2_reconciliation.py -v`
- **Test result:** **`2 passed in 0.07s`**
  - `test_reconciliation_preserves_originals_and_links_revocations` — `PASSED`
  - `test_reconciliation_is_deterministic` — `PASSED`

---

## 6. Unresolved Items & Safety Confirmation

- All `124` events still await explicit human review through the controlled workflow.
- Five `BE`-series additions (`HSCL`, `JAIBALAJI`, `SCHNEIDER`, `GET&D`, `PTCIL`) remain flagged for human awareness.
- No ad-hoc interim replacements outside `ind_prs19032024.pdf` have been systematically acquired yet.
- No models were trained, no factor performance was calculated, no broker was connected, and 2023 acquisition / Phase 11.5 were **not** started.
