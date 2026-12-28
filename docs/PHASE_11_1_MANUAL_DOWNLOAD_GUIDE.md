# Phase 11.1 — Manual Data Acquisition Guide (Track A, INR 0)

**Status:** Ready for manual downloads — **NO files downloaded yet, NO dataset marked `VERIFIED`.**  
**Raw Data Rule:** Never rename, edit, overwrite, or delete original files placed inside `data/raw/`.

---

## 1. Existing Data Workspace

| Path | Purpose |
|---|---|
| `data/raw/nse/` | Original NSE daily equity bhavcopy / price-volume CSV or ZIP files |
| `data/raw/nifty_indices/` | Original Nifty 500 TRI historical CSV files |
| `data/raw/corporate_actions/` | Original corporate-action archives (optional for pilot) |
| `data/raw/macro/` | Original RBI DBIE files (optional for pilot) |
| `data/staging/` | Normalized intermediate files prior to validation |
| `data/processed/positional/` | Validated Parquet partitions (Track A only) |
| `data/manifests/` | File registration manifests and SHA-256 checksum records |
| `data/validation/` | Data quality validation reports |
| `data/quarantine/` | Rejected/invalid records (never silently dropped or fabricated) |

---

## 2. Exact Manual Download Instructions

### A. NSE Daily Equity Bhavcopy (Pilot: 20 consecutive trading sessions)
1. Open `https://www.nseindia.com/all-reports` in a standard web browser.
2. Under **Equities → Daily Reports / Archives**, locate the **Bhavcopy** (CM-UDiFF Common Bhavcopy Final or Security-wise Price Volume archive).
3. Download 20 consecutive trading-session files (original `.csv` or `.csv.zip`).
4. Save each file **unmodified** with its **exact original filename** into:
   ```text
   data/raw/nse/
   ```
5. Record the download UTC timestamp and source page URL for each file.

### B. Nifty 500 TRI Historical Values (Matching 20 trading sessions)
1. Open `https://www.niftyindices.com/reports/historical-data` in a standard web browser.
2. Select:
   - **Index Type:** Equity / Broad Market
   - **Index Name:** `NIFTY 500`
   - **Report Type:** **Total Returns Index (TRI)** *(verify it is TRI, not Price Return)*
   - **Date Range:** Match the exact 20 trading sessions downloaded from NSE above.
3. Click **Submit** and download the CSV file.
4. Save the file **unmodified** with its **exact original filename** into:
   ```text
   data/raw/nifty_indices/
   ```

---

## 3. Required File Formats & Column Checklist

### Supported Formats (Reject Others)
- **Accepted:** `.csv`, `.zip` (containing `.csv`), `.parquet`
- **Rejected:** `.pdf`, `.html`, `.xls` (legacy binary without explicit review), unknown/corrupt extensions

### NSE Daily Equity Bhavcopy Checklist
- [ ] Security symbol / ticker identifier (and series, e.g., `EQ`)
- [ ] Trading date (`Asia/Kolkata` session date)
- [ ] `OPEN`, `HIGH`, `LOW`, `CLOSE` (positive, finite, `LOW <= OPEN, CLOSE <= HIGH`)
- [ ] Volume / traded quantity (non-negative)
- [ ] Turnover / traded value (where supplied)
- [ ] No duplicate `(symbol, date)` rows
- [ ] No silently zero-filled missing prices

### Nifty 500 TRI Checklist
- [ ] Explicitly confirmed as **Total Returns Index (TRI)** (dividends reinvested)
- [ ] Trading date matching all 20 NSE equity sessions
- [ ] Index closing value (positive, finite)
- [ ] No duplicate dates

---

## 4. Manifest Registration & SHA-256 Checksum Workflow

After placing downloaded files into `data/raw/nse/` and `data/raw/nifty_indices/`:

1. **Compute SHA-256 checksums** (PowerShell, read-only — does not modify files):
   ```powershell
   Get-FileHash -Algorithm SHA256 data\raw\nse\* | Select-Object Hash, Path
   Get-FileHash -Algorithm SHA256 data\raw\nifty_indices\* | Select-Object Hash, Path
   ```
2. **Record in `data/manifests/` and update `docs/PHASE_11_1_DATA_MANIFEST.md`:**
   - Original filename (exact)
   - Relative path under `data/raw/`
   - File size (bytes) and format (`.csv` / `.zip`)
   - SHA-256 hash (lowercase hex)
   - Official source URL
   - UTC download timestamp
   - Date coverage (`start_date` → `end_date`)
   - Row count & missing-value count
   - Applicable terms of use / license notes
3. **Validation Gate (Before Marking `VERIFIED`):**
   - Verify source metadata & date coverage match the pilot target (5 securities × 20 sessions + matching Nifty 500 TRI).
   - Reject unknown or unsupported formats into `data/quarantine/`.
   - Never fabricate or interpolate missing market values.
   - Only change dataset status from `BLOCKED` / `MISSING` → `VERIFIED` after actual files have been inspected and validated.

---

## 5. Stop Condition
Do not scrape restricted websites, do not invent missing data, do not train models, and do not compute factor performance. Wait until the user supplies the downloaded files inside `data/raw/`.
