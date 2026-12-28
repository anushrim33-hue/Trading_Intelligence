# Phase 11.1 — 20 Trading Session Acquisition Checklist

**Date:** 2026-12-28  
**Track:** A — Positional Only  
**Window:** `2026-11-27` (Friday) → `2026-12-24` (Thursday) (**20 trading sessions**)  
**Existing Sample:** Session 1 (`2026-12-24`) validated in `docs/PHASE_11_1_FIRST_DATA_VALIDATION_REPORT.md` (originals preserved unmodified in `data/raw/`).

---

## 1. Exchange Calendar & Holiday Verification
- **Repo calendar note:** `backend/app/intraday/data/calendar.py` (`NSETradingCalendar`) is a configurable weekday calendar with **no embedded 2026 holiday table**.
- **Public NSE 2026 holiday check (Nov–Dec 2026):**
  - `2026-11-24` (Tuesday) — Prakash Gurpurb Sri Guru Nanak Dev *(before window)*
  - `2026-12-25` (Friday) — Christmas *(after window)*
- **Result:** All 20 weekdays from `2026-11-27` through `2026-12-24` are expected regular NSE equity trading sessions. Confirm against the official NSE holiday circular when downloading archives.

---

## 2. 20-Session Acquisition Checklist

| Session # | Trading Date | Day | NSE Bhavcopy Required | NIFTY 500 TRI Required | Acquisition Status |
|---|---|---|---|---|---|
| 1 | `2026-12-24` | Thursday | Yes (`data/raw/NSE.zip`) | Yes (`data/raw/Nifty 500 TRI.csv`) | **PILOT VALIDATED** |
| 2 | `2026-12-23` | Wednesday | Yes | Yes | PENDING |
| 3 | `2026-12-22` | Tuesday | Yes | Yes | PENDING |
| 4 | `2026-12-21` | Monday | Yes | Yes | PENDING |
| 5 | `2026-12-18` | Friday | Yes | Yes | PENDING |
| 6 | `2026-12-17` | Thursday | Yes | Yes | PENDING |
| 7 | `2026-12-16` | Wednesday | Yes | Yes | PENDING |
| 8 | `2026-12-15` | Tuesday | Yes | Yes | PENDING |
| 9 | `2026-12-14` | Monday | Yes | Yes | PENDING |
| 10 | `2026-12-11` | Friday | Yes | Yes | PENDING |
| 11 | `2026-12-10` | Thursday | Yes | Yes | PENDING |
| 12 | `2026-12-09` | Wednesday | Yes | Yes | PENDING |
| 13 | `2026-12-08` | Tuesday | Yes | Yes | PENDING |
| 14 | `2026-12-07` | Monday | Yes | Yes | PENDING |
| 15 | `2026-12-04` | Friday | Yes | Yes | PENDING |
| 16 | `2026-12-03` | Thursday | Yes | Yes | PENDING |
| 17 | `2026-12-02` | Wednesday | Yes | Yes | PENDING |
| 18 | `2026-12-01` | Tuesday | Yes | Yes | PENDING |
| 19 | `2026-11-30` | Monday | Yes | Yes | PENDING |
| 20 | `2026-11-27` | Friday | Yes | Yes | PENDING |

---

## 3. How to Obtain Matching Historical Data

### A. NIFTY 500 TRI (Single CSV for All 20 Dates)
1. Open `https://www.niftyindices.com/reports/historical-data`.
2. Select **Index Type:** Equity / Broad Market → **Index Name:** `NIFTY 500` → **Total Returns Index (TRI)**.
3. Set date range: **`27-Nov-2026` to `24-Dec-2026`**.
4. Download the single CSV unmodified into `data/raw/nifty_indices/`.

### B. Remaining 19 NSE Daily Equity Bhavcopies
1. Open `https://www.nseindia.com/all-reports`.
2. Under **Equities → Daily Reports / Archives**, download the **CM-UDiFF Common Bhavcopy Final** `.zip`/`.csv` for each pending session (`2026-11-27` through `2026-12-23`, 19 files).
3. Save originals **unmodified** inside `data/raw/nse/` (do **not** overwrite or move existing `data/raw/NSE.zip` or `data/raw/Nifty 500 TRI.csv`).

---

## 4. Preservation & Stop Rules
- Original files and `data/manifests/pilot_20261224_manifest.json` preserved unmodified.
- No data downloaded, fabricated, or modified; no models trained; no factor performance calculated.
- Stop after checklist creation and await manual supply of the remaining 19 sessions + 20-day TRI CSV.
