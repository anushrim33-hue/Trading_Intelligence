# PHASE 11 — FINAL P1 EVIDENCE INTEGRITY AUDIT

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero application code changes, zero database writes, zero helper scripts, zero temporary files, zero report modifications, zero approvals/rejections)*  
**Scope:** Independent audit of all **`409`** `P1` membership events (`2025` = `96`, `B01` = `40`, `B02–B07` = `273`) across the `10` completed reports.

---

## 1. Executive Verdict

> **VERDICT: `P1 EVIDENCE AUDIT PASS WITH LIMITATIONS`**

All **`409 / 409`** `P1` membership events reconcile **100% exactly** against the master ledger (`docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv`) with zero missing IDs, zero extra IDs, zero duplicate IDs, zero `P0` overlap, and zero database modifications. Every event has exactly one `V1` classification backed by exact PDF page and `Sr.` row citations, verified SHA-256 hashes, and independent official NSE bhavcopy ISIN corroboration. The `WITH LIMITATIONS` qualifier reflects documented, non-blocking evidence characteristics detailed in Section 7 (blank `announcement_date` fields in the ledger, absence of ISINs inside NSE Indices press releases, non-`EQ` series nuances, and absence of `.git` for diff-based history verification).

---

## 2. Exact Event Reconciliation (Check A)

| Batch / Group | Expected | Rows in Report | Unique IDs | Multiple Class. | Missing `p.<n>` | Missing `Sr.` | SHA-256 Recorded | ISIN Sep. Stated |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| **`2025`** (`PHASE_11_2025_MEMBERSHIP_96_EVENT_CONTENT_VERIFICATION.md`) | 96 | 96 | 96 | 0 | 0 | 0 | `True` | `True` |
| **`B01`** (`PHASE_11_B01_2023_40_EVENT_CONTENT_VERIFICATION.md`) | 40 | 40 | 40 | 0 | 0 | 0 | `True` | `True` |
| **`B02`** (`PHASE_11_B02_2023_1_EVENT_CONTENT_VERIFICATION.md`) | 1 | 1 | 1 | 0 | 0 | 0 | `True` | `True` |
| **`B03`** (`PHASE_11_B03_2023_36_EVENT_CONTENT_VERIFICATION.md`) | 36 | 36 | 36 | 0 | 0 | 0 | `True` | `True` |
| **`B04`** (`PHASE_11_B04_2024_66_EVENT_CONTENT_VERIFICATION.md`) | 66 | 66 | 66 | 0 | 0 | 0 | `True` | `True` |
| **`B05`** (`PHASE_11_B05_2024_54_EVENT_CONTENT_VERIFICATION.md`) | 54 | 54 | 54 | 0 | 0 | 0 | `True` | `True` |
| **`B06`** (`PHASE_11_B06_2026_62_EVENT_CONTENT_VERIFICATION.md`) | 62 | 62 | 62 | 0 | 0 | 0 | `True` | `True` |
| **`B07`** (`PHASE_11_B07_2026_54_EVENT_CONTENT_VERIFICATION.md`) | 54 | 54 | 54 | 0 | 0 | 0 | `True` | `True` |
| **TOTAL `P1`** | **409** | **409** | **409** | **0** | **0** | **0** | **8/8** | **8/8** |

### Authoritative Ledger Cross-Check (`docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv`)
- **Total rows in master CSV:** `1,125` (`2017–2026`).
- **Expected `P1` subset** (`2023`=`77`, `2024` non-`P0`=`120`, `2025`=`96`, `2026`=`116`): **`409`**.
- **Exact set match (`REP_IDS == CSV_P1_IDS`):** **`True`** (`MISSING = 0`, `EXTRA = 0`, `DUPS = 0`).
- **Remaining `313` inventory cross-check (`B01–B07` vs `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md`):** **`True`** (`MISSING = 0`, `EXTRA = 0`).

*(Note: `docs/PHASE_11_P1_MEMBERSHIP_EVIDENCE_CLASSIFICATION.md` contains summary totals for `409` events plus only a `25`-event representative sample table, so full ID-level reconciliation was performed against `docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv` and `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md`.)*

---

## 3. Evidence Quality Results (Check B)

- **Single classification per event:** **`409 / 409`** carry exactly one classification (`V1 = 409`, `V2 = 0`, `V3 = 0`, `V4 = 0`, `V5 = 0`; `multi_cls = 0`).
- **Exact PDF page & row citations:** **`409 / 409`** `V1` rows include both `p.<n>` and `Sr.` identifiers (`miss_page = 0`, `miss_sr = 0`).
- **SHA-256 recorded:** All `8 / 8` batch verification reports record full 64-character SHA-256 hashes matching their respective manifests.
- **ISIN separation:** All `8 / 8` batch verification reports explicitly state that the official NSE Indices PDFs do **not** print 12-character ISINs and separate PDF content verification from independent official NSE historical bhavcopy identity verification.
- **Special security series documented:**
  - `B04`: `3` `BE`-series additions (`HSCL`, `JAIBALAJI`, `SCHNEIDER`).
  - `B05`: `2` `BE`-series additions (`GET&D`, `PTCIL`) + `IDEA` `BL` block-deal co-row on `2024-09-30`.
  - `B06`: `1` `BE`-series removal (`RELINFRA`).
  - `B07`: `2` `BE`-series additions (`MTARTECH`, `STLTECH`) + `3` `RR`-series REIT additions (`BAGMANE`, `BIRET`, `EMBASSY`).
- **Blank `announcement_date` preserved:** Verified directly in `docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv` — **`313 / 313`** `2023`/`2024`/`2026` (`B01–B07`) rows remain **blank**, and **`96 / 96`** `2025` rows remain populated.
- **Superseding notices & footnotes preserved:**
  - `ind_prs19032024.pdf` revocation reference preserved in `B04` and master summary.
  - `TATACOFFEE` demerger footnote (`* On account of proposed scheme of arrangement for demerger`) preserved in `B01`.
  - Source PDF spelling typo (`AstraZenca Pharma India Ltd.`) preserved in `B01`, `B04`, and `B06`.

---

## 4. P0 / P1 Separation (Check C)

- **The `4` `P0` events recorded in `docs/PHASE_11_P0_REVOCATION_CONTENT_AUDIT.md`:**
  1. `N500_202403_ADD_15_IREDA` (original March 2024 inclusion, `ind_prs28022024.pdf` p.3 Sr. 15)
  2. `N500_202403_REM_31_VGUARD` (original March 2024 exclusion, `ind_prs28022024.pdf` p.3 Sr. 31)
  3. `N500_202403_REV_01_IREDA` (subsequent revocation, `ind_prs19032024.pdf`)
  4. `N500_202403_REV_02_VGUARD` (subsequent revocation, `ind_prs19032024.pdf`)
- **Presence in master CSV (`1,125` rows):** **`4 / 4`**.
- **Presence in verified `P1` set (`409` rows):** **`0 / 4`** (`202403_IREDA_OR_VGUARD_IN_P1: []`).
- **Double-counting check:** **`0`** `P0` events counted in `P1`. *(The separate `N500_202409_ADD_12_IREDA` event in `B05` is the distinct September 2024 semi-annual cycle.)*

---

## 5. Database Safety Results (Check D)

Read-only SQLite inspection (`file:...?mode=ro`, URI mode) of `data/workspace/tis_workspace.sqlite`:
- `membership_review_event_state`: **`0` rows**
- `membership_review_decision`: **`0` rows**
- `membership_review_audit`: **`0` rows**

Master CSV review-status check (`409` `P1` rows in `docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv`):
- `membership_verification`: **`['PENDING_REVIEW']`** (all `409`)
- `reviewer_decision`: **`['PENDING_HUMAN_REVIEW']`** (all `409`)

File modification timestamps (`.git` directory is **not** present in project root):
- `tis_workspace.sqlite`: `425,984` bytes, `mtime = 2026-12-28T17:14:38.210175` *(unchanged from prior to all P1 verification tasks)*
- `practice_sandbox.sqlite`: `20,480` bytes, `mtime = 2026-12-28T17:22:00.431178` *(unchanged from prior to all P1 verification tasks)*

---

## 6. Previous Exit Code 1 Investigation (Check E)

- **Which command failed:** The first attempt at the final `B02–B07` reconciliation command (`python -c "... f\"SELECT COUNT(*) FROM {t}\" ..."`).
- **Root cause:** **Windows PowerShell 5.1 shell-quoting / parsing error**, NOT a Python validation or data-integrity failure. PowerShell stripped/interpreted the escaped `\"` around the SQL string and attempted to resolve `*` as a PowerShell command (`*: The term '*' is not recognized as the name of a cmdlet...`). Python never ran the SQL query or reported any validation failure.
- **Rerun status:** Immediately rerun with unescaped single-quoted string concatenation (`'SELECT COUNT(*) FROM ' + t`); exited with **code `0`** and confirmed `TOTAL_UNIQUE_EVENTS=273`, `TOTAL_V1=273`, `CROSS_BATCH_DUPS=0`, `B01_OVERLAP=0`, `EV2025_OVERLAP=0`, and `0` rows in all three SQLite review tables.
- **Impact on integrity:** **None** (purely a shell-syntax issue in the read-only inline command).

---

## 7. Failed Checks & Limitations

- **Failed data-integrity checks:** **`0`**.
- **Documented limitations:**
  1. **`313 / 409`** `P1` ledger rows still have blank `announcement_date` (all `7` authoritative publication dates are captured on PDF page 1 and in the reports; no DB backfill executed).
  2. **No ISINs inside NSE Indices press releases:** ISIN verification depends on independent official NSE historical bhavcopies.
  3. **No `.git` repository** in project root; modification checks rely on filesystem timestamps and read-only DB inspection.
  4. **Special-series & cross-year nuances** (`8` `BE`, `3` `RR` REITs, `IDEA` `BL`, `3` cross-year `REMOVAL → REMOVAL` sequences) require human awareness during approval.
  5. **Human review pending:** `0 / 409` `P1` events approved by an authorized human reviewer; `P2`/`P3` (`712` events) have not been audited.

---

## 8. Recommended Next Action

1. Begin **authorized human review** of `P0` (`4` events) followed by `P1` (`409` events), referencing the exact PDF page/`Sr.` citations in the verified reports.
2. Decide separately whether to authorize a controlled, audited backfill of the `313` blank `announcement_date` fields using PDF page-1 publication dates.
3. Do **not** begin `P2`/`P3` verification, model training, or live trading until explicitly authorized.

**STOP:** Phase 11 Final P1 Evidence Integrity Audit complete.
