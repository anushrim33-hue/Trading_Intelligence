# PHASE 11 — P2-02 (2021) 44-EVENT ROW-LEVEL MEMBERSHIP CONTENT VERIFICATION

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero DB writes, zero code edits, zero approvals/rejections, zero AI updates, zero PDF/manifest/CSV edits, zero helper scripts created, zero downloads)*  
**Batch:** **`P2-02`** — **`44`** unique events (`22` `ADDITION`, `22` `REMOVAL`), effective **`2021-09-30`** (close of `2021-09-29`)  
**Review Status:** All **`44 / 44`** events remain **`PENDING_REVIEW` / `PENDING_HUMAN_REVIEW`**

---

## 1. Executive Summary

All **`44`** unique **`P2-02`** events (`2021` revised H2 semi-annual Nifty 500 review) were verified row-by-row against the final authoritative official NSE Indices press release **`ind_prs15092021.pdf`** (pages `5–7`, section `C. 1) NIFTY 500`), **and** the superseded notice **`ind_prs23082021.pdf`** was checked for integrity and extractability.

- **PDF content verification:** **`44 / 44`** exact matches (`22` `ADDITION`, `22` `REMOVAL`).
- **Independent ISIN identity verification:** `ind_prs15092021.pdf` does **not** print ISINs; all **`44 / 44`** ISINs matched uniquely in both official NSE `LEGACY` bhavcopies (`2021-09-29` and `2021-09-30`), including **`4` `BE`-series additions** (`CGPOWER`, `HGS`, `PRAJIND`, `TTML`).
- **Classification totals:** **`V1 = 44`**, **`V2 = 0`**, **`V3 = 0`**, **`V4 = 0`**, **`V5 = 0`**.
- **Supersession outcome:** **`ind_prs15092021.pdf`** (`2021-09-15`) explicitly revokes the August 23, 2021 REIT/InvIT inclusions (`BIRET`, `EMBASSY`, `MINDSPACE`, `IRBINVIT`) and states verbatim that `"The earlier list of replacement of these indices published through a press release on August 23, 2021 stands replaced with the list given hereunder."`

---

## 2. Batch Reconciliation & Scope

- **Batch event count:** **`44`** (`22` `ADDITION` + `22` `REMOVAL`), effective `2021-09-30`.
- **Reconciliation against `docs/PHASE_11_P2_P3_712_EVENT_DOCUMENT_INVENTORY.md` & `phase_11_4_5_2021_evidence_manifest.json`:**
  - Unique IDs: **`44`** (`0` duplicates).
  - Missing IDs: **`0`** | Extra IDs: **`0`** | Cross-batch IDs: **`0`**.

---

## 3. Primary & Superseded PDF Integrity

Both SHA-256 hashes match `data/manifests/phase_11_4_5_2021_evidence_manifest.json` (`sha_ok = True`).

| Order | PDF Filename | Pub. Date | Eff. Date | Pages | SHA-256 | Role / Extractability |
| :---: | :--- | :--- | :--- | ---: | :--- | :--- |
| 1 | `ind_prs23082021.pdf` | `2021-08-23` | `2021-09-30` | 29 | `c9b9feef248ca89f7d8c8f12009e3d5c409eb4d6c793eee061fb93bf0af1231e` | **Superseded** — `0 / 29` pages have extractable text (image-based/scanned PDF; explicitly replaced by `ind_prs15092021.pdf` p.5) |
| **2** | **`ind_prs15092021.pdf`** | **`2021-09-15`** | **`2021-09-30`** | **19** | **`56ab5fbf0a9e6e934ba0c4f1bc89444455e808a7b041ad58cab64ae52e9084db`** | **FINAL AUTHORITATIVE NOTICE** — Nifty 500 on **p.5–7** |

### Verbatim Supersession Context (`ind_prs15092021.pdf`, pp. 4–5)
- `"The previous announcement on inclusion of REITs/ InvITs in NIFTY indices has therefore been put on hold."`
- `"Accordingly, the inclusion of following securities (REITs and InvITs) in various equity indices which was announced on August 23, 2021 stands revoked:"` — `BIRET`, `EMBASSY`, `MINDSPACE` (Nifty 500 & related indices), `IRBINVIT` (Nifty Microcap 250).
- `"The earlier list of replacement of these indices published through a press release on August 23, 2021 stands replaced with the list given hereunder:"`

---

## 4. Event-by-Event Verification Table (`44 / 44`)

All rows are under Section `C. 1) NIFTY 500` in `ind_prs15092021.pdf`.

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2021-09-29` / `2021-09-30`) | Ann. Date (CSV / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `N500_202109_ADD_01_ANURAS` | `ANURAS` | Anupam Rasayan India Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 1 | `INE930P01018` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_02_CGPOWER` | `CGPOWER` | CG Power and Industrial Solutions Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 2 | `INE067A01029` | `BE` / `BE` MATCH | BLANK / `2021-09-15` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202109_ADD_03_EQUITASBNK` | `EQUITASBNK` | Equitas Small Finance Bank Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 3 | `INE063P01018` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_04_FACT` | `FACT` | Fertilisers and Chemicals Travancore Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 4 | `INE188A01015` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_05_HATHWAY` | `HATHWAY` | Hathway Cable & Datacom Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 5 | `INE982F01036` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_06_HIKAL` | `HIKAL` | Hikal Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 6 | `INE475B01022` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_07_HGS` | `HGS` | Hinduja Global Solutions Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 7 | `INE170I01016` | `BE` / `BE` MATCH | BLANK / `2021-09-15` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202109_ADD_08_HOMEFIRST` | `HOMEFIRST` | Home First Finance Company India Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 8 | `INE481N01025` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_09_IRFC` | `IRFC` | Indian Railway Finance Corporation Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 9 | `INE053F01010` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_10_INDIGOPNTS` | `INDIGOPNTS` | Indigo Paints Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 10 | `INE09VQ01012` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_11_JUBLINGREA` | `JUBLINGREA` | Jubilant Ingrevia Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 11 | `INE0BY001018` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_12_JUBLPHARMA` | `JUBLPHARMA` | Jubilant Pharmova Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 12 | `INE700A01033` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_13_KALYANKJIL` | `KALYANKJIL` | Kalyan Jewellers India Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 13 | `INE303R01014` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_14_LXCHEM` | `LXCHEM` | Laxmi Organic Industries Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 14 | `INE576O01020` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_15_LODHA` | `LODHA` | Macrotech Developers Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 15 | `INE670K01029` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_16_MASTEK` | `MASTEK` | Mastek Ltd. | ADDITION | `2021-09-30` | p.6 | Sr. 16 | `INE759A01021` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_17_NAZARA` | `NAZARA` | Nazara Technologies Ltd. | ADDITION | `2021-09-30` | p.7 | Sr. 17 | `INE418L01021` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_18_POONAWALLA` | `POONAWALLA` | Poonawalla Fincorp Ltd. | ADDITION | `2021-09-30` | p.7 | Sr. 18 | `INE511C01022` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_19_PRAJIND` | `PRAJIND` | Praj Industries Ltd. | ADDITION | `2021-09-30` | p.7 | Sr. 19 | `INE074A01025` | `BE` / `BE` MATCH | BLANK / `2021-09-15` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202109_ADD_20_RAILTEL` | `RAILTEL` | Railtel Corporation Of India Ltd. | ADDITION | `2021-09-30` | p.7 | Sr. 20 | `INE0DD101019` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_21_TATASTLLP` | `TATASTLLP` | Tata Steel Long Products Ltd. | ADDITION | `2021-09-30` | p.7 | Sr. 21 | `INE674A01014` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_ADD_22_TTML` | `TTML` | Tata Teleservices (Maharashtra) Ltd. | ADDITION | `2021-09-30` | p.7 | Sr. 22 | `INE517B01013` | `BE` / `BE` MATCH | BLANK / `2021-09-15` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202109_REM_01_AKZOINDIA` | `AKZOINDIA` | Akzo Nobel India Ltd. | REMOVAL | `2021-09-30` | p.5 | Sr. 1 | `INE133A01011` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_02_BALMLAWRIE` | `BALMLAWRIE` | Balmer Lawrie & Co. Ltd. | REMOVAL | `2021-09-30` | p.5 | Sr. 2 | `INE164A01016` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_03_BLISSGVS` | `BLISSGVS` | Bliss GVS Pharma Ltd. | REMOVAL | `2021-09-30` | p.5 | Sr. 3 | `INE416D01022` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_04_DISHTV` | `DISHTV` | Dish TV India Ltd. | REMOVAL | `2021-09-30` | p.5 | Sr. 4 | `INE836F01026` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_05_DCAL` | `DCAL` | Dishman Carbogen Amcis Ltd. | REMOVAL | `2021-09-30` | p.5 | Sr. 5 | `INE385W01011` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_06_FCONSUMER` | `FCONSUMER` | Future Consumer Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 6 | `INE220J01025` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_07_GRSE` | `GRSE` | Garden Reach Shipbuilders & Engineers Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 7 | `INE382Z01011` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_08_GEPIL` | `GEPIL` | GE Power India Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 8 | `INE878A01011` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_09_GULFOILLUB` | `GULFOILLUB` | Gulf Oil Lubricants India Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 9 | `INE635Q01029` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_10_HSCL` | `HSCL` | Himadri Speciality Chemical Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 10 | `INE019C01026` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_11_HUHTAMAKI` | `HUHTAMAKI` | Huhtamaki India Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 11 | `INE275B01026` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_12_JTEKTINDIA` | `JTEKTINDIA` | JTEKT India Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 12 | `INE643A01035` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_13_MAHSCOOTER` | `MAHSCOOTER` | Maharashtra Scooters Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 13 | `INE288A01013` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_14_MAHSEAMLES` | `MAHSEAMLES` | Maharashtra Seamless Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 14 | `INE271B01025` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_15_MASFIN` | `MASFIN` | MAS Financial Services Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 15 | `INE348L01012` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_16_RAYMOND` | `RAYMOND` | Raymond Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 16 | `INE301A01014` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_17_RESPONIND` | `RESPONIND` | Responsive Industries Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 17 | `INE688D01026` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_18_SHOPERSTOP` | `SHOPERSTOP` | Shoppers Stop Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 18 | `INE498B01024` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_19_SUNCLAYLTD` | `SUNCLAYLTD` | Sundaram Clayton Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 19 | `INE105A01035` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_20_SWANENERGY` | `SWANENERGY` | Swan Energy Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 20 | `INE665A01038` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_21_TATAINVEST` | `TATAINVEST` | Tata Investment Corporation Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 21 | `INE672A01018` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |
| `N500_202109_REM_22_VSTIND` | `VSTIND` | VST Industries Ltd. | REMOVAL | `2021-09-30` | p.6 | Sr. 22 | `INE710A01016` | `EQ` / `EQ` MATCH | BLANK / `2021-09-15` | **V1** | Exact match |

---

## 5. Exact Page & Serial Coverage

- **Exclusions (`REMOVAL`, 22 rows):** **Page 5** Sr. No. `1–5`; **Page 6** Sr. No. `6–22`.
- **Inclusions (`ADDITION`, 22 rows):** **Page 6** Sr. No. `1–16`; **Page 7** Sr. No. `17–22`.
- **Page 7 applicability note:** `"The above replacements will also be applicable to NIFTY500 Multicap 50:25:25 Index."`

---

## 6. ISIN Identity Evidence & Limitations

1. **`ind_prs15092021.pdf` does NOT print ISINs.** Identity was corroborated independently via official NSE `LEGACY` bhavcopies:
   - Pre-effective: `data/raw/nse/identity_evidence/2021/cm29SEP2021bhav.csv.zip` (`SHA-256: 3f595837486e9e75c205bea86a7c6e31e754a29552c8aeb87f72be33f595d0bb`)
   - Effective: `data/raw/nse/identity_evidence/2021/cm30SEP2021bhav.csv.zip` (`SHA-256: cca157b9d316bedfad1a86650a22227ef3a4a21ae910574991902f9f7f37f17d`)
   - Result: **`44 / 44`** matches (`40` `EQ`/`EQ` + `4` `BE`/`BE`: `CGPOWER`, `HGS`, `PRAJIND`, `TTML`; `0` missing or mismatched).
2. **`ind_prs23082021.pdf` (superseded) is image-based / non-OCR** (`0 / 29` extractable text pages). Its SHA-256 matches the manifest, and its entire Nifty 500 list is explicitly replaced by `ind_prs15092021.pdf` p.5.
3. **Blank `announcement_date` in CSV:** Remains blank for all `44 / 44` rows (`0` writes). Documentary publication date on PDF p. 1 is `2021-09-15`.

---

## 7. Final Classification Counts (`V1–V5`)

| Classification | Count |
| :--- | ---: |
| `V1` — `CONTENT_SUPPORTS_EVENT` | **44** |
| `V2` — `CONTENT_CONTRADICTS_EVENT` | **0** |
| `V3` — `INSUFFICIENT_EVIDENCE` | **0** |
| `V4` — `CONFLICTING_PRIMARY_DOCUMENTS` | **0** |
| `V5` — `IDENTITY_MAPPING_UNVERIFIED` | **0** |
| **Total** | **44** |

---

## 8. Database Safety & Read-Only Statement

Read-only SQLite inspection of `data/workspace/tis_workspace.sqlite`:
- `membership_review_event_state`: **`0` rows**
- `membership_review_decision`: **`0` rows**
- `membership_review_audit`: **`0` rows**

Zero DB writes, zero code edits, zero approvals/rejections, zero AI updates, zero PDF/manifest/CSV edits, zero helper scripts, and zero downloads.

**STOP:** Batch `P2-02` verification complete. Batch `P2-03` was **NOT** started.
