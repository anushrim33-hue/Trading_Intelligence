# PHASE 11 — B05 (2024) 54-EVENT ROW-LEVEL MEMBERSHIP CONTENT VERIFICATION

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, zero helper scripts created)*  
**Batch:** **`B05`** — **`54`** unique events (`27` `ADDITION`, `27` `REMOVAL`), effective **`2024-09-30`** (close of `2024-09-27`)  
**Review Status:** All **`54 / 54`** events remain **`PENDING_HUMAN_REVIEW`**

---

## 1. Executive Summary

All **`54`** unique `B05` events listed in `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md` were verified row-by-row against the official NSE Indices press release `ind_prs23082024.pdf` (pages `3–4`, section `c) Nifty 500`).

- **PDF content verification:** **`54 / 54`** exact matches (`27` `ADDITION`, `27` `REMOVAL`).
- **Independent ISIN identity verification:** The PDF does **not** print ISINs; all **`54 / 54`** ISINs matched uniquely in both official NSE `UDIFF` bhavcopies (`2024-09-27` and `2024-09-30`), including **`2` `BE`-series additions** (`GET&D`, `PTCIL`) and `IDEA` trading in both `EQ` and `BL` block-deal series on `2024-09-30`.
- **Classification totals:** **`V1 = 54`**, **`V2 = 0`**, **`V3 = 0`**, **`V4 = 0`**, **`V5 = 0`**.

---

## 2. Exact Batch Scope

- `54` unique event IDs (`27` `ADDITION` + `27` `REMOVAL`), effective `2024-09-30`.
- `0` `B01`, `0` `B02`, `0` `B03`, `0` `B04`, `0` `2025`, and `0` `P0` events included.

---

## 3. PDF Identity & SHA-256

| Field | Value |
| :--- | :--- |
| **Manifest Source ID** | `NSEI_PR_20240823_N500` |
| **Archived PDF Path** | `data/raw/nifty_indices/evidence_archive/2024/ind_prs23082024.pdf` |
| **File Size** | `788,856` bytes |
| **Total Pages** | `38` (Nifty 500 section spans **Pages `3–4`**) |
| **Disk SHA-256** | `efc8eab5d129eaa2219e10b57ab9a5c3ce2d0cd7b8c5ebd2c7b6bc244a38b2b8` |
| **Manifest SHA-256** | `efc8eab5d129eaa2219e10b57ab9a5c3ce2d0cd7b8c5ebd2c7b6bc244a38b2b8` (**MATCH**) |
| **Manifest File** | `data/manifests/phase_11_4_2_2024_evidence_manifest.json` |
| **Issuing Authority (p.1)** | Index Maintenance Sub-Committee (Equity), NSE Indices Limited |
| **Title (p.1)** | `PRESS RELEASE` — `Replacements in indices and revision in criteria` |

---

## 4. Publication & Effective Dates

- **Publication date (p.1):** `Mumbai, August 23, 2024` (`2024-08-23`).
- **Effective date text (p.1):** `"These changes shall become effective from September 30, 2024 (close of September 27, 2024)."`

---

## 5. Individual Event Verification Table (`54 / 54`)

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2024-09-27` / `2024-09-30`) | Ann. Date (DB / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `N500_202409_ADD_01_AADHARHFC` | `AADHARHFC` | Aadhar Housing Finance Ltd. | ADDITION | `2024-09-30` | p.3 | Sr. 1 | `INE883F01010` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_02_ABSLAMC` | `ABSLAMC` | Aditya Birla Sun Life AMC Ltd. | ADDITION | `2024-09-30` | p.3 | Sr. 2 | `INE404A01024` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_03_ANANTRAJ` | `ANANTRAJ` | Anant Raj Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 3 | `INE242C01024` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_04_BASF` | `BASF` | BASF India Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 4 | `INE373A01013` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_05_BHARTIHEXA` | `BHARTIHEXA` | Bharti Hexacom Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 5 | `INE343G01021` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_06_GRINFRA` | `GRINFRA` | G R Infraprojects Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 6 | `INE201P01022` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_07_GET&D` | `GET&D` | GE T&D India Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 7 | `INE200A01026` | `BE` / `BE` MATCH | BLANK / `2024-08-23` | **V1** | Exact PDF match; non-EQ series (BE/BE) |
| `N500_202409_ADD_08_GODIGIT` | `GODIGIT` | Go Digit General Insurance Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 8 | `INE03JT01014` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_09_GODREJAGRO` | `GODREJAGRO` | Godrej Agrovet Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 9 | `INE850D01014` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_10_IFCI` | `IFCI` | IFCI Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 10 | `INE039A01010` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_11_INDGN` | `INDGN` | Indegene Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 11 | `INE065X01017` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_12_IREDA` | `IREDA` | Indian Renewable Energy Development Agency Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 12 | `INE202E01016` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match *(valid subsequent cycle after March 2024 revocation)* |
| `N500_202409_ADD_13_INOXINDIA` | `INOXINDIA` | INOX India Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 13 | `INE616N01034` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_14_JPPOWER` | `JPPOWER` | Jaiprakash Power Ventures Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 14 | `INE351F01018` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_15_JKTYRE` | `JKTYRE` | JK Tyre & Industries Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 15 | `INE573A01042` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_16_JYOTICNC` | `JYOTICNC` | Jyoti CNC Automation Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 16 | `INE980O01024` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_17_KIRLOSBROS` | `KIRLOSBROS` | Kirloskar Brothers Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 17 | `INE732A01036` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_18_KIRLOSENG` | `KIRLOSENG` | Kirloskar Oil Eng Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 18 | `INE146L01010` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_19_NETWEB` | `NETWEB` | Netweb Technologies India Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 19 | `INE0NT901020` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_20_NEWGEN` | `NEWGEN` | Newgen Software Technologies Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 20 | `INE619B01017` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_21_PFIZER` | `PFIZER` | Pfizer Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 21 | `INE182A01018` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_22_PTCIL` | `PTCIL` | PTC Industries Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 22 | `INE596F01018` | `BE` / `BE` MATCH | BLANK / `2024-08-23` | **V1** | Exact PDF match; non-EQ series (BE/BE) |
| `N500_202409_ADD_23_SCI` | `SCI` | Shipping Corporation of India Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 23 | `INE109A01011` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_24_TBOTEK` | `TBOTEK` | TBO Tek Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 24 | `INE673O01025` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_25_TECHNOE` | `TECHNOE` | Techno Electric & Engineering Company Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 25 | `INE285K01026` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_26_DBREALTY` | `DBREALTY` | Valor Estate Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 26 | `INE879I01012` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_ADD_27_VINATIORGA` | `VINATIORGA` | Vinati Organics Ltd. | ADDITION | `2024-09-30` | p.4 | Sr. 27 | `INE410B01037` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_01_AETHER` | `AETHER` | Aether Industries Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 1 | `INE0BWX01014` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_02_ALLCARGO` | `ALLCARGO` | Allcargo Logistics Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 2 | `INE418H01029` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_03_ANURAS` | `ANURAS` | Anupam Rasayan India Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 3 | `INE930P01018` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_04_BORORENEW` | `BORORENEW` | Borosil Renewables Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 4 | `INE666D01022` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_05_CSBBANK` | `CSBBANK` | CSB Bank Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 5 | `INE679A01013` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_06_DCMSHRIRAM` | `DCMSHRIRAM` | DCM Shriram Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 6 | `INE499A01024` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_07_EPL` | `EPL` | EPL Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 7 | `INE255A01020` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_08_FDC` | `FDC` | FDC Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 8 | `INE258B01022` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_09_GLS` | `GLS` | Glenmark Life Sciences Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 9 | `INE03Q201024` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_10_GMMPFAUDLR` | `GMMPFAUDLR` | GMM Pfaudler Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 10 | `INE541A01023` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_11_HAPPYFORGE` | `HAPPYFORGE` | Happy Forgings Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 11 | `INE330T01021` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_12_INDIGOPNTS` | `INDIGOPNTS` | Indigo Paints Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 12 | `INE09VQ01012` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_13_JAIBALAJI` | `JAIBALAJI` | Jai Balaji Industries Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 13 | `INE091G01018` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_14_JKPAPER` | `JKPAPER` | JK Paper Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 14 | `INE789E01012` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_15_KRBL` | `KRBL` | KRBL Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 15 | `INE001B01026` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_16_LXCHEM` | `LXCHEM` | Laxmi Organic Industries Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 16 | `INE576O01020` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_17_MHRIL` | `MHRIL` | Mahindra Holidays & Resorts India Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 17 | `INE998I01010` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_18_MEDPLUS` | `MEDPLUS` | Medplus Health Services Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 18 | `INE804L01022` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_19_MTARTECH` | `MTARTECH` | MTAR Technologies Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 19 | `INE864I01014` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_20_PRINCEPIPE` | `PRINCEPIPE` | Prince Pipes and Fittings Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 20 | `INE689W01016` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_21_RBA` | `RBA` | Restaurant Brands Asia Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 21 | `INE07T201019` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_22_SAFARI` | `SAFARI` | Safari Industries (India) Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 22 | `INE429E01023` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_23_STLTECH` | `STLTECH` | Sterlite Technologies Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 23 | `INE089C01029` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_24_SUNTECK` | `SUNTECK` | Sunteck Realty Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 24 | `INE805D01034` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_25_TMB` | `TMB` | Tamilnad Mercantile Bank Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 25 | `INE668A01016` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_26_VAIBHAVGBL` | `VAIBHAVGBL` | Vaibhav Global Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 26 | `INE884A01027` | `EQ` / `EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact match |
| `N500_202409_REM_27_IDEA` | `IDEA` | Vodafone Idea Ltd. | REMOVAL | `2024-09-30` | p.3 | Sr. 27 | `INE669E01016` | `EQ` / `BL,EQ` MATCH | BLANK / `2024-08-23` | **V1** | Exact PDF match; also had `BL` block-deal row on `2024-09-30` |

---

## 6. Exact Page & Row References

- **Exclusions (`REMOVAL`, 27 rows):** **Page 3**, Sr. No. `1–27`.
- **Inclusions (`ADDITION`, 27 rows):** **Page 3** Sr. No. `1–2`; **Page 4** Sr. No. `3–27`.

---

## 7. ISIN Identity Evidence & Limitations

`ind_prs23082024.pdf` does **not** print ISINs. Identity was corroborated independently using official NSE `UDIFF` bhavcopies:
- Pre-effective: `data/raw/nse/identity_evidence/2024/BhavCopy_NSE_CM_0_0_0_20240927_F_0000.csv.zip` (`SHA-256: 62e1791bfbee9efa0e3960ce2a686e915e0bc8a0e0495bc51ee5a7e1f06f26c6`)
- Effective: `data/raw/nse/identity_evidence/2024/BhavCopy_NSE_CM_0_0_0_20240930_F_0000.csv.zip` (`SHA-256: 15f46efae1d939cdac21ea5597f0df1b5b9efff439ba0148ed91c7127e29f607`)
- Result: **`54 / 54`** matches (`51` `EQ`/`EQ` + `2` `BE`/`BE` additions `GET&D`, `PTCIL` + `1` `EQ`/`BL,EQ` removal `IDEA`; `0` missing or mismatched).

---

## 8. Announcement-Date Findings

- Inventory/DB `announcement_date` field: **`MISSING` (blank)** for all `54 / 54` events.
- Documentary PDF publication date (p.1): **`2024-08-23`**.
- **No database write was performed.**

---

## 9. Footnotes, Corrections & Superseding Documents

- Page 4 applicability note: `"The above replacements will also be applicable to Nifty500 Equal Weight, Nifty500 Multicap 50:25:25 and Nifty500 LargeMidSmall Equal-Cap Weighted indices."`
- No revocations or superseding notices archived for this cycle.

---

## 10. V1–V5 Classification Counts

| Classification | Count |
| :--- | ---: |
| `V1` — `CONTENT_SUPPORTS_EVENT` | **54** |
| `V2` — `CONTENT_CONTRADICTS_EVENT` | **0** |
| `V3` — `INSUFFICIENT_EVIDENCE` | **0** |
| `V4` — `CONFLICTING_PRIMARY_DOCUMENTS` | **0** |
| `V5` — `IDENTITY_MAPPING_UNVERIFIED` | **0** |
| **Total** | **54** |

---

## 11. Exceptions & Notable Observations

No `V2–V5` exceptions. Reviewer awareness notes:
1. `N500_202409_ADD_07_GET&D` and `N500_202409_ADD_22_PTCIL`: **`BE` series** on both `2024-09-27` and `2024-09-30` (identity verified; series nuance preserved).
2. `N500_202409_REM_27_IDEA`: Traded in `EQ` plus a separate `BL` (block-deal) row on `2024-09-30` under the same ISIN `INE669E01016`.
3. `N500_202409_ADD_12_IREDA`: Re-announced inclusion in September 2024 after the March 2024 inclusion was revoked by `ind_prs19032024.pdf` (consistent chronological sequence).

---

## 12. Human-Review Status Confirmation

All **`54 / 54`** events remain **`PENDING_HUMAN_REVIEW`**.

---

## 13. Explicit Read-Only Safety Statement

Zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, and zero helper scripts were created or executed.
