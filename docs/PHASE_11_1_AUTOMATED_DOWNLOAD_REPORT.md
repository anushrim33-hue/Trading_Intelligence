# Phase 11.1 — Automated Download Report

**Date:** 2026-12-28  
**Scope:** Test download of **NSE `27-Nov-2026` CM-UDiFF Common Bhavcopy Final (zip)** + **NIFTY 500 TRI (`27-Nov-2026` to `24-Dec-2026`)**.  
**Status:** **SUCCESS** (no CAPTCHA, authentication, or anti-bot bypass used; both official public portals served downloads directly in the browser).

---

## 1. Downloads Attempted & Results

| Source | Target | Result | Saved Path | Size (bytes) | SHA-256 |
|---|---|---|---|---|---|
| NSE All Reports (`https://www.nseindia.com/all-reports` → `https://www.nseindia.in/all-reports#cr_equity_archives`) | `27-Nov-2026` CM-UDiFF Common Bhavcopy Final (zip) | **PASS** | `data/raw/nse/BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv.zip` | `209250` | `bcccf336c474fc1ba098a210dc13eba11a2d20f2b5cbc99ec1720ca4dddf7124` |
| Nifty Indices (`https://www.niftyindices.com/reports/historical-data`) | NIFTY 500 TRI `27-Nov-2026` → `24-Dec-2026` | **PASS** | `data/raw/nifty_indices/NIFTY_500_Historical_TR_27112026to24122026.csv` | `1040` | `6ae21fd90a2c2eb459907504c19d4a26c00d4c76c90d1ba9238ecb1dc92bfade` |

---

## 2. File Integrity & Validation Checks

### A. `BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv.zip`
- Archive member: `BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv`
- Total rows: `3,756` | Valid `EQ`-series rows: **`2,783`**
- Required 9 columns: **all present** (`missing=[]`)
- Unique `TradDt`: **`['2026-11-27']`**
- Missing values (`EQ`): **`0`**
- Duplicates on `(TradDt, TckrSymb, SctySrs)` / `(TradDt, ISIN)`: **`0` / `0`**
- Non-positive prices (`<= 0`): **`0`**
- Invalid OHLC relationships: **`0`**
- Negative or zero volumes: **`0` / `0`**

### B. `NIFTY_500_Historical_TR_27112026to24122026.csv`
- Columns: `['IndexName', 'Date', 'Total Returns Index', 'Net Total Return Index']`
- Rows: **`20`** (exact match to all 20 verified NSE trading sessions `2026-11-27` → `2026-12-24`)
- Missing values: **`0`** | Duplicate dates: **`0`**
- Cross-check `24 Dec 2026`: `38102.76` / `34970.34` (**exact match** with existing `data/raw/Nifty 500 TRI.csv`)
- `27 Nov 2026`: `38562.04` / `35435.25`

---

## 3. Dates Acquired vs. Remaining

- **NIFTY 500 TRI:** **20 / 20 acquired** (`2026-11-27` → `2026-12-24`).
- **NSE Bhavcopy:** **2 / 20 acquired** (`2026-11-27`, `2026-12-24`).
- **NSE Bhavcopy remaining (18 dates, NOT downloaded yet per stop rule):**
  `2026-11-30`, `2026-12-01`, `2026-12-02`, `2026-12-03`, `2026-12-04`, `2026-12-07`, `2026-12-08`, `2026-12-09`, `2026-12-10`, `2026-12-11`, `2026-12-14`, `2026-12-15`, `2026-12-16`, `2026-12-17`, `2026-12-18`, `2026-12-21`, `2026-12-22`, `2026-12-23`.

---

## 4. Safety & Preservation
- Existing validated `24-Dec-2026` files (`data/raw/NSE.zip`, `data/raw/Nifty 500 TRI.csv`) remain **completely untouched**.
- No DAT files substituted; no fabricated data; no models trained; no factor performance calculated.
- Note: Host browser security flagged a redirect origin (`https://www.nseindia.in`) after initial navigation; the file was delivered directly through the official NSE reports interface with zero CAPTCHA/auth bypass.
- **STOP:** Waiting for explicit approval before downloading the remaining 18 NSE bhavcopy ZIP files.
