# Phase 11.4.2.1 — 2024 Historical Evidence Anomaly Audit

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Independent audit of Phase 11.4.2 anomalies (`IREDA` duplicate addition, 5 `BE`-series additions, Legacy/CM-UDiFF schema compatibility, and cross-year archive hash integrity).  
**Approval Posture:** No membership approval statuses modified. All `122` extracted 2024 semi-annual events remain `PENDING_REVIEW` (`0` approved, `0` registry-accepted).

---

## 1. `IREDA` Duplicate Addition Investigation

### Classification: **`CONFIRMED_SEQUENCE`**

`IREDA` (`Indian Renewable Energy Development Agency Ltd.`, `INE202E01016`) appeared as a Nifty 500 **ADDITION** in both `ind_prs28022024.pdf` (Feb 28, 2024) and `ind_prs23082024.pdf` (Aug 23, 2024) because NSE Indices **formally revoked the March 28, 2024 inclusion prior to its effective date**.

### Primary Official Evidence (Archived & Independently Verified)
- **Addendum Press Release:** `ind_prs19032024.pdf`
- **Archive Path:** `data/raw/nifty_indices/evidence_archive/2024/ind_prs19032024.pdf`
- **Official URL:** https://www.niftyindices.com/Press_Release/ind_prs19032024.pdf
- **Publication Date:** `2024-03-19` (`Mumbai, March 19, 2024`)
- **Effective Date:** `2024-03-28` (`close of March 27, 2024`)
- **File Size:** `260,711` bytes
- **SHA-256:** `1bef44dabdf594b9390b15329de1d9f38a8ab96af2abea243e99311b6d61587e`

### Exact Text Verified from `ind_prs19032024.pdf` (Page 1)
> *"As IREDA breached one of the requirements of SEBI Portfolio Concentration Norms for Equity Exchange Traded Funds (ETFs) and Index Funds related to impact cost, the Committee has decided to revoke its earlier decision to include IREDA announced on February 28, 2024."*

| Sr. No. | Index | Security Name | Symbol | Official Remark |
| ---: | :--- | :--- | :--- | :--- |
| 1 | Nifty 500 | Indian Renewable Energy Dev. Agency Ltd. | `IREDA` | **Inclusion revoked** |
| 1 | Nifty 500 | V-Guard Industries Ltd. | `VGUARD` | **Exclusion revoked** |

### Chronological Sequence (No Invented Events)
1. **`2024-02-28` (`ind_prs28022024.pdf`):** `IREDA` announced for Nifty 500 inclusion; `VGUARD` announced for exclusion (both effective `2024-03-28`).
2. **`2024-03-19` (`ind_prs19032024.pdf`):** Prior to `2024-03-28`, both decisions were **revoked** due to SEBI impact-cost concentration norms (`IREDA` did **not** enter Nifty 500 in March 2024; `VGUARD` remained in Nifty 500).
3. **`2024-08-23` (`ind_prs23082024.pdf`):** `IREDA` announced for Nifty 500 inclusion in the September 2024 semi-annual review (effective `2024-09-30`).
4. **Bhavcopy Verification:** Across all four 2024 bhavcopies (`2024-03-27`, `2024-03-28`, `2024-09-27`, `2024-09-30`), `IREDA` equity traded continuously in `EQ` (`INE202E01016`, `10.1M–23.1M` shares/day). Note that `IREDA` also has debt/bond series (`N3`, `N6`, `N7` with `INE202E07...` ISINs) which were properly excluded from equity identity matching.

> **Research Governance Implication:** Semi-annual review PDFs alone are **insufficient** to reconstruct net historical Nifty 500 membership. Revocation/corrigendum addenda published between announcement and effective date (such as `ind_prs19032024.pdf`) **must** be acquired and linked alongside the parent semi-annual PDF before human approval. Neither the March `IREDA` inclusion nor the March `VGUARD` exclusion should be approved into `HistoricalUniverseRegistry` without explicitly recording their revocation by `ind_prs19032024.pdf`.

---

## 2. `BE`-Series Additions Audit

All five additions that traded in NSE's `BE` (Book Entry / Trade-for-Trade) series on their effective date were checked across all four 2024 bhavcopies:

| Symbol | Historical ISIN | Cycle (Action) | Mar 27, 2024 | Mar 28, 2024 | Sep 27, 2024 | Sep 30, 2024 | Observed Pattern |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `HSCL` | `INE019C01026` | `2024-03` (`ADDITION`) | `BE` | `BE` | `EQ` | `EQ` | Transitioned `BE → EQ` between Mar & Sep 2024 |
| `JAIBALAJI` | `INE091G01018` | `2024-03` (`ADDITION`) / `2024-09` (`REMOVAL`) | `BE` | `BE` | `EQ` | `EQ` | Transitioned `BE → EQ` between Mar & Sep 2024 |
| `SCHNEIDER` | `INE839M01018` | `2024-03` (`ADDITION`) | `BE` | `BE` | `EQ` | `EQ` | Transitioned `BE → EQ` between Mar & Sep 2024 |
| `GET&D` | `INE200A01026` | `2024-09` (`ADDITION`) | `BE` | `BE` | `BE` | `BE` | Remained `BE` across all 4 sampled dates |
| `PTCIL` | `INE596F01018` | `2024-09` (`ADDITION`) | `EQ` | `EQ` | `BE` | `BE` | Transitioned `EQ → BE` between Mar & Sep 2024 |

### Key Conclusions
1. **Identity verification ≠ trading series:** In every case the historical `ISIN` remained completely stable across both `BE` and `EQ` sessions.
2. **Temporary surveillance/settlement status:** `BE` (Trade-for-Trade) is an NSE settlement/surveillance mode applied temporarily to ordinary equity shares (`HSCL`, `JAIBALAJI`, `SCHNEIDER` moved back to `EQ`; `PTCIL` moved into `BE`).
3. **No silent exclusion:** Future historical OHLCV loaders and backtests must **not** filter strictly on `SERIES == 'EQ'` alone when joining Nifty 500 constituents, or they will silently drop genuine index constituents temporarily trading in `BE`.

---

## 3. Legacy vs. CM-UDiFF Schema Compatibility

Documented in full in `docs/PHASE_11_4_2_1_SCHEMA_COMPATIBILITY_REPORT.md`:
- All 11 required canonical fields (`isin`, `symbol`, `series`, `trade_date`, `open`, `high`, `low`, `close`, `prev_close`, `volume`, `turnover`) map cleanly 1-to-1 between **Legacy 13-column CSV** (March 2024) and **CM-UDiFF 34-column CSV** (September 2024).
- Status: **`COMPATIBLE_WITH_EXPLICIT_MAPPER`**.

---

## 4. Evidence Integrity Check (2024, 2025, 2026)

| Year | Files Verified Against Manifest | Result | Notes |
| :--- | ---: | :--- | :--- |
| **2024** (Phase 11.4.2) | `6 / 6` (2 PDFs + 4 Bhavcopy ZIPs) | **PASS** | `0` missing, `0` hash mismatches. Plus new addendum `ind_prs19032024.pdf` archived (`260,711` bytes, SHA-256 verified). |
| **2025** (Phase 11.4.1) | `6 / 6` (2 PDFs + 4 Bhavcopy ZIPs) | **PASS** | `0` missing, `0` hash mismatches. |
| **2026** (Phase 11.3.4–11.3.6) | `6 / 6` (2 PDFs + 4 Bhavcopy ZIPs) | **PASS** | All original files intact on disk with unchanged sizes and SHA-256 prefixes. |

---

## 5. Safety & Scope Confirmation

- No membership approval statuses were changed (`PENDING_REVIEW` preserved for all events).
- No original raw files were modified.
- No application code was changed (so backend pytest suite rerun is not required).
- No models were trained, no factor performance was calculated, no broker was connected, and 2023 acquisition / Phase 11.5 were **not** started.
