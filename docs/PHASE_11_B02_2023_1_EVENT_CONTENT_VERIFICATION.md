# PHASE 11 — B02 (2023) 1-EVENT ROW-LEVEL MEMBERSHIP CONTENT VERIFICATION

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, zero helper scripts created)*  
**Batch:** **`B02`** — **`1`** unique event (`0` `ADDITION`, `1` `REMOVAL`), effective **`2023-09-07`** (close of `2023-09-06`)  
**Review Status:** Remains **`PENDING_HUMAN_REVIEW`**

---

## 1. Executive Summary

The single **`B02`** event (`N500_202309ADHOC_ADHOC_REM_01_JIOFIN`) listed in `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md` was verified directly against the actual text of the official NSE Indices ad-hoc press release `ind_prs05092023.pdf` (`2` pages).

- **PDF content verification:** **`1 / 1`** exact match on index (**Page 1, Sr. No. `4` — `Nifty 500`**), company (`Jio Financial Services Limited`), symbol (`JIOFIN`), direction (`REMOVAL` / exclusion), publication date (`2023-09-05`), and effective date (`2023-09-07`, close of `2023-09-06`).
- **Independent ISIN identity verification:** The PDF does **not** print the 12-character ISIN. `INE758E01017` was corroborated independently as an **`EQ`-series** match in both official NSE historical bhavcopies (`2023-09-06` and `2023-09-07`).
- **Classification totals:** **`V1 = 1`**, **`V2 = 0`**, **`V3 = 0`**, **`V4 = 0`**, **`V5 = 0`**.
- **Human decisions / DB state:** **`0`** human decisions made; `tis_workspace.sqlite` tables `membership_review_event_state` (`0`), `membership_review_decision` (`0`), and `membership_review_audit` (`0`) are untouched.

---

## 2. PDF Identity & SHA-256

| Field | Value |
| :--- | :--- |
| **Manifest Source ID** | `NSEI_PR_20230905_JIOFIN_ADHOC` |
| **Archived PDF Path** | `data/raw/nifty_indices/evidence_archive/2023/ind_prs05092023.pdf` |
| **File Size** | `112,102` bytes |
| **Total Pages** | `2` (exclusion text and index table on **Page `1`**; boilerplate on Page `2`) |
| **Disk SHA-256** | `b8b7f5638efcc5e40c7dd04856b5aac5ec82fa8f43c7a6f285f6f3bd2aeae3f4` |
| **Manifest SHA-256** | `b8b7f5638efcc5e40c7dd04856b5aac5ec82fa8f43c7a6f285f6f3bd2aeae3f4` (**MATCH**) |
| **Issuing Authority (p.1)** | Index Maintenance Sub-Committee (Equity), NSE Indices Limited |
| **Document Title (p.1)** | `PRESS RELEASE` — `Exclusion of Jio Financial Services Limited from Nifty indices` |
| **Publication Date (p.1)** | `Mumbai, September 5, 2023` (`2023-09-05`) |
| **Effective Date Text (p.1)** | `"...has decided to exclude JIOFIN from various indices as listed hereunder effective from September 7, 2023 (close of September 6, 2023)."` |
| **Original Source URL** | `https://www.niftyindices.com/Press_Release/ind_prs05092023.pdf` |
| **Manifest File** | `data/manifests/phase_11_4_3_2023_evidence_manifest.json` |

### Independent Official NSE Bhavcopy Evidence Used for ISIN Corroboration

| Role | Trading Date | Archived File | Disk SHA-256 | Result |
| :--- | :--- | :--- | :--- | :--- |
| Pre-effective (manifest primary) | `2023-09-06` | `data/raw/nse/identity_evidence/2023/cm06SEP2023bhav.csv.zip` | `a8eaa90504b1a054dd386d968fc922bda3ec2ff187f679de1b87f79c66b952bd` | `SYMBOL=JIOFIN`, `SERIES=EQ`, `ISIN=INE758E01017`, `CLOSE=252.85`, `TOTTRDQTY=225413157` |
| Effective (daily archive corroboration) | `2023-09-07` | `data/raw/nse/daily_bhavcopy/2023/cm07SEP2023bhav.csv.zip` | `984470fb151369a7b11ac473cb37e7a64f25d150a553d37b68c082578dc090d4` | `SYMBOL=JIOFIN`, `SERIES=EQ`, `ISIN=INE758E01017`, `CLOSE=251.8`, `TOTTRDQTY=43856832` |

---

## 3. Event-by-Event Verification Table (`1 / 1`)

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2023-09-06` / `2023-09-07`) | Ann. Date (DB / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `N500_202309ADHOC_ADHOC_REM_01_JIOFIN` | `JIOFIN` | Jio Financial Services Limited | REMOVAL | `2023-09-07` | p.1 | Body text + Table **Sr. No. 4** (`Nifty 500`) | `INE758E01017` | `EQ` / `EQ` MATCH | BLANK / `2023-09-05` | **V1** | Ad-hoc post-demerger exclusion; also listed in `Nifty500 Multicap 50:25:25` (Sr. No. 7) |

### Verbatim Context on Page 1
- **Reason for exclusion:** `"In accordance with the index methodology, as JIOFIN has not hit price band on two consecutive trading days on September 4, 2023 and September 5, 2023 at NSE, the Index Maintenance Sub-Committee (Equity) of NSE Indices Ltd. has decided to exclude JIOFIN from various indices as listed hereunder effective from September 7, 2023 (close of September 6, 2023)."`
- **Prior demerger reference:** Notes prior press release dated `July 17, 2023` (inclusion effective `July 20, 2023`, close of `July 19, 2023`) following demerger from Reliance Industries Limited (`RELIANCE`), and NSE listing on `August 21, 2023`.
- **Deferral clause (verbatim):** `"It may be noted that if JIOFIN hits the price band on September 6, 2023, the exclusion shall not be deferred further."`

---

## 4. ISIN Identity Evidence Limitations

`ind_prs05092023.pdf` does **not** print `INE758E01017` or any 12-character ISIN. It identifies the security strictly by company name (`Jio Financial Services Limited`) and ticker (`JIOFIN`).

1. **Primary PDF Content Verification:** Proves company name, symbol, `Nifty 500` exclusion (`Sr. No. 4`), publication date (`2023-09-05`), and effective date (`2023-09-07`, close of `2023-09-06`).
2. **Independent Historical Identity Verification:** Confirms `JIOFIN` (`SERIES=EQ`) maps to `INE758E01017` on both `2023-09-06` and `2023-09-07` in official NSE historical bhavcopies.

---

## 5. Missing Announcement-Date Findings

- **Inventory / review-queue `announcement_date` field:** **`MISSING` (blank)**.
- **Documentary evidence in archived PDF (p. 1) & manifest:** `Mumbai, September 5, 2023` (`2023-09-05`).
- **Action taken:** **None.** The database and inventory files were **not** modified, and the blank field is **not** represented as populated.

---

## 6. Exceptions & Unresolved Cases

None. `0` `V2`, `V3`, `V4`, or `V5` findings.

---

## 7. Final Classification Counts (`V1–V5`)

| Classification | Count |
| :--- | ---: |
| `V1` — `CONTENT_SUPPORTS_EVENT` | **1** |
| `V2` — `CONTENT_CONTRADICTS_EVENT` | **0** |
| `V3` — `INSUFFICIENT_EVIDENCE` | **0** |
| `V4` — `CONFLICTING_PRIMARY_DOCUMENTS` | **0** |
| `V5` — `IDENTITY_MAPPING_UNVERIFIED` | **0** |
| **Total** | **1** |

Reconciliation: `0 ADDITION + 1 REMOVAL = 1` event matched against `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md` and `data/manifests/phase_11_4_3_2023_evidence_manifest.json`.

---

## 8. Governance & Read-Only Statement

- **No human approvals, rejections, or review-status changes were made.** `N500_202309ADHOC_ADHOC_REM_01_JIOFIN` remains **`PENDING_HUMAN_REVIEW`**.
- **No database records or schemas were modified.** Read-only check of `data/workspace/tis_workspace.sqlite` confirmed `membership_review_event_state = 0`, `membership_review_decision = 0`, `membership_review_audit = 0`.
- **No application code, PDFs, manifests, or AI recommendations were modified.**
- **No helper scripts or temporary files were created.**

**STOP:** Batch `B02` verification complete. Batch `B03` was **NOT** started.
