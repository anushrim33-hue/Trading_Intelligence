# Phase 11.4.2 — 2024 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Generated (UTC):** `2026-12-28T06:04:54.500369+00:00`  
**Budget:** ₹0 (official public sources only)  
**Scope:** Both 2024 semi-annual Nifty 500 reconstitution review cycles (March 2024 & September 2024)  
**Review & Safety Posture:** All extracted events remain strictly `PENDING_REVIEW`. Zero auto-approvals. Zero entries accepted into `HistoricalUniverseRegistry`. Existing 2025 and 2026 evidence archives are untouched.

---

## 1. Executive Summary

| Metric | March 2024 Cycle | September 2024 Cycle | 2024 Total |
| :--- | ---: | ---: | ---: |
| Official Press Release PDFs Acquired | 1 | 1 | **2** |
| Official NSE Bhavcopy ZIPs Acquired | 2 (Legacy CSV) | 2 (CM-UDiFF) | **4** |
| Exclusions (`REMOVAL`) | 34 | 27 | **61** |
| Inclusions (`ADDITION`) | 34 | 27 | **61** |
| Total Events Extracted | 68 | 54 | **122** |
| `VERIFIED_IDENTITY` | 68 | 54 | **122** |
| `CONFLICTING_IDENTITY` | 0 | 0 | **0** |
| `NOT_FOUND_IN_BHAVCOPY` | 0 | 0 | **0** |
| `UNRESOLVED` | 0 | 0 | **0** |
| `PENDING_REVIEW` | 68 | 54 | **122** |
| Human-Approved (`VERIFIED`) | 0 | 0 | **0** |
| Registry-Accepted | 0 | 0 | **0** |
| Hash Overlap with 2025 / 2026 Archives | — | — | **0** |

---

## 2. Official Press Release PDFs (Immutable Archive)

Archived under `data/raw/nifty_indices/evidence_archive/2024/`:

| Source ID | Filename | Publication Date | Close-of Date | Effective Date | Size (bytes) | SHA-256 | Official URL |
| :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| `NSEI_PR_20240228_N500` | `ind_prs28022024.pdf` | `2024-02-28` | `2024-03-27` | `2024-03-28` | `637,067` | `5c70d043edde682a31fc5fa043a3b829a380fc9896de904bcb76d64b8319f698` | https://www.niftyindices.com/Press_Release/ind_prs28022024.pdf |
| `NSEI_PR_20240823_N500` | `ind_prs23082024.pdf` | `2024-08-23` | `2024-09-27` | `2024-09-30` | `788,856` | `efc8eab5d129eaa2219e10b57ab9a5c3ce2d0cd7b8c5ebd2c7b6bc244a38b2b8` | https://www.niftyindices.com/Press_Release/ind_prs23082024.pdf |

- **Format limitation:** Both official PDFs publish **Company Name + Symbol only** (no `ISIN`). Historical `ISIN` resolution requires pairing with exact date-matched official NSE equity bhavcopies.

---

## 3. Official NSE Historical Equity Bhavcopies & Schema Transition

Archived under `data/raw/nse/identity_evidence/2024/`:

2024 spans NSE's **July 8, 2024** transition from the legacy equity bhavcopy CSV format to CM-UDiFF. Both schemas were parsed explicitly without assuming CM-UDiFF applies to March 2024:

| Trading Date | Format | Report Name | Filename | Archive Member | Rows | Equity-like Rows | Duplicate `(ISIN, series)` | Size (bytes) | SHA-256 |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `2024-03-27` | `LEGACY` | `CM - Bhavcopy(csv)` | `cm27MAR2024bhav.csv.zip` | `cm27MAR2024bhav.csv` | `2,729` | `2,436` | `0` | `103,064` | `6ed4d4efc36e53926d0756b2aefbfd4e3e08d1174af4ad83793d6bc099b615a5` |
| `2024-03-28` | `LEGACY` | `CM - Bhavcopy(csv)` | `cm28MAR2024bhav.csv.zip` | `cm28MAR2024bhav.csv` | `2,716` | `2,427` | `0` | `102,751` | `101c4c421ebe560f48019d6e3cb5a09ae29937e6ebfd81b9a85ab66b10231ee6` |
| `2024-09-27` | `UDIFF` | `CM-UDiFF Common Bhavcopy Final (zip)` | `BhavCopy_NSE_CM_0_0_0_20240927_F_0000.csv.zip` | `BhavCopy_NSE_CM_0_0_0_20240927_F_0000.csv` | `2,899` | `2,610` | `0` | `170,616` | `62e1791bfbee9efa0e3960ce2a686e915e0bc8a0e0495bc51ee5a7e1f06f26c6` |
| `2024-09-30` | `UDIFF` | `CM-UDiFF Common Bhavcopy Final (zip)` | `BhavCopy_NSE_CM_0_0_0_20240930_F_0000.csv.zip` | `BhavCopy_NSE_CM_0_0_0_20240930_F_0000.csv` | `2,900` | `2,632` | `0` | `170,547` | `15f46efae1d939cdac21ea5597f0df1b5b9efff439ba0148ed91c7127e29f607` |

### Key Schema Differences Observed
- **`LEGACY` (`2024-03-27`, `2024-03-28`):** 13 named columns (+ trailing empty column): `SYMBOL`, `SERIES`, `OPEN`, `HIGH`, `LOW`, `CLOSE`, `LAST`, `PREVCLOSE`, `TOTTRDQTY`, `TOTTRDVAL`, `TIMESTAMP` (`DD-MMM-YYYY`), `TOTALTRADES`, `ISIN`.
- **`UDIFF` (`2024-09-27`, `2024-09-30`):** 34 columns: `TradDt` (`YYYY-MM-DD`), `BizDt`, `Sgmt`, `Src`, `FinInstrmTp`, `FinInstrmId`, `ISIN`, `TckrSymb`, `SctySrs`, ..., `OpnPric`, `HghPric`, `LwPric`, `ClsPric`, ..., `TtlTradgVol`, `TtlTrfVal`, `TtlNbOfTxsExctd`, etc.

Note on September 2024 pre-effective date: September 28–29, 2024 fell on a weekend (Saturday–Sunday), so the previous trading session was **Friday, September 27, 2024**, matching the PDF's explicit `"close of September 27, 2024"`.

---

## 4. Direction-Strict Identity Verification & Notable Findings

- **REMOVAL events (61):** verified against the pre-effective-date bhavcopy (`2024-03-27` for Mar 2024; `2024-09-27` for Sep 2024).
- **ADDITION events (61):** verified against the effective-date bhavcopy (`2024-03-28` for Mar 2024; `2024-09-30` for Sep 2024).
- **Result:** `122 / 122` (`100%`) resolved uniquely to `VERIFIED_IDENTITY`. Zero guessed ISINs. Zero duplicate `(ISIN, series)` conflicts.

### Non-`EQ` (`BE` Series) Additions Flagged (5 events)
The following five additions traded in the `BE` (Trade-for-Trade / Book Entry) series on their effective date and were accurately recorded as `BE` rather than assumed `EQ`:
1. `2024-03` ADDITION: `HSCL` (`INE019C01026`, `BE`) on `2024-03-28`
2. `2024-03` ADDITION: `JAIBALAJI` (`INE091G01018`, `BE`) on `2024-03-28`
3. `2024-03` ADDITION: `SCHNEIDER` (`INE839M01018`, `BE`) on `2024-03-28`
4. `2024-09` ADDITION: `GET&D` (`INE200A01026`, `BE`) on `2024-09-30`
5. `2024-09` ADDITION: `PTCIL` (`INE596F01018`, `BE`) on `2024-09-30`

### Intra-2024 Cross-Cycle Observations & Flagged Anomaly
- **Excluded Mar 2024 → Re-included Sep 2024:** `GRINFRA` (`INE201P01022`), `PFIZER` (`INE182A01018`), `VINATIORGA` (`INE410B01037`).
- **Included Mar 2024 → Excluded Sep 2024:** `HAPPYFORGE` (`INE330T01021`), `JAIBALAJI` (`INE091G01018`), `TMB` (`INE668A01016`).
- **Anomaly flagged for human review — `IREDA` (`INE202E01016`):** Appears as an **ADDITION** in **both** `ind_prs28022024.pdf` (Mar 2024) and `ind_prs23082024.pdf` (Sep 2024). Recorded verbatim with a review flag; **no interim exclusion event was invented**.

---

## 5. Aggregate Historical Coverage (2024–2026)

Updated in `docs/PHASE_11_4_COVERAGE_GAP_MATRIX.csv`:

| Year | Semi-Annual Cycles Acquired | Events Extracted | Identities Verified | Pending Human Review | Human-Approved | Registry-Accepted | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 2017–2023 | 0 / 14 | 0 | 0 | 0 | 0 | 0 | `MISSING` |
| **2024** | **2 / 2** | **122** | **122** | **122** | **0** | **0** | `IDENTITY_ONLY_PENDING_REVIEW` |
| **2025** | **2 / 2** | **96** | **96** | **96** | **0** | **0** | `IDENTITY_ONLY_PENDING_REVIEW` |
| **2026** | **2 / 2** | **116** | **116** | **116** | **0** | **0** | `IDENTITY_ONLY_PENDING_REVIEW` |
| **Total (2024–2026)** | **6 / 6** | **334** | **334** | **334** | **0** | **0** | Identity evidence only; human review pending |

> **Important:** Identity verification (`VERIFIED_IDENTITY`) proves that the historical symbol mapped unambiguously to an official NSE `ISIN` on the relevant trading date. It does **not** constitute human-approved historical membership or registry acceptance. Ad-hoc interim replacements and an anchor constituent snapshot remain uncovered.

---

## 6. Generated Artifacts & Safety Confirmation

- `docs/PHASE_11_4_2_2024_ACQUISITION_REPORT.md` (this report)
- `docs/PHASE_11_4_2_2024_IDENTITY_RECONCILIATION.csv` (122-row event-level reconciliation table)
- `docs/PHASE_11_4_2_2024_EVIDENCE_MANIFEST.json` & `data/manifests/phase_11_4_2_2024_evidence_manifest.json` (machine-readable ledger with SHA-256 checksums)
- `docs/PHASE_11_4_COVERAGE_GAP_MATRIX.csv` (updated for 2024 and 2025)

**Safety checks:** No existing 2025 or 2026 files modified (`0` hash overlaps), no missing records fabricated, `0` events auto-approved, no models trained, no factor performance calculated, no live broker connected, Phase 11.5 not started.
