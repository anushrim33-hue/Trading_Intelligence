# PHASE 11 — DEEP READ-ONLY AUDIT OF ALL 1,125 PENDING MEMBERSHIP EVENTS

**Stage:** Membership Evidence Remediation — Stage 1  
**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code modified, zero DB writes, zero migrations, zero downloads, zero helper scripts added to repo)*

---

## 1. Executive Summary
- **Total Events:** **`1,125`** (`1,125` unique `event_id`s, `0` duplicates on `(isin, event_type, effective_date)`).
- **Why All `1,125` Are Pending:** **Zero authorized human reviews have been executed yet** (`membership_review_decision = 0`, `membership_review_event_state = 0` in `tis_workspace.sqlite`). It is **not** due to missing PDFs: **`1,125 / 1,125` (`100%`) match an archived PDF on disk by exact SHA-256** (`714` exact filename + `411` SHA-256 content match, `0` mismatches, `0` missing).
- **Real Metadata & Temporal Gaps Discovered:**
  1. **`1,029 / 1,125`** events have blank `announcement_date` in the enriched CSV (only `96` 2025 rows populate it).
  2. **`3` consecutive `REMOVAL → REMOVAL` ISIN pairs** (`ERIS`, `RELINFRA`, `SUNDRMFAST`) require checking whether an intervening addition occurred or was omitted.
  3. **`2` same-date `REVOCATION` pairs** on `2024-03-28` (`IREDA`, `VGUARD`) require paired human review.

---

## 2. Full Event Inventory
- **Event Types:** `REMOVAL`: `562` | `ADDITION`: `561` | `REVOCATION`: `2`
- **By Year:** `2017`: `124` | `2018`: `130` | `2019`: `130` | `2020`: `104` | `2021`: `100` | `2022`: `124` | `2023`: `77` | `2024`: `124` | `2025`: `96` | `2026`: `116`
- **Review Status:** `1,125 / 1,125` `PENDING_HUMAN_REVIEW` (`membership_verification = PENDING_REVIEW`)
- **Identity Verification:** `1,009` `VERIFIED_IDENTITY` | `116` `PASS_DIRECTION_STRICT`
- **Conflict Status:** `1,029` `NONE` | `96` `RESOLVED_FROM_SOURCE_MANIFEST`
- **Field Completeness:** `missing_isin = 0`, `missing_symbol = 0`, `missing_eff_date = 0`, **`missing_ann_date = 1,029`**, `ann_after_eff = 0`.

---

## 3. Evidence Coverage & 5-Level Verification Separation

| Verification Level | Count / `1,125` | Status |
| :--- | ---: | :--- |
| **A. Document exists on disk** | **`1,125 / 1,125`** | `714` exact filename + `411` SHA-256 content match (`0` missing) |
| **B. Document byte integrity verified (SHA-256)** | **`1,125 / 1,125`** | `0` hash mismatches |
| **C. Historical identity verified (`ISIN` / `symbol`)** | **`1,125 / 1,125`** | `1,009` `VERIFIED_IDENTITY` + `116` `PASS_DIRECTION_STRICT` |
| **D. Document content human-confirmed for event & date** | **`0 / 1,125`** | **Pending human inspection** |
| **E. Human review completed** | **`0 / 1,125`** | **`1,125` `PENDING_HUMAN_REVIEW`** |

---

## 4. AI Recommendations Audit (Read-Only SQLite Check)
- **Persisted DB records (`ai_evidence_recommendation`):** **`0` rows** (live workspace DB has zero persisted AI recommendations).
- **Strict Separation:** `0` AI recommendations have modified or approved any human decision (`membership_review_decision = 0`). *(Earlier Phase 11.8.12 report summarized a batch rule-based run as `1,123 SUPPORTED / 2 POTENTIAL_CONFLICT`, strictly `RULE_BASED_BASELINE`, not written to the live DB.)*

---

## 5. Temporal & Logical Anomalies
- **Exact duplicate `(isin, event_type, effective_date)`:** **`0`**
- **Same ISIN & effective date with different event type (`2` intentional revocation pairs):**
  - `INE202E01016` (`IREDA`, `2024-03-28`): `ADDITION` + `REVOCATION`
  - `INE951I01027` (`VGUARD`, `2024-03-28`): `REMOVAL` + `REVOCATION`
- **`3` Consecutive `REMOVAL → REMOVAL` sequences (flagged for primary-notice check, NOT assumed errors):**
  1. `ERIS` (`INE406M01024`): `REMOVAL` `2022-09-30` (`N500_202209_REM_02_ERIS`) → `REMOVAL` `2026-09-30` (`uev_e55b244d6b`)
  2. `RELINFRA` (`INE036A01016`): `REMOVAL` `2020-06-26` (`N500_202006_REM_17_RELINFRA`) → `REMOVAL` `2026-03-30` (`uev_8c53cb7156`)
  3. `SUNDRMFAST` (`INE387A01021`): `REMOVAL` `2025-03-28` (`ev2025_025`) → `REMOVAL` `2026-03-30` (`uev_954dbf73c4`)

---

## 6. Proposed P0–P3 Remediation Priority Framework

| Tier | Count | Criteria | Required Evidence / Suggested Action |
| :--- | ---: | :--- | :--- |
| **`P0`** | **`4`** | `REVOCATION` events + paired `2024-03-28` `IREDA` & `VGUARD` events | Review paired original + revocation PDF (`ind_prs19032024.pdf`) first. |
| **`P1`** | **`409`** | Rows with `SHA256_CONTENT_MATCH` (manifest ID instead of raw filename) or `conflict_status != NONE` | Confirm resolved PDF filename + backfill `announcement_date` during human review. |
| **`P2`** | **`588`** | Early archive years (`2017–2021`) with exact filename + SHA-256 match | Batch human content verification; check `ERIS`/`RELINFRA`/`SUNDRMFAST` continuity. |
| **`P3`** | **`124`** | `2022` events with exact filename + SHA-256 match & `conflict_status = NONE` | Standard batch human content verification. |
| **Total** | **`1,125`** | All events remain `PENDING_HUMAN_REVIEW` | Zero automated approvals. |

---

## 7. Sample of 20 Events

| Event ID | Year | Symbol | ISIN | Type | Effective | Disk Match | Conflict | Tier |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `N500_202403_REM_31_VGUARD` | 2024 | `VGUARD` | `INE951I01027` | `REMOVAL` | `2024-03-28` | `SHA256_CONTENT_MATCH` | `NONE` | **P0** |
| `N500_202403_ADD_15_IREDA` | 2024 | `IREDA` | `INE202E01016` | `ADDITION` | `2024-03-28` | `SHA256_CONTENT_MATCH` | `NONE` | **P0** |
| `N500_202403_REV_01_IREDA` | 2024 | `IREDA` | `INE202E01016` | `REVOCATION` | `2024-03-28` | `EXACT_FILENAME` | `NONE` | **P0** |
| `N500_202403_REV_02_VGUARD` | 2024 | `VGUARD` | `INE951I01027` | `REVOCATION` | `2024-03-28` | `EXACT_FILENAME` | `NONE` | **P0** |
| `N500_202303_REM_01_ABSLAMC` | 2023 | `ABSLAMC` | `INE404A01024` | `REMOVAL` | `2023-03-31` | `SHA256_CONTENT_MATCH` | `NONE` | **P1** |
| `N500_202303_REM_02_ALOKINDS` | 2023 | `ALOKINDS` | `INE270A01029` | `REMOVAL` | `2023-03-31` | `SHA256_CONTENT_MATCH` | `NONE` | **P1** |
| `N500_202303_REM_03_ASTRAZEN` | 2023 | `ASTRAZEN` | `INE203A01020` | `REMOVAL` | `2023-03-31` | `SHA256_CONTENT_MATCH` | `NONE` | **P1** |
| `N500_202303_REM_04_BHARATRAS` | 2023 | `BHARATRAS` | `INE838B01013` | `REMOVAL` | `2023-03-31` | `SHA256_CONTENT_MATCH` | `NONE` | **P1** |
| `N500_202303_REM_05_CAPLIPOINT` | 2023 | `CAPLIPOINT` | `INE475E01026` | `REMOVAL` | `2023-03-31` | `SHA256_CONTENT_MATCH` | `NONE` | **P1** |
| `N500_202303_REM_06_DHANI` | 2023 | `DHANI` | `INE274G01010` | `REMOVAL` | `2023-03-31` | `SHA256_CONTENT_MATCH` | `NONE` | **P1** |
| `N500_201701A1_REM_01_DISHMAN` | 2017 | `DISHMAN` | `INE353G01020` | `REMOVAL` | `2017-01-23` | `EXACT_FILENAME` | `NONE` | **P2** |
| `N500_201701A1_REM_02_MFSL` | 2017 | `MFSL` | `INE180A01020` | `REMOVAL` | `2017-01-23` | `EXACT_FILENAME` | `NONE` | **P2** |
| `N500_201701A1_REM_03_OCL` | 2017 | `OCL` | `INE290B01025` | `REMOVAL` | `2017-01-23` | `EXACT_FILENAME` | `NONE` | **P2** |
| `N500_201701A1_REM_04_SFCL` | 2017 | `SFCL` | `INE935O01010` | `REMOVAL` | `2017-01-23` | `EXACT_FILENAME` | `NONE` | **P2** |
| `N500_201701A1_ADD_01_ADVENZYMES` | 2017 | `ADVENZYMES` | `INE837H01012` | `ADDITION` | `2017-01-23` | `EXACT_FILENAME` | `NONE` | **P2** |
| `N500_202203_REM_01_ALEMBICLTD` | 2022 | `ALEMBICLTD` | `INE426A01027` | `REMOVAL` | `2022-03-31` | `EXACT_FILENAME` | `NONE` | **P3** |
| `N500_202203_REM_02_ASHOKA` | 2022 | `ASHOKA` | `INE442H01029` | `REMOVAL` | `2022-03-31` | `EXACT_FILENAME` | `NONE` | **P3** |
| `N500_202203_REM_03_BAJAJCON` | 2022 | `BAJAJCON` | `INE933K01021` | `REMOVAL` | `2022-03-31` | `EXACT_FILENAME` | `NONE` | **P3** |
| `N500_202203_REM_04_BHARATRAS` | 2022 | `BHARATRAS` | `INE838B01013` | `REMOVAL` | `2022-03-31` | `EXACT_FILENAME` | `NONE` | **P3** |
| `N500_202203_REM_05_CGCL` | 2022 | `CGCL` | `INE180C01026` | `REMOVAL` | `2022-03-31` | `EXACT_FILENAME` | `NONE` | **P3** |

All 20 sample events remain `PENDING_HUMAN_REVIEW` awaiting human content confirmation of the archived PDF (Level D & E).

---

## 8. Recommended Next Steps (NOT Executed)
1. Complete the **5 practice cases** in **Reviewer Enablement (Practice)**.
2. Review **`P0`** (`4` events: `IREDA` + `VGUARD` pairs) and the **`3` consecutive-removal anomalies** (`ERIS`, `RELINFRA`, `SUNDRMFAST`).
3. Execute the **`25`-event pilot** with JWT-authenticated human decisions and independent QA review.
4. Backfill missing `announcement_date` values (`1,029` rows) directly from archived primary PDFs during batch review.

**STOP:** Deep read-only audit complete. Zero existing files, records, or databases modified.
