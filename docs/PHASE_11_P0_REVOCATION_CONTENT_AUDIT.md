# PHASE 11 — P0 REVOCATION PRIMARY DOCUMENT CONTENT AUDIT

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero DB writes, zero approvals/rejections, zero downloads, zero AI regeneration, zero helper scripts)*  
**Scope:** The `4` `P0` events from `docs/PHASE_11_MEMBERSHIP_DEEP_AUDIT.md` (`IREDA` & `VGUARD`, `2024-03-28`).

---

## 1. Archived Primary Documents Inspected

| Document | Path | Pages | SHA-256 (Verified Against Manifest) | Issuing Authority | Publication Date | Effective Date |
| :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| **`ind_prs28022024.pdf`** | `data/raw/nifty_indices/evidence_archive/2024/ind_prs28022024.pdf` | `37` | `5c70d043edde682a31fc5fa043a3b829a380fc9896de904bcb76d64b8319f698` (**MATCH**) | Index Maintenance Sub-Committee (Equity), NSE Indices Limited | `2024-02-28` *(Mumbai)* | `2024-03-28` *(close of `2024-03-27`)* |
| **`ind_prs19032024.pdf`** | `data/raw/nifty_indices/evidence_archive/2024/ind_prs19032024.pdf` | `4` | `1bef44dabdf594b9390b15329de1d9f38a8ab96af2abea243e99311b6d61587e` (**MATCH**) | Index Maintenance Sub-Committee (Equity), NSE Indices Limited | `2024-03-19` *(Mumbai)* | `2024-03-28` *(close of `2024-03-27`)* |

*(Neither press release prints a separate circular reference number or 12-character ISIN strings; ISINs `INE202E01016` and `INE951I01027` are resolved separately via the official NSE historical bhavcopy identity evidence.)*

---

## 2. Actual PDF Content Findings & Exact Page Citations

### `ind_prs28022024.pdf` (Original Semi-Annual Review)
- **Page 1:** Sets effective date as **"March 28, 2024 (close of March 27, 2024)"**.
- **Page 3 (Nifty 500):**
  - Row `15`: **`Indian Renewable Energy Development Agency Ltd. | IREDA`** (inclusion)
  - Row `31`: **`V-Guard Industries Ltd. | VGUARD`** (exclusion)

### `ind_prs19032024.pdf` (Official Revocation Notice)
- **Page 1 — Section A (`Replacement on account of non-compliance of SEBI Portfolio Concentration Norms`):**
  - *"As IREDA breached one of the requirements of SEBI Portfolio Concentration Norms for Equity Exchange Traded Funds (ETFs) and Index Funds related to impact cost, the Committee has decided to revoke its earlier decision to include IREDA announced on February 28, 2024."*
  - **Table Sr. No. 1 (`Nifty 500`):**
    - **`Indian Renewable Energy Dev. Agency Ltd. | IREDA | Inclusion revoked`**
    - **`V-Guard Industries Ltd. | VGUARD | Exclusion revoked`**
- **Page 2:**
  - *"This press release should be read in consonance with the press release issued on February 28, 2024. All other replacements announced on February 28, 2024 shall remain unchanged."*

---

## 3. Event-Level Evidence-Only Classifications

*(Evidence-only classifications — **NOT** human membership decisions. All `4` events remain `PENDING_HUMAN_REVIEW` in the queue.)*

| Event ID | Type | Symbol | ISIN | Effective | PDF & Page | Evidence-Only Classification | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `N500_202403_ADD_15_IREDA` | `ADDITION` | `IREDA` | `INE202E01016` | `2024-03-28` | `ind_prs28022024.pdf` p.1, p.3 *(superseded by `ind_prs19032024.pdf` p.1)* | **`CONTENT_SUPPORTS_EVENT`** *(superseded — do not apply to index)* | Accurately records the `2024-02-28` announced inclusion; canceled before effective date by `ind_prs19032024.pdf`. |
| `N500_202403_REM_31_VGUARD` | `REMOVAL` | `VGUARD` | `INE951I01027` | `2024-03-28` | `ind_prs28022024.pdf` p.1, p.3 *(superseded by `ind_prs19032024.pdf` p.1)* | **`CONTENT_SUPPORTS_EVENT`** *(superseded — do not apply to index)* | Accurately records the `2024-02-28` announced exclusion; canceled before effective date by `ind_prs19032024.pdf`. |
| `N500_202403_REV_01_IREDA` | `REVOCATION` | `IREDA` | `INE202E01016` | `2024-03-28` | `ind_prs19032024.pdf` p.1 (Sr. No. 1), p.2 | **`CONTENT_SUPPORTS_EVENT`** | Explicitly states **`Inclusion revoked`** for Nifty 500 on `2024-03-28`. |
| `N500_202403_REV_02_VGUARD` | `REVOCATION` | `VGUARD` | `INE951I01027` | `2024-03-28` | `ind_prs19032024.pdf` p.1 (Sr. No. 1), p.2 | **`CONTENT_SUPPORTS_EVENT`** | Explicitly states **`Exclusion revoked`** for Nifty 500 on `2024-03-28`. |

---

## 4. Unresolved Questions / Ambiguities
- **None on revocation wording** — both PDFs are completely readable, unambiguous, and mutually consistent.
- **Minor provenance notes:**
  - Press releases omit ISINs (handled via verified NSE historical bhavcopy cross-reference).
  - Press releases carry publication dates rather than standalone circular reference numbers.
  - Note: in `ind_prs28022024.pdf`, `announcement_date` (`2024-02-28`) and in `ind_prs19032024.pdf`, `announcement_date` (`2024-03-19`) can be backfilled during authorized human review.

## 5. Recommended Human Reviewer Actions (NOT Executed)
1. Review each `2024-03-28` pair **together**: confirm the `ADDITION`/`REMOVAL` event is linked as **superseded** by its `REVOCATION` event so reconstruction does **not** add `IREDA` or remove `VGUARD` on `2024-03-28`.
2. Record explicit JWT-authenticated human decisions citing `ind_prs28022024.pdf` (p.1, p.3) and `ind_prs19032024.pdf` (p.1 Sr. No. 1, p.2).
3. Record `announcement_date` values (`2024-02-28` and `2024-03-19`) inside the reviewer rationale / metadata during future remediation.

**STOP:** Read-only content audit complete. Zero existing files, database records, or review statuses modified.
