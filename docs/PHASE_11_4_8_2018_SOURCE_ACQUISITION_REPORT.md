# Phase 11.4.8 — 2018 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Complete 2018 NSE Indices / IISL press-release archive (`91` press releases scanned) → **`9` official Nifty 500 PDFs** (`2` semi-annual + `7` ad-hoc/corporate-action/acceleration notices) + **`14` matching official legacy NSE bhavcopies**.  
**Review Posture:** All **`130` 2018 events** and all **`1,001` combined 2018–2026 events** remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero registry admissions. Existing 2019–2026 baseline (`871` events, `126` files) untouched.

---

## 1. Summary Metrics

| Metric | Count |
| :--- | ---: |
| Official 2018 Press Releases Scanned | `91` |
| Official Nifty 500 PDFs Archived | **`9`** (`2` semi-annual + `7` ad-hoc/acceleration) |
| Official Legacy NSE Bhavcopy ZIPs Archived | **`14`** |
| Effective 2018 Events Extracted | **`130`** (`65` `ADDITION`, `65` `REMOVAL`) |
| `VERIFIED_IDENTITY` | **`130`** (`100%`) |
| `AMBIGUOUS` / `MISMATCH` / `MISSING_EVIDENCE` / `NOT_VERIFIABLE` | **`0`** |
| Non-`EQ` (`BE`-Series) Removals Preserved | **`2`** (`BRFL`, `JBFIND`) |
| Duplicate `event_id`s | **`0`** |
| Hash Overlap with 2019–2026 Archives | **`0`** |
| **`PENDING_REVIEW`** | **`130`** (`0` approved, `0` registry-accepted) |

---

## 2. Official 2018 Nifty 500 Notice Breakdown

Full SHA-256 hashes, URLs, and sizes recorded in `docs/PHASE_11_4_8_2018_OFFICIAL_NOTICE_INVENTORY.csv` and `data/manifests/phase_11_4_8_2018_evidence_manifest.json`:

1. `ind_prs08012018.pdf` (`2018-01-08`, close `2018-02-02`, eff `2018-02-05`) — **Ad-hoc (`CESC`, `FORTIS`, `POLARIS`, `STAR`):** `4` REM / `4` ADD (`8`)
2. `ind_prs06032018.pdf` (`2018-03-06`, close `2018-03-12`, eff `2018-03-13`) — **Accelerated (`VIDEOIND` → `ERIS` per `NSE/CML/37115`):** `1` REM / `1` ADD (`2`)
3. `ind_prs21022018.pdf` (`2018-02-21`, close `2018-03-28`, eff `2018-04-02`) — **Semi-Annual:** `24` REM / `24` ADD (`48`; `VIDEOIND`/`ERIS` deduplicated here because accelerated to `2018-03-13`)
4. `ind_prs24052018.pdf` (`2018-05-24`, close `2018-06-28`, eff `2018-06-29`) — **Demergers (`ARVIND`, `COX&KINGS`, `TATACOMM`):** `3` REM / `3` ADD (`6`)
5. `ind_prs20062018.pdf` (`2018-06-20`, close `2018-06-28`, eff `2018-06-29`) — **Demerger (`HTMEDIA`):** `1` REM / `1` ADD (`2`)
6. `ind_prs01082018.pdf` (`2018-08-01`, close `2018-08-07`, eff `2018-08-08`) — **Amalgamation (`TECHNO`):** `1` REM / `1` ADD (`2`)
7. `ind_prs28082018.pdf` (`2018-08-28`, close `2018-09-27`, eff `2018-09-28`) — **Semi-Annual:** `25` REM / `25` ADD (`50`)
8. `ind_prs31082018.pdf` (`2018-08-31`, close `2018-09-27`, eff `2018-09-28`) — **Demerger (`KPIT`):** `1` REM / `1` ADD (`2`)
9. `ind_prs14122018.pdf` (`2018-12-14`, close `2018-12-27`, eff `2018-12-28`) — **Corporate Actions (`BHARATFIN`, `CAPF`, `CENTURYTEX`, `HSIL`, `IIFL`):** `5` REM / `5` ADD (`10`)

## 3. Legacy Bhavcopy Schema Quality (All 14 Files)

Full metrics in `docs/PHASE_11_4_8_2018_BHAVCOPY_SCHEMA_AUDIT.csv`: **`0`** bad OHLC rows, **`0`** duplicate `(ISIN, series)` keys, **`0`** null/blank required fields.
