# PHASE 11 — P1 MEMBERSHIP EVIDENCE CLASSIFICATION AUDIT

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero DB writes, zero approvals/rejections, zero AI regeneration, zero downloads, zero helper scripts added to repo)*  
**Scope:** Exact **`409`** `P1` membership events from `docs/PHASE_11_MEMBERSHIP_DEEP_AUDIT.md`.

---

## 1. Executive Summary
- **Scope Verified:** **`409` unique events** (`2023`: `77`, `2024`: `120`, `2025`: `96`, `2026`: `116`; `REMOVAL`: `205`, `ADDITION`: `204`).
- **All `409 / 409` resolve by exact SHA-256 content match** to just **`9` distinct official NSE Indices PDFs** on disk (`0` missing, `0` hash mismatches). None are missing files — the `P1` flag comes purely from manifest-ID naming (`409` events), `RESOLVED_FROM_SOURCE_MANIFEST` (`96` 2025 events), and missing `announcement_date` (`313` events).
- **Important nuance:** A SHA-256 content match proves **file integrity**, NOT event content. Only `ind_prs28022024.pdf` (for `P0` `IREDA`/`VGUARD` rows) has had its PDF pages inspected in this session; full content verification of all `409` events remains pending human review.

---

## 2. Evidence Classification Totals (`E1–E6`, Precedence: `E3/E4 > E2 > E5 > E1`)

| Category | Events | Distinct PDFs | Hash Status | Match Mode | PDFs |
| :--- | ---: | ---: | :--- | :--- | :--- |
| **`E3`** *(existing metadata conflict flag)* | **`96`** | `2` | `96 / 96` SHA-256 match | `SHA256_CONTENT_MATCH` | `ind_prs21022025.pdf`, `ind_prs22082025.pdf` |
| **`E2`** *(content-hash match; secondary flag: `missing_announcement_date`)* | **`313`** | `7` | `313 / 313` SHA-256 match | `SHA256_CONTENT_MATCH` | `ind_prs17022023_1.pdf`, `ind_prs17082023.pdf`, `ind_prs05092023.pdf`, `ind_prs28022024.pdf`, `ind_prs23082024.pdf`, `NSEI_PR_20260223_N500__ind_prs23022026.pdf`, `NSEI_PR_20260810_N500__ind_prs10082026.pdf` |
| `E1`, `E4`, `E5`, `E6` | `0` | `0` | — | — | `E5` (`313` missing `announcement_date`) subsumed into `E2` per precedence rule |
| **Total** | **`409`** | **`9`** | **`409 / 409`** | **`SHA256_CONTENT_MATCH`** | All `9` official PDFs exist locally |

---

## 3. Metadata & Temporal Checks
- **Missing `announcement_date`:** **`313 / 409`** (`2023`, `2024`, `2026`). All `96` `2025` rows populate `announcement_date`.
- **`announcement_date > effective_date`:** **`0`**.
- **Duplicate `event_id`s:** **`0`**.
- **Conflict status:** `313` `NONE` | `96` `RESOLVED_FROM_SOURCE_MANIFEST` *(not an active factual conflict — historical flag documenting earlier manifest reconciliation)*.
- **All `409` events remain `PENDING_HUMAN_REVIEW`.**

---

## 4. P1 Subgroup Prioritization
| Subgroup | Count | Rationale | Recommended Human Action |
| :--- | ---: | :--- | :--- |
| **`P1-A`** (`E3` — manifest conflict flag) | **`96`** | Carries historical `RESOLVED_FROM_SOURCE_MANIFEST` tag (`2025` cycle). | Confirm against `ind_prs21022025.pdf` & `ind_prs22082025.pdf` first. |
| **`P1-B`** (`E2` — manifest ID + missing `announcement_date`) | **`313`** | Source column uses manifest ID (e.g. `NSEI_PR_20230217_N500`) instead of raw PDF filename, and `announcement_date` is blank. | Review PDF by year (`2023` → `2024` → `2026`) and backfill `announcement_date` directly from page 1 of each PDF. |
| `P1-C`, `P1-D`, `P1-E` | `0` | No multi-document or uncategorized cases within `P1`. | — |

---

## 5. Representative 25-Event Sample

| Event ID | Year | Symbol | ISIN | Type | Effective | Ann. Date | Manifest ID → Resolved PDF | Match Mode | Conflict | Secondary Flags |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ev2025_001` | 2025 | `ACI` | `INE128X01021` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_002` | 2025 | `AVANTIFEED` | `INE871C01038` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_003` | 2025 | `BALAMINES` | `INE050E01027` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_004` | 2025 | `BIRLACORPN` | `INE340A01012` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_005` | 2025 | `CELLO` | `INE0LMW01024` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_006` | 2025 | `CHEMPLASTS` | `INE488A01050` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_007` | 2025 | `CIEINDIA` | `INE536H01010` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_008` | 2025 | `EASEMYTRIP` | `INE07O001026` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_009` | 2025 | `EQUITASBNK` | `INE063P01018` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `ev2025_010` | 2025 | `FINEORG` | `INE686Y01026` | `REMOVAL` | `2025-03-28` | `2025-02-21` | `NSEI_PR_20250221_N500` → `ind_prs21022025.pdf` | `SHA256_CONTENT_MATCH` | `RESOLVED_FROM_SOURCE_MANIFEST` | `conflict,manifest_id_sha_match` |
| `N500_202303_REM_01_ABSLAMC` | 2023 | `ABSLAMC` | `INE404A01024` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_02_ALOKINDS` | 2023 | `ALOKINDS` | `INE270A01029` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_03_ASTRAZEN` | 2023 | `ASTRAZEN` | `INE203A01020` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_04_BHARATRAS` | 2023 | `BHARATRAS` | `INE838B01013` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_05_CAPLIPOINT` | 2023 | `CAPLIPOINT` | `INE475E01026` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_06_DHANI` | 2023 | `DHANI` | `INE274G01010` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_07_DBL` | 2023 | `DBL` | `INE917M01012` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_08_HATSUN` | 2023 | `HATSUN` | `INE473B01035` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_09_INDOCO` | 2023 | `INDOCO` | `INE873D01024` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_10_MOIL` | 2023 | `MOIL` | `INE490G01020` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_11_PRIVISCL` | 2023 | `PRIVISCL` | `INE959A01019` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_12_PGHL` | 2023 | `PGHL` | `INE199A01012` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_13_SFL` | 2023 | `SFL` | `INE916U01025` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_14_SHILPAMED` | 2023 | `SHILPAMED` | `INE790G01031` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |
| `N500_202303_REM_15_SIS` | 2023 | `SIS` | `INE285J01028` | `REMOVAL` | `2023-03-31` | `MISSING` | `NSEI_PR_20230217_N500` → `ind_prs17022023_1.pdf` | `SHA256_CONTENT_MATCH` | `NONE` | `manifest_id_sha_match,missing_ann_date` |

## 6. Recommended Next Steps (NOT Executed)
1. Inspect the remaining `8` un-audited PDFs (`ind_prs21022025.pdf`, `ind_prs22082025.pdf`, `ind_prs17022023_1.pdf`, `ind_prs17082023.pdf`, `ind_prs05092023.pdf`, `ind_prs23082024.pdf`, `NSEI_PR_20260223_N500__ind_prs23022026.pdf`, `NSEI_PR_20260810_N500__ind_prs10082026.pdf`) page-by-page.
2. Backfill `announcement_date` for the `313` `E2` events from page 1 of each official PDF during authorized remediation.
3. Proceed to authorized human review once the `5` practice cases are completed.

**STOP:** Read-only classification audit complete. Zero existing files, database records, or review statuses modified.
