# PHASE 11 — B04 (2024) 66-EVENT ROW-LEVEL MEMBERSHIP CONTENT VERIFICATION

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, zero helper scripts created)*  
**Batch:** **`B04`** — **`66`** unique events (`33` `ADDITION`, `33` `REMOVAL`), effective **`2024-03-28`** (close of `2024-03-27`)  
**Review Status:** All **`66 / 66`** events remain **`PENDING_HUMAN_REVIEW`**

---

## 1. Executive Summary

All **`66`** unique non-`P0` `B04` events listed in `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md` were verified row-by-row against the official NSE Indices press release `ind_prs28022024.pdf` (pages `2–4`, section `3) Nifty 500`, which contains `68` total rows: the `66` `B04` events plus the `2` excluded `P0` original rows `IREDA` and `VGUARD`).

- **PDF content verification:** **`66 / 66`** exact matches (`33` `ADDITION`, `33` `REMOVAL`).
- **Independent ISIN identity verification:** The PDF does **not** print ISINs; all **`66 / 66`** ISINs matched uniquely in both official NSE `LEGACY` bhavcopies (`2024-03-27` and `2024-03-28`), including **`3` `BE`-series additions** (`HSCL`, `JAIBALAJI`, `SCHNEIDER`).
- **Classification totals:** **`V1 = 66`**, **`V2 = 0`**, **`V3 = 0`**, **`V4 = 0`**, **`V5 = 0`**.

---

## 2. Exact Batch Scope

- `66` unique event IDs (`33` `ADDITION` + `33` `REMOVAL`), effective `2024-03-28`.
- **Excluded `P0` events (audited separately in `docs/PHASE_11_P0_REVOCATION_CONTENT_AUDIT.md`):**
  - `IREDA` (`ADDITION`, PDF p.3 Sr. No. 15) and its subsequent `REVOCATION` (`ind_prs19032024.pdf`).
  - `VGUARD` (`REMOVAL`, PDF p.3 Sr. No. 31) and its subsequent `REVOCATION` (`ind_prs19032024.pdf`).
- `0` `B01`, `0` `B02`, `0` `B03`, and `0` `2025` events included.

---

## 3. PDF Identity & SHA-256

| Field | Value |
| :--- | :--- |
| **Manifest Source ID** | `NSEI_PR_20240228_N500` |
| **Archived PDF Path** | `data/raw/nifty_indices/evidence_archive/2024/ind_prs28022024.pdf` |
| **File Size** | `637,067` bytes |
| **Total Pages** | `37` (Nifty 500 section spans **Pages `2–4`**) |
| **Disk SHA-256** | `5c70d043edde682a31fc5fa043a3b829a380fc9896de904bcb76d64b8319f698` |
| **Manifest SHA-256** | `5c70d043edde682a31fc5fa043a3b829a380fc9896de904bcb76d64b8319f698` (**MATCH**) |
| **Manifest File** | `data/manifests/phase_11_4_2_2024_evidence_manifest.json` |
| **Issuing Authority (p.1)** | Index Maintenance Sub-Committee (Equity), NSE Indices Limited |
| **Title (p.1)** | `PRESS RELEASE` — `Replacements in indices` |

---

## 4. Publication & Effective Dates

- **Publication date (p.1):** `Mumbai, February 28, 2024` (`2024-02-28`).
- **Effective date text (p.1):** `"These changes shall become effective from March 28, 2024 (close of March 27, 2024)."`

---

## 5. Individual Event Verification Table (`66 / 66`)

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2024-03-27` / `2024-03-28`) | Ann. Date (DB / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `N500_202403_ADD_01_ACE` | `ACE` | Action Construction Equipment Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 1 | `INE731H01025` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_02_ANANDRATHI` | `ANANDRATHI` | Anand Rathi Wealth Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 2 | `INE463V01026` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_03_ASTRAZEN` | `ASTRAZEN` | AstraZenca Pharma India Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 3 | `INE203A01020` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match; source PDF typo (AstraZenca) |
| `N500_202403_ADD_04_CAPLIPOINT` | `CAPLIPOINT` | Caplin Point Laboratories Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 4 | `INE475E01026` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_05_CELLO` | `CELLO` | Cello World Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 5 | `INE0LMW01024` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_06_CHENNPETRO` | `CHENNPETRO` | Chennai Petroleum Corporation Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 6 | `INE178A01016` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_07_DOMS` | `DOMS` | DOMS Industries Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 7 | `INE321T01012` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_08_ELECON` | `ELECON` | Elecon Engineering Co. Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 8 | `INE205B01023` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_09_GRSE` | `GRSE` | Garden Reach Shipbuilders & Engineers Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 9 | `INE382Z01011` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_10_GMDCLTD` | `GMDCLTD` | Gujarat Mineral Development Corporation Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 10 | `INE131A01031` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_11_HAPPYFORGE` | `HAPPYFORGE` | Happy Forgings Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 11 | `INE330T01021` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_12_HBLPOWER` | `HBLPOWER` | HBL Power Systems Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 12 | `INE292B01021` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_13_HSCL` | `HSCL` | Himadri Speciality Chemical Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 13 | `INE019C01026` | `BE` / `BE` MATCH | BLANK / `2024-02-28` | **V1** | Exact PDF match; non-EQ series (BE/BE) |
| `N500_202403_ADD_14_HONASA` | `HONASA` | Honasa Consumer Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 14 | `INE0J5401028` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_16_INOXWIND` | `INOXWIND` | Inox Wind Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 16 | `INE066P01011` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_17_JAIBALAJI` | `JAIBALAJI` | Jai Balaji Industries Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 17 | `INE091G01018` | `BE` / `BE` MATCH | BLANK / `2024-02-28` | **V1** | Exact PDF match; non-EQ series (BE/BE) |
| `N500_202403_ADD_18_J&KBANK` | `J&KBANK` | Jammu & Kashmir Bank Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 18 | `INE168A01041` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_19_JIOFIN` | `JIOFIN` | Jio Financial Services Ltd. | ADDITION | `2024-03-28` | p.3 | Sr. 19 | `INE758E01017` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_20_JSWINFRA` | `JSWINFRA` | JSW Infrastructure Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 20 | `INE880J01026` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_21_JWL` | `JWL` | Jupiter Wagons Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 21 | `INE209L01016` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_22_LLOYDSME` | `LLOYDSME` | Lloyds Metals And Energy Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 22 | `INE281B01032` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_23_MAHSEAMLES` | `MAHSEAMLES` | Maharashtra Seamless Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 23 | `INE271B01025` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_24_NUVAMA` | `NUVAMA` | Nuvama Wealth Management Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 24 | `INE531F01015` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_25_RRKABEL` | `RRKABEL` | R R Kabel Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 25 | `INE777K01022` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_26_RAILTEL` | `RAILTEL` | Railtel Corporation Of India Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 26 | `INE0DD101019` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_27_RKFORGE` | `RKFORGE` | Ramkrishna Forgings Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 27 | `INE399G01023` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_28_SBFC` | `SBFC` | SBFC Finance Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 28 | `INE423Y01016` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_29_SCHNEIDER` | `SCHNEIDER` | Schneider Electric Infrastructure Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 29 | `INE839M01018` | `BE` / `BE` MATCH | BLANK / `2024-02-28` | **V1** | Exact PDF match; non-EQ series (BE/BE) |
| `N500_202403_ADD_30_SIGNATURE` | `SIGNATURE` | Signatureglobal (India) Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 30 | `INE903U01023` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_31_TMB` | `TMB` | Tamilnad Mercantile Bank Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 31 | `INE668A01016` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_32_TATATECH` | `TATATECH` | Tata Technologies Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 32 | `INE142M01025` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_33_TITAGARH` | `TITAGARH` | Titagarh Rail Systems Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 33 | `INE615H01020` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_ADD_34_TVSSCS` | `TVSSCS` | TVS Supply Chain Solutions Ltd. | ADDITION | `2024-03-28` | p.4 | Sr. 34 | `INE395N01027` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_01_AARTIDRUGS` | `AARTIDRUGS` | Aarti Drugs Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 1 | `INE767A01016` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_02_BCG` | `BCG` | Brightcom Group Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 2 | `INE425B01027` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_03_DELTACORP` | `DELTACORP` | Delta Corp Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 3 | `INE124G01033` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_04_EPIGRAL` | `EPIGRAL` | Epigral Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 4 | `INE071N01016` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_05_GRINFRA` | `GRINFRA` | G R Infraprojects Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 5 | `INE201P01022` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_06_GALAXYSURF` | `GALAXYSURF` | Galaxy Surfactants Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 6 | `INE600K01018` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_07_GOCOLORS` | `GOCOLORS` | Go Fashion (India) Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 7 | `INE0BJS01011` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_08_GUJALKALI` | `GUJALKALI` | Gujarat Alkalies & Chemicals Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 8 | `INE186A01019` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_09_HLEGLAS` | `HLEGLAS` | HLE Glascoat Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 9 | `INE461D01028` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_10_INFIBEAM` | `INFIBEAM` | Infibeam Avenues Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 10 | `INE483S01020` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_11_INGERRAND` | `INGERRAND` | Ingersoll Rand (India) Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 11 | `INE177A01018` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_12_JAMNAAUTO` | `JAMNAAUTO` | Jamna Auto Industries Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 12 | `INE039C01032` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_13_LAXMIMACH` | `LAXMIMACH` | Lakshmi Machine Works Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 13 | `INE269B01029` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_14_LUXIND` | `LUXIND` | Lux Industries Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 14 | `INE150G01020` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_15_NAZARA` | `NAZARA` | Nazara Technologies Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 15 | `INE418L01021` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_16_ORIENTELEC` | `ORIENTELEC` | Orient Electric Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 16 | `INE142Z01019` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_17_PFIZER` | `PFIZER` | Pfizer Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 17 | `INE182A01018` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_18_POLYPLEX` | `POLYPLEX` | Polyplex Corporation Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 18 | `INE633B01018` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_19_PGHL` | `PGHL` | Procter & Gamble Health Ltd. | REMOVAL | `2024-03-28` | p.2 | Sr. 19 | `INE199A01012` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_20_RAIN` | `RAIN` | Rain Industries Ltd | REMOVAL | `2024-03-28` | p.2 | Sr. 20 | `INE855B01025` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_21_RALLIS` | `RALLIS` | Rallis India Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 21 | `INE613A01020` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_22_RELAXO` | `RELAXO` | Relaxo Footwears Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 22 | `INE131B01039` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_23_ROSSARI` | `ROSSARI` | Rossari Biotech Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 23 | `INE02A801020` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_24_SHARDACROP` | `SHARDACROP` | Sharda Cropchem Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 24 | `INE221J01015` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_25_SFL` | `SFL` | Sheela Foam Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 25 | `INE916U01025` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_26_SHOPERSTOP` | `SHOPERSTOP` | Shoppers Stop Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 26 | `INE498B01024` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_27_SUPRAJIT` | `SUPRAJIT` | Suprajit Engineering Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 27 | `INE399C01030` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_28_SYMPHONY` | `SYMPHONY` | Symphony Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 28 | `INE225D01027` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_29_TEAMLEASE` | `TEAMLEASE` | Teamlease Services Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 29 | `INE985S01024` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_30_TTKPRESTIG` | `TTKPRESTIG` | TTK Prestige Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 30 | `INE690A01028` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_32_VINATIORGA` | `VINATIORGA` | Vinati Organics Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 32 | `INE410B01037` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_33_VMART` | `VMART` | V-Mart Retail Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 33 | `INE665J01013` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |
| `N500_202403_REM_34_ZYDUSWELL` | `ZYDUSWELL` | Zydus Wellness Ltd. | REMOVAL | `2024-03-28` | p.3 | Sr. 34 | `INE768C01010` | `EQ` / `EQ` MATCH | BLANK / `2024-02-28` | **V1** | Exact match |

---

## 6. Exact Page & Row References

- **Exclusions (`REMOVAL`, 33 in B04; 34 in PDF):** **Page 2** Sr. No. `1–20`; **Page 3** Sr. No. `21–30`, `32–34` *(Sr. No. `31` `VGUARD` excluded as `P0`)*.
- **Inclusions (`ADDITION`, 33 in B04; 34 in PDF):** **Page 3** Sr. No. `1–14`, `16–19` *(Sr. No. `15` `IREDA` excluded as `P0`)*; **Page 4** Sr. No. `20–34`.

---

## 7. ISIN Identity Evidence & Limitations

`ind_prs28022024.pdf` does **not** print ISINs. Identity was corroborated independently using official NSE `LEGACY` bhavcopies:
- Pre-effective: `data/raw/nse/identity_evidence/2024/cm27MAR2024bhav.csv.zip` (`SHA-256: 6ed4d4efc36e53926d0756b2aefbfd4e3e08d1174af4ad83793d6bc099b615a5`)
- Effective: `data/raw/nse/identity_evidence/2024/cm28MAR2024bhav.csv.zip` (`SHA-256: 101c4c421ebe560f48019d6e3cb5a09ae29937e6ebfd81b9a85ab66b10231ee6`)
- Result: **`66 / 66`** matches (`63` `EQ`/`EQ` + `3` `BE`/`BE`: `HSCL`, `JAIBALAJI`, `SCHNEIDER`; `0` missing or mismatched).

---

## 8. Announcement-Date Findings

- Inventory/DB `announcement_date` field: **`MISSING` (blank)** for all `66 / 66` events.
- Documentary PDF publication date (p.1): **`2024-02-28`**.
- **No database write was performed.**

---

## 9. Footnotes, Corrections & Superseding Documents

- Page 4 applicability note: `"The above replacements will also be applicable to Nifty500 Multicap 50:25:25 index."`
- **Superseding notice for the 2 excluded `P0` rows only:** `ind_prs19032024.pdf` (published `2024-03-19`, SHA-256 `1bef44dabdf594b9390b15329de1d9f38a8ab96af2abea243e99311b6d61587e`) revoked `IREDA` inclusion (p.3 Sr. 15) and `VGUARD` exclusion (p.3 Sr. 31). Neither affects the `66` `B04` events audited here.

---

## 10. V1–V5 Classification Counts

| Classification | Count |
| :--- | ---: |
| `V1` — `CONTENT_SUPPORTS_EVENT` | **66** |
| `V2` — `CONTENT_CONTRADICTS_EVENT` | **0** |
| `V3` — `INSUFFICIENT_EVIDENCE` | **0** |
| `V4` — `CONFLICTING_PRIMARY_DOCUMENTS` | **0** |
| `V5` — `IDENTITY_MAPPING_UNVERIFIED` | **0** |
| **Total** | **66** |

---

## 11. Exceptions & Notable Observations

No `V2–V5` exceptions. Four non-contradictory observations for reviewer awareness:
1. `N500_202403_ADD_03_ASTRAZEN`: Source PDF typo `AstraZenca Pharma India Ltd.` (p.3 Sr. 3).
2. `N500_202403_ADD_13_HSCL`, `N500_202403_ADD_17_JAIBALAJI`, `N500_202403_ADD_29_SCHNEIDER`: All three traded in the **`BE` (trade-for-trade) series** on both `2024-03-27` and `2024-03-28`. Identity is verified (`ISIN` matches), and the PDF lists them as Nifty 500 inclusions; series eligibility nuance is flagged for human reviewers.

---

## 12. Human-Review Status Confirmation

All **`66 / 66`** events remain **`PENDING_HUMAN_REVIEW`**.

---

## 13. Explicit Read-Only Safety Statement

Zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, and zero helper scripts were created or executed.
