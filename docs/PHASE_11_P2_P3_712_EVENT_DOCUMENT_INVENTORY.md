# PHASE 11 — P2/P3 (712 EVENTS) REMAINING MEMBERSHIP EVIDENCE INVENTORY

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero DB modifications, zero code edits, zero approvals/rejections, zero review-status changes, zero PDF edits/downloads, zero helper scripts created; **row-level PDF content verification NOT started**)*  
**Scope:** Exact **`712`** unique remaining events — **`P2` (`2017–2021`): `588`** | **`P3` (`2022`): `124`** (`356` `ADDITION`, `356` `REMOVAL`, `0` `REVOCATION`)  
**Review Status:** All **`712 / 712`** events remain **`PENDING_REVIEW` / `PENDING_HUMAN_REVIEW`**.

---

## 1. Executive Summary & Reconciliation (Task A / Task F)

| Tier | Years | Manifest File | Events | ADD | REM | Linked PDFs | Supporting PDFs | Missing PDFs | SHA-256 Mismatches |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **P2** | `2017` | `phase_11_4_9_2017_evidence_manifest.json` | **124** | 62 | 62 | 10 | 1 | 0 | 0 |
| **P2** | `2018` | `phase_11_4_8_2018_evidence_manifest.json` | **130** | 65 | 65 | 9 | 0 | 0 | 0 |
| **P2** | `2019` | `phase_11_4_7_2019_evidence_manifest.json` | **130** | 65 | 65 | 10 | 1 | 0 | 0 |
| **P2** | `2020` | `phase_11_4_6_2020_evidence_manifest.json` | **104** | 52 | 52 | 8 | 6 | 0 | 0 |
| **P2** | `2021` | `phase_11_4_5_2021_evidence_manifest.json` | **100** | 50 | 50 | 5 | 1 | 0 | 0 |
| **Subtotal P2** | **`2017–2021`** | `5` manifests | **588** | **294** | **294** | **42** | **9** | **0** | **0** |
| **P3** | `2022` | `phase_11_4_4_2022_evidence_manifest.json` | **124** | 62 | 62 | 10 | 0 | 0 | 0 |
| **TOTAL P2+P3** | **`2017–2022`** | **`6` manifests** | **712** | **356** | **356** | **52** | **9** | **0** | **0** |

### Quality-Control Checks
- **Exact counts:** `P2 = 588`, `P3 = 124`, `TOTAL = 712` unique `event_id`s (`0` duplicates).
- **Exact match against `docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv`:** **`True`** (`MATCH_CSV_712 = True`).
- **Overlap with `P0` (`4`) or `P1` (`409`):** **`0`**.
- **Statuses across all `712` rows:** `membership_verification = PENDING_REVIEW`, `reviewer_decision = PENDING_HUMAN_REVIEW`, `conflict_status = NONE`, `identity_verification = VERIFIED_IDENTITY`.
- **Event-level fields:** Every one of the `712` events carries complete `event_id`, `historical_isin`, `company_name`, `symbol`, `event_type`, `effective_date`, `publication_date`, `source_document` (PDF filename), `notice_id` (manifest ID), `source_sha256`, `security_series`, and `review_status` inside its yearly manifest listed above.

---

## 2. Complete Document Inventory (`61` Official Primary PDFs — Task B)

All `61 / 61` PDFs exist on disk under `data/raw/nifty_indices/evidence_archive/<year>/`, match their manifest SHA-256 checksums (`0` mismatches, `0` missing), and are official NSE Indices press releases. **PDF content has NOT yet been row-level verified for `P2`/`P3`.**

### 2A. Event-Linked Primary PDFs (`52` PDFs → `712` Events)

| Tier | Year | Notice / Manifest ID | PDF Filename | Pub. Date | Eff. Date | Events | ADD | REM | Notice Type | SHA-256 (12-char) | Disk SHA |
| :--- | :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | :--- | :--- | :---: |
| P2 | 2017 | `NSEI_PR_20170116_N500` | `ind_prs16012017.pdf` | `2017-01-16` | `2017-01-23` | 8 | 4 | 4 | `ADHOC_SCHEME` | `0acabd9059d5` | MATCH |
| P2 | 2017 | `NSEI_PR_20170307_SBI` | `ind_prs07032017.pdf` | `2017-03-07` | `2017-03-16` | 6 | 3 | 3 | `RESCHEDULED_MERGER` | `2065a36eab9f` | MATCH |
| P2 | 2017 | `NSEI_PR_20170216_H1` | `ind_prs16022017.pdf` | `2017-02-16` | `2017-03-31` | 44 | 22 | 22 | `SEMI_ANNUAL` | `f5809306fbef` | MATCH |
| P2 | 2017 | `NSEI_PR_20170427_N500` | `ind_prs27042017.pdf` | `2017-04-27` | `2017-05-26` | 6 | 3 | 3 | `ADHOC_SCHEME` | `a72ac75b3205` | MATCH |
| P2 | 2017 | `NSEI_PR_20170615_IIFL` | `ind_prs15062017.pdf` | `2017-06-15` | `2017-06-23` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `13fd0f5d2514` | MATCH |
| P2 | 2017 | `NSEI_PR_20170829_RELCAP` | `ind_prs29082017.pdf` | `2017-08-29` | `2017-09-05` | 2 | 1 | 1 | `RESCHEDULED_DEMERGER` | `2c901efcc5c3` | MATCH |
| P2 | 2017 | `NSEI_PR_20170828_H2` | `ind_prs28082017.pdf` | `2017-08-28` | `2017-09-29` | 48 | 24 | 24 | `SEMI_ANNUAL` | `25aa0b2027aa` | MATCH |
| P2 | 2017 | `NSEI_PR_20171016_FRETAIL` | `ind_prs16102017.pdf` | `2017-10-16` | `2017-10-30` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `db77a33e235b` | MATCH |
| P2 | 2017 | `NSEI_PR_20171103_N500` | `ind_prs03112017.pdf` | `2017-11-03` | `2017-11-13` | 4 | 2 | 2 | `ADHOC_CORP_ACTION` | `3a6333ae5618` | MATCH |
| P2 | 2017 | `NSEI_PR_20171110_GAYAPROJ` | `ind_prs10112017.pdf` | `2017-11-10` | `2017-11-20` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `48967e4b6239` | MATCH |
| P2 | 2018 | `NSEI_PR_20180108_N500` | `ind_prs08012018.pdf` | `2018-01-08` | `2018-02-05` | 8 | 4 | 4 | `ADHOC_CORP_ACTION` | `364784c98963` | MATCH |
| P2 | 2018 | `NSEI_PR_20180306_VIDEOIND` | `ind_prs06032018.pdf` | `2018-03-06` | `2018-03-13` | 2 | 1 | 1 | `ACCELERATED_REPLACEMENT` | `8750a37dcd4d` | MATCH |
| P2 | 2018 | `NSEI_PR_20180221_H1` | `ind_prs21022018.pdf` | `2018-02-21` | `2018-04-02` | 48 | 24 | 24 | `SEMI_ANNUAL` | `a31019896822` | MATCH |
| P2 | 2018 | `NSEI_PR_20180620_HTMEDIA` | `ind_prs20062018.pdf` | `2018-06-20` | `2018-06-29` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `e4853e8962fd` | MATCH |
| P2 | 2018 | `NSEI_PR_20180524_N500` | `ind_prs24052018.pdf` | `2018-05-24` | `2018-06-29` | 6 | 3 | 3 | `ADHOC_DEMERGER` | `bbc4a4c04cae` | MATCH |
| P2 | 2018 | `NSEI_PR_20180801_TECHNO` | `ind_prs01082018.pdf` | `2018-08-01` | `2018-08-08` | 2 | 1 | 1 | `ADHOC_AMALGAMATION` | `5b31cf53425b` | MATCH |
| P2 | 2018 | `NSEI_PR_20180828_H2` | `ind_prs28082018.pdf` | `2018-08-28` | `2018-09-28` | 50 | 25 | 25 | `SEMI_ANNUAL` | `5fadad611935` | MATCH |
| P2 | 2018 | `NSEI_PR_20180831_KPIT` | `ind_prs31082018.pdf` | `2018-08-31` | `2018-09-28` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `187044ebd7fb` | MATCH |
| P2 | 2018 | `NSEI_PR_20181214_N500` | `ind_prs14122018.pdf` | `2018-12-14` | `2018-12-28` | 10 | 5 | 5 | `ADHOC_CORP_ACTION` | `0a9fb1a90d69` | MATCH |
| P2 | 2019 | `NSEI_PR_20190121_BOB` | `ind_prs21012019.pdf` | `2019-01-21` | `2019-01-28` | 4 | 2 | 2 | `ADHOC_AMALGAMATION` | `ff617ab210bc` | MATCH |
| P2 | 2019 | `NSEI_PR_20190225_H1` | `ind_prs25022019.pdf` | `2019-02-25` | `2019-03-29` | 50 | 25 | 25 | `SEMI_ANNUAL` | `bb0224baa0a3` | MATCH |
| P2 | 2019 | `NSEI_PR_20190408_EXCELCROP` | `ind_prs08042019.pdf` | `2019-04-08` | `2019-04-15` | 2 | 1 | 1 | `ADHOC_AMALGAMATION` | `a4ff43189ea0` | MATCH |
| P2 | 2019 | `NSEI_PR_20190613_N500` | `ind_prs13062019.pdf` | `2019-06-13` | `2019-06-28` | 4 | 2 | 2 | `ADHOC_CORP_ACTION` | `b05a59c604e1` | MATCH |
| P2 | 2019 | `NSEI_PR_20190917_JETAIRWAYS` | `ind_prs17092019_1.pdf` | `2019-09-17` | `2019-09-24` | 2 | 1 | 1 | `ADHOC_ZCATEGORY` | `befefb0ff804` | MATCH |
| P2 | 2019 | `NSEI_PR_20190917_THOMASCOOK` | `ind_prs17092019.pdf` | `2019-09-17` | `2019-09-27` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `4222523b5b00` | MATCH |
| P2 | 2019 | `NSEI_PR_20190828_H2` | `ind_prs28082019.pdf` | `2019-08-28` | `2019-09-27` | 42 | 21 | 21 | `SEMI_ANNUAL` | `f722969a26b1` | MATCH |
| P2 | 2019 | `NSEI_PR_20191218_ZCAT` | `ind_prs18122019.pdf` | `2019-12-18` | `2019-12-26` | 6 | 3 | 3 | `ADHOC_ZCATEGORY` | `1a82bef95e25` | MATCH |
| P2 | 2019 | `NSEI_PR_20191216_PSUBANK` | `ind_prs16122019.pdf` | `2019-12-16` | `2019-12-27` | 14 | 7 | 7 | `ADHOC_AMALGAMATION` | `2525ecd8a9d2` | MATCH |
| P2 | 2019 | `NSEI_PR_20191219_SEBI` | `ind_prs19122019.pdf` | `2019-12-19` | `2019-12-27` | 4 | 2 | 2 | `ADHOC_SEBI_IMPACT_COST` | `2ecb9cf3b607` | MATCH |
| P2 | 2020 | `NSEI_PR_20200109_SUVEN` | `ind_prs09012020.pdf` | `2020-01-09` | `2020-01-16` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `41b2bbb3dad1` | MATCH |
| P2 | 2020 | `NSEI_PR_20200316_YESBANK` | `ind_prs16032020.pdf` | `2020-03-16` | `2020-03-19` | 2 | 1 | 1 | `ADHOC_ACCELERATED` | `4e7726fa8bfe` | MATCH |
| P2 | 2020 | `NSEI_PR_20200610_H1` | `ind_prs10062020.pdf` | `2020-06-10` | `2020-06-26` | 50 | 25 | 25 | `REINITIATED_SEMI_ANNUAL` *(supersedes Mar/May 2020)* | `ea83ae30ff9e` | MATCH |
| P2 | 2020 | `NSEI_PR_20200702_VEDL` | `ind_prs02072020_1.pdf` | `2020-07-02` | `2020-07-31` | 2 | 1 | 1 | `ADHOC_DELISTING` | `a1941f2afac0` | MATCH |
| P2 | 2020 | `NSEI_PR_20200907_ZCAT` | `ind_prs07092020.pdf` | `2020-09-07` | `2020-09-14` | 10 | 5 | 5 | `ADHOC_ZCATEGORY` | `b44c4dcfe4b8` | MATCH |
| P2 | 2020 | `NSEI_PR_20200820_H2` | `ind_prs20082020.pdf` | `2020-08-20` | `2020-09-25` | 34 | 17 | 17 | `SEMI_ANNUAL` | `46c98f2c6cc5` | MATCH |
| P2 | 2020 | `NSEI_PR_20201026_ALLCARGO` | `ind_prs26102020.pdf` | `2020-10-26` | `2020-11-02` | 2 | 1 | 1 | `ADHOC_DELISTING` | `74c21eec6a53` | MATCH |
| P2 | 2020 | `NSEI_PR_20201118_INFIBEAM` | `ind_prs18112020.pdf` | `2020-11-18` | `2020-11-25` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `2b1e70ef429b` | MATCH |
| P2 | 2021 | `NSEI_PR_20210223_N500` | `ind_prs23022021.pdf` | `2021-02-23` | `2021-03-31` | 48 | 24 | 24 | `SEMI_ANNUAL` | `74b5e33ef8c7` | MATCH |
| P2 | 2021 | `NSEI_PR_20210422_N500` | `ind_prs22042021.pdf` | `2021-04-22` | `2021-04-29` | 4 | 2 | 2 | `ADHOC_CORP_ACTION` | `8bfaa22775ab` | MATCH |
| P2 | 2021 | `NSEI_PR_20210615_N500` | `ind_prs15062021.pdf` | `2021-06-15` | `2021-06-30` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `55918ff4d49c` | MATCH |
| P2 | 2021 | `NSEI_PR_20210915_N500_REVISED` | `ind_prs15092021.pdf` | `2021-09-15` | `2021-09-30` | 44 | 22 | 22 | `REVISED_SEMI_ANNUAL` *(supersedes Aug 2021)* | `56ab5fbf0a9e` | MATCH |
| P2 | 2021 | `NSEI_PR_20211022_N500` | `ind_prs22102021.pdf` | `2021-10-22` | `2021-10-29` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `2dba81e7821f` | MATCH |
| P3 | 2022 | `NSEI_PR_20220224_N500` | `ind_prs24022022_1.pdf` | `2022-02-24` | `2022-03-31` | 64 | 32 | 32 | `SEMI_ANNUAL` | `3091cf1c10b5` | MATCH |
| P3 | 2022 | `NSEI_PR_20220406_SUPPETRO` | `ind_prs06042022.pdf` | `2022-04-06` | `2022-04-07` | 2 | 1 | 1 | `ADHOC_CAPRED` | `28c87c7a5f38` | MATCH |
| P3 | 2022 | `NSEI_PR_20220405_BEML` | `ind_prs05042022_1.pdf` | `2022-04-05` | `2022-04-12` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `c76a16d556f0` | MATCH |
| P3 | 2022 | `NSEI_PR_20220405_AARTIIND` | `ind_prs05042022.pdf` | `2022-04-05` | `2022-05-04` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `25f02e601b34` | MATCH |
| P3 | 2022 | `NSEI_PR_20220524_JSLHISAR` | `ind_prs24052022.pdf` | `2022-05-24` | `2022-05-31` | 2 | 1 | 1 | `ADHOC_AMALGAMATION` | `fba54facb252` | MATCH |
| P3 | 2022 | `NSEI_PR_20220711_N500` | `ind_prs11072022.pdf` | `2022-07-11` | `2022-08-08` | 6 | 3 | 3 | `ADHOC_CORP_ACTION` | `dd1021f2123d` | MATCH |
| P3 | 2022 | `NSEI_PR_20220901_N500` | `ind_prs01092022.pdf` | `2022-09-01` | `2022-09-30` | 36 | 18 | 18 | `SEMI_ANNUAL` | `16166ac48316` | MATCH |
| P3 | 2022 | `NSEI_PR_20220916_EQUITAS` | `ind_prs16092022.pdf` | `2022-09-16` | `2022-09-30` | 2 | 1 | 1 | `ADHOC_AMALGAMATION` | `4c456435c1a8` | MATCH |
| P3 | 2022 | `NSEI_PR_20221206_N500` | `ind_prs06122022.pdf` | `2022-12-06` | `2022-12-30` | 6 | 3 | 3 | `ADHOC_DEMERGER` | `93db2a196471` | MATCH |
| P3 | 2022 | `NSEI_PR_20221222_SAREGAMA` | `ind_prs22122022.pdf` | `2022-12-22` | `2022-12-30` | 2 | 1 | 1 | `ADHOC_DEMERGER` | `d9c590cb3130` | MATCH |

### 2B. Unlinked Supporting / Superseded / Deferment PDFs (`9` PDFs, `0` Events)

| Tier | Year | PDF Filename | Notice ID | Pub. Date | Eff. Date | Role / Title |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P2 | 2017 | `ind_prs22082017.pdf` | `NSEI_PR_20170822_GUIDELINES` | `2017-08-22` | BLANK | `Changes in Index Maintenance Guidelines` |
| P2 | 2019 | `ind_prs20082019.pdf` | `NSEI_PR_20190820_CRITERIA` | `2019-08-20` | BLANK | `Revision in eligibility criteria for inclusion of stocks in NIFTY indices` |
| P2 | 2020 | `ind_prs18022020.pdf` | `NSEI_PR_20200218_NULLIFIED` | `2020-02-18` | `2020-03-27` | Nullified COVID-era semi-annual notice |
| P2 | 2020 | `ind_prs12032020.pdf` | `NSEI_PR_20200312_NULLIFIED` | `2020-03-12` | `2020-03-27` | Nullified ad-hoc replacement notice |
| P2 | 2020 | `ind_prs19032020.pdf` | `NSEI_PR_20200319_NULLIFIED` | `2020-03-19` | `2020-03-27` | Nullified ad-hoc change notice |
| P2 | 2020 | `ind_prs23032020.pdf` | `NSEI_PR_20200323_DEFER` | `2020-03-23` | `2020-03-27` | `Deferment of Index Rebalancing` |
| P2 | 2020 | `ind_prs25032020.pdf` | `NSEI_PR_20200325_DEFER` | `2020-03-25` | BLANK | `Deferment of Index Rebalancing - 25 Mar 2020` |
| P2 | 2020 | `ind_prs13052020.pdf` | `NSEI_PR_20200513_NULLIFY` | `2020-05-13` | `2020-06-26` | Nullification / reconstitution notice superseded by `ind_prs10062020.pdf` |
| P2 | 2021 | `ind_prs23082021.pdf` | `NSEI_PR_20210823_N500_SUPERSEDED` | `2021-08-23` | `2021-09-30` | Superseded by `ind_prs15092021.pdf` |

---

## 3. Evidence Gaps & Special Findings (Task C)

- **Missing PDFs:** **`0`** (`61 / 61` present on disk).
- **Missing or mismatched SHA-256 hashes (manifest vs disk):** **`0`**.
- **Duplicate PDF files on disk in `P2`/`P3`:** **`0`**. *(The `2` duplicate-SHA pairs on disk under `data/raw/nifty_indices/` are both `2026` `P1` files: `ind_prs23022026.pdf` and `ind_prs10082026.pdf`.)*
- **CSV enrichment gap (`712 / 712`):** `docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv` records the **manifest JSON filename** (not individual PDF filename) in `source_document`, and leaves **`sha256` and `announcement_date` blank** for all `712` rows. All underlying PDF filenames, hashes, and publication dates **do** exist in `data/manifests/phase_11_4_{4..9}_*.json`.
- **Events linked to multiple PDFs:** **`0`**.
- **Conflicting active documents:** **`0`** (`conflict_status = NONE`). Superseded/nullified notices are isolated in Section 2B.
- **Unusual event sequences touching `P2`/`P3` (`2` of the `3` cross-year `REMOVAL → REMOVAL` pairs):**
  1. `RELINFRA` (`INE036A01016`): `N500_202006_REM_17_RELINFRA` (`2020-06-26`, `P2`) → `uev_8c53cb7156` (`2026-03-30`, `P1`).
  2. `ERIS` (`INE406M01024`): `N500_202209_REM_02_ERIS` (`2022-09-30`, `P3`) → `uev_e55b244d6b` (`2026-09-30`, `P1`).
- **Non-`EQ` security series (`18` events: `17` `BE`, `1` `BZ`):**
  - `2017`: `NITINFIRE` (`BE`, `REM`), `SHILPI` (`BZ`, `REM`).
  - `2018`: `BRFL` (`BE`, `REM`), `JBFIND` (`BE`, `REM`).
  - `2019`: `DEN` (`BE`, `ADD`), `JETAIRWAYS` (`BE`, `REM`), `COFFEEDAY` (`BE`, `REM`).
  - `2020`: `GAYAPROJ` (`BE`, `REM`), `IBULISL` (`BE`, `REM`), `JISLJALEQS` (`BE`, `REM`), `RELCAPITAL` (`BE`, `REM`).
  - `2021`: `HEMIPROP` (`BE`, `ADD`), `CGPOWER` (`BE`, `ADD`), `HGS` (`BE`, `ADD`), `PRAJIND` (`BE`, `ADD`), `TTML` (`BE`, `ADD`).
  - `2022`: `BCG` (`BE`, `ADD`), `PATANJALI` (`BE`, `ADD`).

---

## 4. Priority Validation (Task D)

The `P2`/`P3` split from `docs/PHASE_11_MEMBERSHIP_DEEP_AUDIT.md` is strictly **year-based**: `P2` = `2017–2021` (`588`), `P3` = `2022` (`124`). **No events were reclassified automatically.**

Cases recommended for **human priority awareness** during verification:
1. **`2020` COVID-19 deferment/nullification chain (`ind_prs10062020.pdf`, `50` events)** — confirm all `6` nullified/deferment notices are non-effective.
2. **`2021` revised semi-annual notice (`ind_prs15092021.pdf`, `44` events)** — confirm it cleanly supersedes `ind_prs23082021.pdf`.
3. **Cross-year `REMOVAL → REMOVAL` anchors** — `N500_202006_REM_17_RELINFRA` (`P2`) and `N500_202209_REM_02_ERIS` (`P3`).

---

## 5. Proposed Verification Batch Schedule (Task E — Not Started)

### P2 Batches (`588` events across `10` logical year/type batches)
| Batch | Year | Scope | Events | Notes |
| :--- | :--- | :--- | ---: | :--- |
| **P2-01** | `2020` | `ind_prs10062020.pdf` (reinitiated semi-annual) + `6` nullified/deferment PDFs | **50** | Verify first (highest superseding complexity) |
| **P2-02** | `2021` | `ind_prs15092021.pdf` (revised semi-annual) + `ind_prs23082021.pdf` (superseded) | **44** | Verify second (superseded chain) |
| **P2-03** | `2021` | `ind_prs23022021.pdf` (semi-annual) + `3` ad-hoc PDFs (`2021-04`, `06`, `10`) | **56** | Completes `2021` (`100`) |
| **P2-04** | `2020` | `ind_prs20082020.pdf` (semi-annual) + `6` ad-hoc PDFs | **54** | Completes `2020` (`104`) |
| **P2-05** | `2019` | `ind_prs25022019.pdf` (H1 semi-annual) | **50** | Standard semi-annual |
| **P2-06** | `2019` | `ind_prs28082019.pdf` (H2 semi-annual) | **42** | Standard semi-annual |
| **P2-07** | `2019` | `8` ad-hoc PDFs + `ind_prs20082019.pdf` (criteria) | **38** | Completes `2019` (`130`) |
| **P2-08** | `2018` | `ind_prs21022018.pdf` (H1) + `2` ad-hoc PDFs (`01`, `03`) | **58** | — |
| **P2-09** | `2018` | `ind_prs28082018.pdf` (H2) + `5` ad-hoc PDFs (`05`, `06`, `08`, `12`) | **72** | Split H2 (`50`) + ad-hoc (`22`) if preferred |
| **P2-10** | `2017` | `ind_prs16022017.pdf` (H1, `44`) + `ind_prs28082017.pdf` (H2, `48`) + `8` ad-hoc (`32`) + guidelines | **124** | Split into `3` sub-batches (`44`, `48`, `32`) |

### P3 Batches (`124` events across `3` batches)
| Batch | Year | Scope | Events | Notes |
| :--- | :--- | :--- | ---: | :--- |
| **P3-01** | `2022` | `ind_prs24022022_1.pdf` (H1 semi-annual) | **64** | Standard semi-annual |
| **P3-02** | `2022` | `ind_prs01092022.pdf` (H2 semi-annual) | **36** | Includes `ERIS` `REMOVAL` cross-year anchor |
| **P3-03** | `2022` | `8` ad-hoc PDFs (`2022-04` through `2022-12`) | **24** | Completes `2022` (`124`) |

- **Missing-document cases:** `0`.
- **Conflict cases:** `0` active conflicts (`9` superseded/nullified/supporting PDFs grouped above).
- **Identity-uncertain cases:** `0` (`712 / 712` `VERIFIED_IDENTITY`; `18` non-`EQ` series flagged for reviewer awareness).

**Recommended execution order:** `P2-01` → `P2-02` → `P2-03`–`P2-10` → `P3-01`–`P3-03`.

---

## 6. Final Read-Only Safety Statement

- **Row-level PDF content verification for `P2`/`P3` was NOT started.**
- **Zero database modifications, zero code edits, zero approvals/rejections, zero review-status changes, zero PDF edits/downloads, and zero helper scripts created.**

**STOP:** `P2`/`P3` inventory complete (`588 + 124 = 712` unique events).
