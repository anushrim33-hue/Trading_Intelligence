# PHASE 11 — P2-01 (2020) 50-EVENT ROW-LEVEL MEMBERSHIP CONTENT VERIFICATION

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero DB writes, zero code edits, zero approvals/rejections, zero AI updates, zero PDF/manifest/CSV edits, zero helper scripts created, zero downloads)*  
**Batch:** **`P2-01`** — **`50`** unique events (`25` `ADDITION`, `25` `REMOVAL`), effective **`2020-06-26`** (close of `2020-06-25`)  
**Review Status:** All **`50 / 50`** events remain **`PENDING_REVIEW` / `PENDING_HUMAN_REVIEW`**

---

## 1. Executive Summary

All **`50`** unique **`P2-01`** events (`2020` reinitiated H1 semi-annual Nifty 500 review) were verified row-by-row against the final authoritative official NSE Indices press release **`ind_prs10062020.pdf`** (pages `1–3`, section `2) NIFTY 500`), **and** all **`6`** prior deferred/nullified/reconstitution notices in the `2020` COVID-19 chain were explicitly inspected to establish the chronological final decision.

- **PDF content verification:** **`50 / 50`** exact matches (`25` `ADDITION`, `25` `REMOVAL`).
- **Independent ISIN identity verification:** `ind_prs10062020.pdf` does **not** print ISINs; all **`50 / 50`** ISINs matched uniquely in both official NSE `LEGACY` bhavcopies (`2020-06-25` and `2020-06-26`), including **`4` `BE`-series removals** (`GAYAPROJ`, `IBULISL`, `JISLJALEQS`, `RELCAPITAL`).
- **Classification totals:** **`V1 = 50`**, **`V2 = 0`**, **`V3 = 0`**, **`V4 = 0`**, **`V5 = 0`**.
- **Supersession outcome:** **`ind_prs10062020.pdf`** (`2020-06-10`) is confirmed as the final authoritative notice for the `2020-06-26` effective date; none of the `6` earlier notices is treated as the final outcome.

---

## 2. Batch Reconciliation & Scope

- **Batch event count:** **`50`** (`25` `ADDITION` + `25` `REMOVAL`), effective `2020-06-26`.
- **Reconciliation against `docs/PHASE_11_P2_P3_712_EVENT_DOCUMENT_INVENTORY.md` & `phase_11_4_6_2020_evidence_manifest.json`:**
  - Unique IDs: **`50`** (`0` duplicates).
  - Missing IDs: **`0`** | Extra IDs: **`0`** | Cross-batch IDs: **`0`**.

---

## 3. Primary PDF & Chronological COVID-19 Supersession Chain (`7` PDFs Verified)

All `7 / 7` SHA-256 hashes match `data/manifests/phase_11_4_6_2020_evidence_manifest.json` (`sha_ok = True`).

| Order | PDF Filename | Pub. Date | Stated Eff. Date | Pages | SHA-256 | Role in Chronology |
| :---: | :--- | :--- | :--- | ---: | :--- | :--- |
| 1 | `ind_prs18022020.pdf` | `2020-02-18` | `2020-03-27` | 19 | `1943215214a0b967333ae4ec9c6aeaec9c5012fb03558c769ad895b7d1081f9e` | Original H1 review — **deferred/nullified** |
| 2 | `ind_prs12032020.pdf` | `2020-03-12` | `2020-03-27` | 6 | `f268447e9886a9ab107db6049c286aecd425e2de0e4437d5dd79fb69a18bcddb` | Quarterly/F&O replacements — **deferred/nullified** |
| 3 | `ind_prs19032020.pdf` | `2020-03-19` | `2020-03-27` | 5 | `584a66214db7f8728cdb570bb280e344b8fe90871c54a7dc2c95da182416d031` | Yes Bank substitution — **deferred/nullified** |
| 4 | `ind_prs23032020.pdf` | `2020-03-23` | `2020-03-27` | 2 | `55a9cd5f11b9036e274b397c1f43f607c632ccb31837339b7ac661de6037ea59` | **Deferment** of Feb 18, Mar 12 & Mar 19 notices (extreme COVID volatility) |
| 5 | `ind_prs25032020.pdf` | `2020-03-25` | *(deferred)* | 2 | `4dd3a6df4bf53b0191cfcdb8575170d2685d742f4bd1055c09643eef5d802703` | Full **deferment** citing 21-day nationwide lockdown (2-week notice promised) |
| 6 | `ind_prs13052020.pdf` | `2020-05-13` | `2020-06-26` | 3 | `4bd9b13fe0fdd5fe48358968f335402b77de41f15eb989847216503f14ea9f16` | Reconstitution/eligibility notice referencing deferred notices |
| **7** | **`ind_prs10062020.pdf`** | **`2020-06-10`** | **`2020-06-26`** | **27** | **`ea83ae30ff9e8d80892e143ebd8f16fedd04c974e77d673539bb663a9f9de49e`** | **FINAL AUTHORITATIVE NOTICE** — references May 13, 2020; effective close of `2020-06-25` |

### Verbatim Header Check (`ind_prs10062020.pdf`, p. 1)
- `"Press Release — June 10, 2020 — Replacements in Indices"`
- `"This has reference to press release dated May 13, 2020 regarding index reconstitution issued by NSE Indices Ltd."`
- `"These changes shall become effective from June 26, 2020 (close of June 25, 2020)."`

---

## 4. Event-by-Event Verification Table (`50 / 50`)

All rows are under Section `A. Replacements on account of semi-annual review of indices: 2) NIFTY 500` in `ind_prs10062020.pdf`.

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2020-06-25` / `2020-06-26`) | Ann. Date (CSV / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `N500_202006_ADD_01_ABB` | `ABB` | ABB India Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 1 | `INE117A01022` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_02_ALKYLAMINE` | `ALKYLAMINE` | Alkyl Amines Chemicals Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 2 | `INE150B01021` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_03_BHARATRAS` | `BHARATRAS` | Bharat Rasayan Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 3 | `INE838B01013` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_04_CENTURYTEX` | `CENTURYTEX` | Century Textile & Industries Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 4 | `INE055A01016` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_05_CSBBANK` | `CSBBANK` | CSB Bank Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 5 | `INE679A01013` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_06_DHANUKA` | `DHANUKA` | Dhanuka Agritech Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 6 | `INE435G01025` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_07_ESABINDIA` | `ESABINDIA` | ESAB India Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 7 | `INE284A01012` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_08_GRSE` | `GRSE` | Garden Reach Shipbuilders & Engineers Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 8 | `INE382Z01011` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_09_GMMPFAUDLR` | `GMMPFAUDLR` | GMM Pfaudler Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 9 | `INE541A01023` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_10_FLUOROCHEM` | `FLUOROCHEM` | Gujarat Fluorochemicals Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 10 | `INE09N301011` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_11_HATHWAY` | `HATHWAY` | Hathway Cable & Datacom Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 11 | `INE982F01036` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_12_IIFLWAM` | `IIFLWAM` | IIFL Wealth Management Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 12 | `INE466L01020` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_13_IRCTC` | `IRCTC` | Indian Railway Catering And Tourism Corporation Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 13 | `INE335Y01012` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match (2-line name in PDF) |
| `N500_202006_ADD_14_INDOCO` | `INDOCO` | Indoco Remedies Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 14 | `INE873D01024` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_15_INGERRAND` | `INGERRAND` | Ingersoll Rand (India) Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 15 | `INE177A01018` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_16_KSB` | `KSB` | KSB Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 16 | `INE999A01015` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_17_LAOPALA` | `LAOPALA` | La Opala RG Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 17 | `INE059D01020` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_18_POLYMED` | `POLYMED` | Poly Medicure Ltd. | ADDITION | `2020-06-26` | p.2 | Sr. 18 | `INE205C01021` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_19_SCHNEIDER` | `SCHNEIDER` | Schneider Electric Infrastructure Ltd. | ADDITION | `2020-06-26` | p.3 | Sr. 19 | `INE839M01018` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_20_SEQUENT` | `SEQUENT` | Sequent Scientific Ltd. | ADDITION | `2020-06-26` | p.3 | Sr. 20 | `INE807F01027` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_21_SCI` | `SCI` | Shipping Corporation of India Ltd. | ADDITION | `2020-06-26` | p.3 | Sr. 21 | `INE109A01011` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_22_SUMICHEM` | `SUMICHEM` | Sumitomo Chemical India Ltd. | ADDITION | `2020-06-26` | p.3 | Sr. 22 | `INE258G01013` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_23_TATACOMM` | `TATACOMM` | Tata Communications Ltd. | ADDITION | `2020-06-26` | p.3 | Sr. 23 | `INE151A01013` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_24_UJJIVANSFB` | `UJJIVANSFB` | Ujjivan Small Finance Bank Ltd. | ADDITION | `2020-06-26` | p.3 | Sr. 24 | `INE551W01018` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_ADD_25_VESUVIUS` | `VESUVIUS` | Vesuvius India Ltd. | ADDITION | `2020-06-26` | p.3 | Sr. 25 | `INE386A01015` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_01_CHALET` | `CHALET` | Chalet Hotels Ltd. | REMOVAL | `2020-06-26` | p.1 | Sr. 1 | `INE427F01016` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_02_DHFL` | `DHFL` | Dewan Housing Finance Corporation Ltd. | REMOVAL | `2020-06-26` | p.1 | Sr. 2 | `INE202B01012` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_03_FMGOETZE` | `FMGOETZE` | Federal-Mogul Goetze (India) Ltd. | REMOVAL | `2020-06-26` | p.1 | Sr. 3 | `INE529A01010` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_04_FLFL` | `FLFL` | Future Lifestyle Fashions Ltd. | REMOVAL | `2020-06-26` | p.1 | Sr. 4 | `INE452O01016` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_05_GAYAPROJ` | `GAYAPROJ` | Gayatri Projects Ltd. | REMOVAL | `2020-06-26` | p.1 | Sr. 5 | `INE336H01023` | `BE` / `BE` MATCH | BLANK / `2020-06-10` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202006_REM_06_IBULISL` | `IBULISL` | Indiabulls Integrated Services Ltd. | REMOVAL | `2020-06-26` | p.1 | Sr. 6 | `INE126M01010` | `BE` / `BE` MATCH | BLANK / `2020-06-10` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202006_REM_07_ITDCEM` | `ITDCEM` | ITD Cementation India Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 7 | `INE686A01026` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_08_JISLJALEQS` | `JISLJALEQS` | Jain Irrigation Systems Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 8 | `INE175A01038` | `BE` / `BE` MATCH | BLANK / `2020-06-10` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202006_REM_09_KENNAMET` | `KENNAMET` | Kennametal India Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 9 | `INE717A01029` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_10_KIRLOSENG` | `KIRLOSENG` | Kirloskar Oil Eng Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 10 | `INE146L01010` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_11_LAKSHVILAS` | `LAKSHVILAS` | Lakshmi Vilas Bank Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 11 | `INE694C01018` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_12_MAGMA` | `MAGMA` | Magma Fincorp Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 12 | `INE511C01022` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_13_NETWORK18` | `NETWORK18` | Network18 Media & Investments Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 13 | `INE870H01013` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_14_PARAGMILK` | `PARAGMILK` | Parag Milk Foods Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 14 | `INE883N01014` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_15_PCJEWELLER` | `PCJEWELLER` | PC Jeweller Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 15 | `INE785M01013` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_16_RELCAPITAL` | `RELCAPITAL` | Reliance Capital Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 16 | `INE013A01015` | `BE` / `BE` MATCH | BLANK / `2020-06-10` | **V1** | Exact PDF match; non-EQ series (`BE`/`BE`) |
| `N500_202006_REM_17_RELINFRA` | `RELINFRA` | Reliance Infrastructure Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 17 | `INE036A01016` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match; cross-year `REMOVAL → REMOVAL` anchor (`2026-03-30`) |
| `N500_202006_REM_18_RPOWER` | `RPOWER` | Reliance Power Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 18 | `INE614G01033` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_19_RESPONIND` | `RESPONIND` | Responsive Industries Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 19 | `INE688D01026` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_20_SHK` | `SHK` | S H Kelkar and Company Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 20 | `INE500L01026` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_21_SHILPAMED` | `SHILPAMED` | Shilpa Medicare Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 21 | `INE790G01031` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_22_SUNCLAYLTD` | `SUNCLAYLTD` | Sundaram Clayton Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 22 | `INE105A01035` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_23_TECHNOE` | `TECHNOE` | Techno Electric & Engineering Company Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 23 | `INE285K01026` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_24_TRITURBINE` | `TRITURBINE` | Triveni Turbine Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 24 | `INE152M01016` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |
| `N500_202006_REM_25_WABAG` | `WABAG` | Va Tech Wabag Ltd. | REMOVAL | `2020-06-26` | p.2 | Sr. 25 | `INE956G01038` | `EQ` / `EQ` MATCH | BLANK / `2020-06-10` | **V1** | Exact match |

---

## 5. Exact Page & Serial Coverage

- **Exclusions (`REMOVAL`, 25 rows):** **Page 1** Sr. No. `1–6`; **Page 2** Sr. No. `7–25`.
- **Inclusions (`ADDITION`, 25 rows):** **Page 2** Sr. No. `1–18`; **Page 3** Sr. No. `19–25`.

---

## 6. ISIN Identity Evidence & Limitations

`ind_prs10062020.pdf` does **not** print 12-character ISIN codes. Identity was corroborated independently using official NSE `LEGACY` bhavcopies:
- Pre-effective: `data/raw/nse/identity_evidence/2020/cm25JUN2020bhav.csv.zip` (`SHA-256: 34462d17255efc60a5a2766b6fc2bd1aadadeb5c43ec2ac247dd8be2c1e8c24c`)
- Effective: `data/raw/nse/identity_evidence/2020/cm26JUN2020bhav.csv.zip` (`SHA-256: c4c1f555bc63ccffc102e3d265ac77edcea2d15e87feae995429e9d2613f19eb`)
- Result: **`50 / 50`** matches (`46` `EQ`/`EQ` + `4` `BE`/`BE`: `GAYAPROJ`, `IBULISL`, `JISLJALEQS`, `RELCAPITAL`; `0` missing or mismatched).

---

## 7. Announcement-Date Findings & Special Notes

- **Missing `announcement_date` in `docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv`:** Remains **blank** for all `50 / 50` rows (`0` modifications). Documentary publication date on PDF p. 1 is `2020-06-10`.
- **Cross-year sequence anchor:** `N500_202006_REM_17_RELINFRA` (`2020-06-26` `REMOVAL`) pairs with `uev_8c53cb7156` (`2026-03-30` `REMOVAL` in `B06`) — preserved for human reviewer continuity check.
- **Non-`EQ` series (`4` `BE`-series removals):** `GAYAPROJ`, `IBULISL`, `JISLJALEQS`, `RELCAPITAL`.

---

## 8. Final Classification Counts (`V1–V5`)

| Classification | Count |
| :--- | ---: |
| `V1` — `CONTENT_SUPPORTS_EVENT` | **50** |
| `V2` — `CONTENT_CONTRADICTS_EVENT` | **0** |
| `V3` — `INSUFFICIENT_EVIDENCE` | **0** |
| `V4` — `CONFLICTING_PRIMARY_DOCUMENTS` | **0** |
| `V5` — `IDENTITY_MAPPING_UNVERIFIED` | **0** |
| **Total** | **50** |

---

## 9. Database Safety & Read-Only Statement

Read-only SQLite inspection of `data/workspace/tis_workspace.sqlite`:
- `membership_review_event_state`: **`0` rows**
- `membership_review_decision`: **`0` rows**
- `membership_review_audit`: **`0` rows**

Zero DB writes, zero code edits, zero approvals/rejections, zero AI updates, zero PDF/manifest/CSV edits, zero helper scripts, and zero downloads.

**STOP:** Batch `P2-01` verification complete. Batch `P2-02` was **NOT** started.
