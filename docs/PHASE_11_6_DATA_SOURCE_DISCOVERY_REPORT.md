# Phase 11.6 — Data Source Discovery Report

**Date:** `2026-12-28`  
**Track:** A — Positional Only (`2017–2026`)  
**Budget:** `₹0` (free official public sources only)

## Evaluated Official Sources
| Dataset | Official Source | Free Access Status | Notes |
| :--- | :--- | :--- | :--- |
| Nifty 500 Total Returns Index (TRI) | `https://www.niftyindices.com/reports/historical-data` | **ACQUIRED (2017–2026)** | Max 1-year range per query; downloaded as 10 consecutive yearly CSVs (`2,474` trading dates, `0` duplicates). |
| NSE Daily Equity Bhavcopy (`LEGACY_13COL` / `CM_UDIFF_34COL`) | `https://www.nseindia.com/all-reports` | **PARTIAL (20-session pilot + 108 identity-evidence ZIPs)** | Full `~2,474`-session 10-year bulk archive not yet acquired; requires safe rate-limited acquisition. Schema switched `2024-07-08`. |
| Nifty 500 Reconstitution Circulars | `https://www.niftyindices.com/press-release` | **ARCHIVED (2017–2026)** | `74` PDF files archived (`1,125` change events, all `PENDING_REVIEW`). |
| Historical Nifty 500 Anchor Snapshot | `niftyindices.com` (paid Data Subscription) | **BLOCKED (₹0 budget)** | Free portal exposes current daily constituents only; historical snapshot requires paid license (`indices@nseids.co.in`). |
| Historical Corporate Actions (bulk 2017–2026) | `https://www.nseindia.com/companies-listing/corporate-filings-actions` | **NOT_YET_ACQUIRED** | Free public viewing available; full 10-year normalized split/bonus/dividend/demerger adjustment ledger pending. |
