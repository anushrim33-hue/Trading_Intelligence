# Phase 11.7 — NSE Source Access Report (Remediated)

**Date:** `2026-12-28`

## Official Endpoints Documented
- **CM-UDiFF (`>= 2024-07-08`):** `https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip`
- **Legacy 13-Column (`< 2024-07-08`):** `https://nsearchives.nseindia.com/content/historical/EQUITIES/YYYY/MMM/cmDDMMMYYYYbhav.csv.zip`
- **Official Reports Portal:** `https://www.nseindia.com/all-reports`

## Live Access Probe Result (Sandbox)
- Probe command: `HEAD https://nsearchives.nseindia.com/content/historical/EQUITIES/2017/JAN/cm02JAN2017bhav.csv.zip`
- Observed error: **`The remote name could not be resolved: 'nsearchives.nseindia.com'`** (sandbox has no outbound DNS/network).
- No anti-bot bypass, CAPTCHA bypass, authentication workaround, or unofficial data substitution was attempted.

## Resumable Acquisition CLI Ready
- Added **`backend/app/shared/data/download_nse_bhavcopies.py`** to acquire the remaining **`2,346`** missing sessions from a permitted network environment (or via manual download from `https://www.nseindia.com/all-reports`).
- Example usage:
  ```bash
  python -m backend.app.shared.data.download_nse_bhavcopies --year 2024 --delay-seconds 1.0
  ```
