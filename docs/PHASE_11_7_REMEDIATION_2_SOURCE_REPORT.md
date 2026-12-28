# Phase 11.7 — Remediation Round 2 Source Report

**Date:** `2026-12-28`

## Official Sources Investigated
| Source | URL | Findings |
| :--- | :--- | :--- |
| **NSE Historical Archive CDN (`nsearchives`)** | `https://nsearchives.nseindia.com` | **WORKING DIRECTLY FROM LOCAL WINDOWS MACHINE** (`BypassSandbox: true`). Serves both `LEGACY_13COL` (`< 2024-07-08`, `/content/historical/EQUITIES/YYYY/MMM/cmDDMMMYYYYbhav.csv.zip`) and `CM_UDIFF_34COL` (`>= 2024-07-08`, `/content/cm/BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip`). **Verified** via real downloads of `2017-01-02` (`1,692` clean rows, `0` quarantined) and `2024-07-08` (`2,815` clean rows, `0` quarantined) plus 5-day batch `2017-01-03..2017-01-09` (`5/5` verified). |
| **NSE All Reports Hub** | `https://www.nseindia.com/all-reports` | Official web portal hosting daily `CM-UDiFF Common Bhavcopy Final (zip)` (legacy CSV discontinued mid-2024). |
| **NSE Raw Data / Security-wise Archives** | `https://data.nseindia.com/raw-data` / Historical Security-wise Archives | Provides single-stock time series (`Security-wise Price volume & Deliverable position data`) via web portal; daily market-wide unadjusted OHLCV with `ISIN`, `SYMBOL`, `SERIES`, `OPEN`, `HIGH`, `LOW`, `CLOSE`, `VOLUME`, `TURNOVER` is provided by `nsearchives.nseindia.com` bhavcopy ZIPs. |

## Price Adjustment Status
- NSE daily bhavcopy prices are **unadjusted** (corporate-action adjustments still require a separate verified corporate-action ledger before model training).
