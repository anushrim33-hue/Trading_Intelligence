# PHASE 11 — B01 (2023) 40-EVENT ROW-LEVEL MEMBERSHIP CONTENT VERIFICATION

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, zero helper scripts created)*  
**Batch:** **`B01`** — **`40`** unique events (`20` `ADDITION`, `20` `REMOVAL`), effective **`2023-03-31`** (close of `2023-03-29`)  
**Review Status:** All **`40 / 40`** events remain **`PENDING_HUMAN_REVIEW`**

---

## 1. Executive Summary

Every one of the **`40`** unique `B01` events listed in `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md` was verified row-by-row against the actual text of the official NSE Indices press release `ind_prs17022023_1.pdf` (pages `1–3`, section `2) Nifty 500`).

- **Exact scope:** `40` unique event IDs (`20` `ADDITION` + `20` `REMOVAL`), all effective `2023-03-31`. **`0`** `P0` events and **`0`** `2025` events included.
- **PDF content verification:** **`40 / 40`** exact matches on index (`Nifty 500`), direction (`ADDITION` vs `REMOVAL`), symbol, company name, publication date (`2023-02-17`), and effective date (`2023-03-31`, close of `2023-03-29`).
- **Independent ISIN identity verification:** The PDF does **not** print 12-character ISINs. All **`40 / 40`** ISINs were independently corroborated as **`EQ`-series** matches on **both** official NSE historical bhavcopies (`2023-03-29` and `2023-03-31`), with **`0`** missing or mismatched records.
- **Classification totals:** **`V1 = 40`**, **`V2 = 0`**, **`V3 = 0`**, **`V4 = 0`**, **`V5 = 0`**.
- **Human decisions / DB state:** **`0`** human decisions made; `tis_workspace.sqlite` tables `membership_review_event_state` (`0`), `membership_review_decision` (`0`), and `membership_review_audit` (`0`) are untouched.

---

## 2. PDF Identity & SHA-256

| Field | Value |
| :--- | :--- |
| **Manifest Source ID** | `NSEI_PR_20230217_N500` |
| **Archived PDF Path** | `data/raw/nifty_indices/evidence_archive/2023/ind_prs17022023_1.pdf` |
| **File Size** | `546,885` bytes |
| **Total Pages** | `30` (Nifty 500 section spans **Pages `1–3`**) |
| **Disk SHA-256** | `fc55cd8916629df82b94a31e03c050b096bcbf98bcd1fb6e700c3223e93b8cbe` |
| **Manifest SHA-256** | `fc55cd8916629df82b94a31e03c050b096bcbf98bcd1fb6e700c3223e93b8cbe` (**MATCH**) |
| **Issuing Authority (p.1)** | Index Maintenance Sub-Committee (Equity), NSE Indices Limited |
| **Document Title (p.1)** | `PRESS RELEASE` — `Replacements in indices` |
| **Publication Date (p.1)** | `Mumbai, February 17, 2023` (`2023-02-17`) |
| **Effective Date Text (p.1)** | `"These changes shall become effective from March 31, 2023 (close of March 29, 2023)."` |
| **Original Source URL** | `https://www.niftyindices.com/Press_Release/ind_prs17022023_1.pdf` |
| **Manifest File** | `data/manifests/phase_11_4_3_2023_evidence_manifest.json` |

### Independent Official NSE Bhavcopy Evidence Used for ISIN Corroboration

| Role | Trading Date | Archived File | Disk SHA-256 | Manifest Match |
| :--- | :--- | :--- | :--- | :--- |
| Pre-effective | `2023-03-29` | `data/raw/nse/identity_evidence/2023/cm29MAR2023bhav.csv.zip` | `69af4bdac3c3fcaedc9387969b60ff2bcc9a2a80d64e8a604ea4bcac92471cae` | **MATCH** |
| Effective | `2023-03-31` | `data/raw/nse/identity_evidence/2023/cm31MAR2023bhav.csv.zip` | `adfaa4e4804d205e786f71fb6871f85d8031053778b639722418d08209b125d9` | **MATCH** |

---

## 3. Event-by-Event Verification Table (`40 / 40`)

All rows are under Section `A. Replacements on account of semi-annual review of broad market indices: 2) Nifty 500`.

### 3A. Additions (`20` events — *"The following companies are being included:"*)

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2023-03-29` / `2023-03-31`) | Ann. Date (DB / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `N500_202303_ADD_01_AARTIIND` | `AARTIIND` | Aarti Industries Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 1 | `INE769A01020` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_02_ADANIPOWER` | `ADANIPOWER` | Adani Power Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 2 | `INE814H01011` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_03_APARINDS` | `APARINDS` | Apar Industries Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 3 | `INE372A01015` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_04_ACI` | `ACI` | Archean Chemical Industries Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 4 | `INE128X01021` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_05_BIKAJI` | `BIKAJI` | Bikaji Foods International Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 5 | `INE00E101023` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_06_BLS` | `BLS` | BLS International Services Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 6 | `INE153T01027` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_07_CRAFTSMAN` | `CRAFTSMAN` | Craftsman Automation Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 7 | `INE00LO01017` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_08_DATAPATTNS` | `DATAPATTNS` | Data Patterns (India) Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 8 | `INE0IX101010` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_09_FIVESTAR` | `FIVESTAR` | Five-Star Business Finance Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 9 | `INE128S01021` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_10_MEDANTA` | `MEDANTA` | Global Health Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 10 | `INE474Q01031` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_11_INGERRAND` | `INGERRAND` | Ingersoll Rand (India) Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 11 | `INE177A01018` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_12_JINDWORLD` | `JINDWORLD` | Jindal Worldwide Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 12 | `INE247D01039` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_13_KENNAMET` | `KENNAMET` | Kennametal India Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 13 | `INE717A01029` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_14_RUSTOMJEE` | `RUSTOMJEE` | Keystone Realtors Ltd. | ADDITION | `2023-03-31` | p.2 | Sr. 14 | `INE263M01029` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_15_KFINTECH` | `KFINTECH` | KFin Technologies Ltd. | ADDITION | `2023-03-31` | p.3 | Sr. 15 | `INE138Y01010` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_16_KSB` | `KSB` | KSB Ltd. | ADDITION | `2023-03-31` | p.3 | Sr. 16 | `INE999A01015` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_17_MFL` | `MFL` | Meghmani Finechem Ltd. | ADDITION | `2023-03-31` | p.3 | Sr. 17 | `INE071N01016` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_18_NMDC` | `NMDC` | NMDC Ltd. | ADDITION | `2023-03-31` | p.3 | Sr. 18 | `INE584A01023` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_19_PEL` | `PEL` | Piramal Enterprises Ltd. | ADDITION | `2023-03-31` | p.3 | Sr. 19 | `INE140A01024` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_ADD_20_TMB` | `TMB` | Tamilnad Mercantile Bank Ltd. | ADDITION | `2023-03-31` | p.3 | Sr. 20 | `INE668A01016` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |

### 3B. Removals (`20` events — *"The following companies are being excluded:"*)

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2023-03-29` / `2023-03-31`) | Ann. Date (DB / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `N500_202303_REM_01_ABSLAMC` | `ABSLAMC` | Aditya Birla Sun Life AMC Ltd. | REMOVAL | `2023-03-31` | p.1 | Sr. 1 | `INE404A01024` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_02_ALOKINDS` | `ALOKINDS` | Alok Industries Ltd. | REMOVAL | `2023-03-31` | p.1 | Sr. 2 | `INE270A01029` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_03_ASTRAZEN` | `ASTRAZEN` | AstraZenca Pharma India Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 3 | `INE203A01020` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match; source PDF omits second `e` in `AstraZenca` |
| `N500_202303_REM_04_BHARATRAS` | `BHARATRAS` | Bharat Rasayan Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 4 | `INE838B01013` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_05_CAPLIPOINT` | `CAPLIPOINT` | Caplin Point Laboratories Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 5 | `INE475E01026` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_06_DHANI` | `DHANI` | Dhani Services Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 6 | `INE274G01010` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_07_DBL` | `DBL` | Dilip Buildcon Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 7 | `INE917M01012` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_08_HATSUN` | `HATSUN` | Hatsun Agro Product Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 8 | `INE473B01035` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_09_INDOCO` | `INDOCO` | Indoco Remedies Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 9 | `INE873D01024` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_10_MOIL` | `MOIL` | MOIL Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 10 | `INE490G01020` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_11_PRIVISCL` | `PRIVISCL` | Privi Speciality Chemicals Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 11 | `INE959A01019` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_12_PGHL` | `PGHL` | Procter & Gamble Health Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 12 | `INE199A01012` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_13_SFL` | `SFL` | Sheela Foam Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 13 | `INE916U01025` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_14_SHILPAMED` | `SHILPAMED` | Shilpa Medicare Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 14 | `INE790G01031` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_15_SIS` | `SIS` | SIS Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 15 | `INE285J01028` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_16_SUDARSCHEM` | `SUDARSCHEM` | Sudarshan Chemical Industries Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 16 | `INE659A01023` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_17_SYMPHONY` | `SYMPHONY` | Symphony Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 17 | `INE225D01027` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_18_TATACOFFEE` | `TATACOFFEE` | Tata Coffee Ltd.* | REMOVAL | `2023-03-31` | p.2 | Sr. 18 | `INE493A01027` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match; PDF footnote: `* On account of proposed scheme of arrangement for demerger` |
| `N500_202303_REM_19_THYROCARE` | `THYROCARE` | Thyrocare Technologies Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 19 | `INE594H01019` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |
| `N500_202303_REM_20_WOCKPHARMA` | `WOCKPHARMA` | Wockhardt Ltd. | REMOVAL | `2023-03-31` | p.2 | Sr. 20 | `INE049B01025` | `EQ` / `EQ` MATCH | BLANK / `2023-02-17` | **V1** | Exact match |

---

## 4. Exact PDF Page & Row Reference Summary

- **Exclusions (`REMOVAL`, 20 rows):**
  - **Page 1:** Sr. No. `1–2` (`ABSLAMC`, `ALOKINDS`)
  - **Page 2:** Sr. No. `3–20` (`ASTRAZEN` through `WOCKPHARMA`)
- **Inclusions (`ADDITION`, 20 rows):**
  - **Page 2:** Sr. No. `1–14` (`AARTIIND` through `RUSTOMJEE`)
  - **Page 3:** Sr. No. `15–20` (`KFINTECH` through `TMB`)
- **Page 3 applicability note:** `"The above replacements will also be applicable to Nifty500 Multicap 50:25:25 index."`

---

## 5. ISIN Identity Evidence Limitations

`ind_prs17022023_1.pdf` prints **only** `Sr. No.`, `Company Name`, and `Symbol` — it does **not** print 12-character ISIN codes.

Accordingly, verification is strictly separated into two independent layers:
1. **Primary PDF Content Verification:** Proves the symbol, company name, `Nifty 500` membership direction (`ADDITION` vs `REMOVAL`), publication date (`2023-02-17`), and effective date (`2023-03-31`, close of `2023-03-29`).
2. **Independent Historical Identity Verification:** Corroborates each symbol-to-ISIN mapping against official NSE historical equity bhavcopies for both `2023-03-29` (pre-effective close) and `2023-03-31` (effective date). All **`40 / 40`** events match uniquely on the `EQ` series on both dates with **`0`** mismatches or missing rows.

This report does **not** claim that `ind_prs17022023_1.pdf` directly verifies any ISIN.

---

## 6. Missing Announcement-Date Findings

- **Inventory / review-queue `announcement_date` field:** **`MISSING` (blank)** for all **`40 / 40`** B01 events.
- **Documentary evidence in archived PDF (p. 1) & manifest:** `Mumbai, February 17, 2023` (`2023-02-17`).
- **Action taken:** **None.** The database and inventory files were **not** modified, and the blank field is **not** represented as populated.

---

## 7. Exceptions & Notable Observations

No `V2`, `V3`, `V4`, or `V5` exceptions were found. Two minor source-document observations are preserved verbatim for reviewer awareness:
1. **`N500_202303_REM_03_ASTRAZEN`:** The official PDF (p. 2, Sr. No. 3) spells the company name `AstraZenca Pharma India Ltd.` (typo omitting the second `e`). The symbol `ASTRAZEN` and ISIN `INE203A01020` match cleanly.
2. **`N500_202303_REM_18_TATACOFFEE`:** The official PDF (p. 2, Sr. No. 18) appends `*` to `Tata Coffee Ltd.*` with the footnote `* On account of proposed scheme of arrangement for demerger`. This reflects corporate-action context for the removal (already tracked in Phase 11.4.3.2); it does not contradict the `REMOVAL` event.

---

## 8. Final Classification Counts (`V1–V5`)

| Classification | Count |
| :--- | ---: |
| `V1` — `CONTENT_SUPPORTS_EVENT` | **40** |
| `V2` — `CONTENT_CONTRADICTS_EVENT` | **0** |
| `V3` — `INSUFFICIENT_EVIDENCE` | **0** |
| `V4` — `CONFLICTING_PRIMARY_DOCUMENTS` | **0** |
| `V5` — `IDENTITY_MAPPING_UNVERIFIED` | **0** |
| **Total** | **40** |

Reconciliation: `20 ADDITION + 20 REMOVAL = 40` events, `40 / 40` unique IDs matched against `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md` and `data/manifests/phase_11_4_3_2023_evidence_manifest.json`.

---

## 9. Governance & Read-Only Statement

- **No human approvals, rejections, or review-status changes were made.** All `40` B01 events remain **`PENDING_HUMAN_REVIEW`**.
- **No database records or schemas were modified.** Read-only check of `data/workspace/tis_workspace.sqlite` confirmed `membership_review_event_state = 0`, `membership_review_decision = 0`, `membership_review_audit = 0`.
- **No application code, PDFs, manifests, or AI recommendations were modified.**
- **No helper scripts or temporary files were created.**

**STOP:** Batch `B01` verification complete. Batch `B02` was **NOT** started.
