# Phase 11.4.7 — 2019 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Complete 2019 NSE Indices press-release archive (`103` press releases scanned) → **`11` official Nifty 500 PDFs** (`2` semi-annual + `8` ad-hoc/corporate-action/Z-category/SEBI notices + `1` general criteria revision) + **`15` matching official legacy NSE bhavcopies**.  
**Review Posture:** All **`130` 2019 events** and all **`871` combined 2019–2026 events** remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero registry admissions. Existing 2020–2026 baseline (`741` events, `100` files) untouched.

---

## 1. Summary Metrics

| Metric | Count |
| :--- | ---: |
| Official 2019 Press Releases Scanned | `103` |
| Official Nifty 500 PDFs Archived | **`11`** (`2` semi-annual + `8` ad-hoc + `1` criteria revision) |
| Official Legacy NSE Bhavcopy ZIPs Archived | **`15`** |
| Effective 2019 Events Extracted | **`130`** (`65` `ADDITION`, `65` `REMOVAL`) |
| `VERIFIED_IDENTITY` | **`130`** (`100%`) |
| `AMBIGUOUS` / `MISMATCH` / `MISSING_EVIDENCE` / `NOT_VERIFIABLE` | **`0`** |
| Non-`EQ` (`BE`-Series) Events Preserved | **`3`** (`DEN`, `JETAIRWAYS`, `COFFEEDAY`) |
| Duplicate `event_id`s | **`0`** |
| Hash Overlap with 2020–2026 Archives | **`0`** |
| **`PENDING_REVIEW`** | **`130`** (`0` approved, `0` registry-accepted) |

---

## 2. Official 2019 Nifty 500 Notice Breakdown

Full SHA-256 hashes, URLs, and sizes recorded in `docs/PHASE_11_4_7_2019_OFFICIAL_NOTICE_INVENTORY.csv` and `data/manifests/phase_11_4_7_2019_evidence_manifest.json`:

1. `ind_prs21012019.pdf` (`2019-01-21`, close `2019-01-25`, eff `2019-01-28`) — **Amalgamation (`DENABANK`, `VIJAYABANK`):** `2` REM / `2` ADD (`4`)
2. `ind_prs25022019.pdf` (`2019-02-25`, close `2019-03-28`, eff `2019-03-29`) — **Semi-Annual:** `25` REM / `25` ADD (`50`)
3. `ind_prs08042019.pdf` (`2019-04-08`, close `2019-04-12`, eff `2019-04-15`) — **Amalgamation (`EXCELCROP`):** `1` REM / `1` ADD (`2`)
4. `ind_prs13062019.pdf` (`2019-06-13`, close `2019-06-27`, eff `2019-06-28`) — **Corporate Actions (`GUJFLUORO`, `MONSANTO`):** `2` REM / `2` ADD (`4`)
5. `ind_prs20082019.pdf` (`2019-08-20`) — **General Criteria Revision:** `0` direct constituent events
6. `ind_prs28082019.pdf` (`2019-08-28`, close `2019-09-26`, eff `2019-09-27`) — **Semi-Annual:** `21` REM / `21` ADD (`42`; `ABB*`, `GSKCONS*`, `GRUH*` footnotes preserved)
7. `ind_prs17092019_1.pdf` (`2019-09-17`, close `2019-09-23`, eff `2019-09-24`) — **Z-Category (`JETAIRWAYS`):** `1` REM / `1` ADD (`2`)
8. `ind_prs17092019.pdf` (`2019-09-17`, close `2019-09-26`, eff `2019-09-27`) — **Demerger (`THOMASCOOK`):** `1` REM / `1` ADD (`2`)
9. `ind_prs16122019.pdf` (`2019-12-16`, close `2019-12-26`, eff `2019-12-27`) — **PSU Bank Amalgamations & Schemes:** `7` REM / `7` ADD (`14`)
10. `ind_prs18122019.pdf` (`2019-12-18`, close `2019-12-24`, eff `2019-12-26`) — **Z-Category (`CGPOWER`, `COFFEEDAY`, `COX&KINGS`):** `3` REM / `3` ADD (`6`)
11. `ind_prs19122019.pdf` (`2019-12-19`, close `2019-12-26`, eff `2019-12-27`) — **SEBI Impact Cost (`DEN`, `HATHWAY`):** `2` REM / `2` ADD (`4`)

## 3. Legacy Bhavcopy Schema Quality (All 15 Files)

Full metrics in `docs/PHASE_11_4_7_2019_BHAVCOPY_SCHEMA_AUDIT.csv`: **`0`** bad OHLC rows, **`0`** duplicate `(ISIN, series)` keys, **`0`** null/blank required fields.
