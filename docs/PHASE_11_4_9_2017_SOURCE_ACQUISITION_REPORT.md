# Phase 11.4.9 — 2017 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Complete 2017 IISL / NSE Indices press-release archive (`57` DOM rows scanned) → **`11` official Nifty 500 PDFs** (`2` semi-annual + `8` ad-hoc/rescheduling/corporate-action notices + `1` guidelines revision) + **`20` matching official legacy NSE bhavcopies**.  
**Milestone:** Completes the full **10-year (2017–2026)** historical Nifty 500 change-event archive (`180` raw files, `1,125` events, `100%` `VERIFIED_IDENTITY`, `100%` `PENDING_REVIEW`).

---

## 1. Summary Metrics

| Metric | Count |
| :--- | ---: |
| Official 2017 Press-Release Rows Scanned | `57` |
| Official Nifty 500 PDFs Archived | **`11`** (`2` semi-annual + `8` ad-hoc/rescheduled + `1` guidelines revision) |
| Official Legacy NSE Bhavcopy ZIPs Archived | **`20`** |
| Effective 2017 Events Extracted | **`124`** (`62` `ADDITION`, `62` `REMOVAL`) |
| `VERIFIED_IDENTITY` | **`124`** (`100%`) |
| `AMBIGUOUS` / `MISMATCH` / `MISSING_EVIDENCE` / `NOT_VERIFIABLE` | **`0`** |
| Non-`EQ` Removals Preserved | **`2`** (`NITINFIRE` [`BE`], `SHILPI` [`BZ`]) |
| Duplicate `event_id`s | **`0`** |
| Hash Overlap with 2018–2026 Archives | **`0`** |
| **`PENDING_REVIEW`** | **`124`** (`0` approved, `0` registry-accepted) |

---

## 2. Official 2017 Nifty 500 Notice Breakdown

Full SHA-256 hashes, URLs, and sizes recorded in `docs/PHASE_11_4_9_2017_OFFICIAL_NOTICE_INVENTORY.csv` and `data/manifests/phase_11_4_9_2017_evidence_manifest.json`:

1. `ind_prs16012017.pdf` (`2017-01-16`, eff `2017-01-23`) — **Schemes (`DISHMAN`, `MFSL`, `OCL`, `SFCL`):** `4` REM / `4` ADD (`8`)
2. `ind_prs07032017.pdf` (`2017-03-07`, eff `2017-03-16`) — **Rescheduled SBI Associate Banks (`SBBJ`, `MYSOREBANK`, `SBT` per `NSE/CML/34332`):** `3` REM / `3` ADD (`6`)
3. `ind_prs16022017.pdf` (`2017-02-16`, eff `2017-03-31`) — **Semi-Annual:** `22` REM / `22` ADD (`44`; `3/3` rescheduled items deduplicated to `2017-03-16`)
4. `ind_prs27042017.pdf` (`2017-04-27`, eff `2017-05-26`) — **Schemes (`ABIRLANUVO`, `GRASIM`, `TUBEINVEST`):** `3` REM / `3` ADD (`6`)
5. `ind_prs15062017.pdf` (`2017-06-15`, eff `2017-06-23`) — **Demerger (`IIFL`):** `1` REM / `1` ADD (`2`)
6. `ind_prs22082017.pdf` (`2017-08-22`) — **Guidelines Revision (`2.0x → 1.50x` full mcap threshold):** `0` direct constituent events
7. `ind_prs29082017.pdf` (`2017-08-29`, eff `2017-09-05`) — **Rescheduled Demerger (`RELCAPITAL → MFSL`):** `1` REM / `1` ADD (`2`)
8. `ind_prs28082017.pdf` (`2017-08-28`, eff `2017-09-29`) — **Semi-Annual:** `24` REM / `24` ADD (`48`; `RELCAPITAL`/`MFSL` deduplicated to `2017-09-05`)
9. `ind_prs16102017.pdf` (`2017-10-16`, eff `2017-10-30`) — **Demerger (`FRETAIL`):** `1` REM / `1` ADD (`2`)
10. `ind_prs03112017.pdf` (`2017-11-03`, eff `2017-11-13`) — **Demerger (`SUNDARMFIN`) & `BZ` Series (`SHILPI`):** `2` REM / `2` ADD (`4`)
11. `ind_prs10112017.pdf` (`2017-11-10`, eff `2017-11-20`) — **Demerger (`GAYAPROJ`):** `1` REM / `1` ADD (`2`)

## 3. Legacy Bhavcopy Schema Quality (All 20 Files)

Full metrics in `docs/PHASE_11_4_9_2017_BHAVCOPY_SCHEMA_AUDIT.csv`: **`0`** bad OHLC rows, **`0`** duplicate `(ISIN, series)` keys, **`0`** null/blank required fields.
