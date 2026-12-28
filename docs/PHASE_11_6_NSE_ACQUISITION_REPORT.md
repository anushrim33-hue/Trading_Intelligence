# Phase 11.6 — NSE Acquisition Report

**Date:** `2026-12-28`  
**Track:** A — Positional Only

## Current NSE Raw Coverage
- **20-session daily pilot (`2026-11-27` → `2026-12-24`):** `20` validated trading sessions (`56,009` clean `EQ` rows; `19` raw ZIPs in `data/raw/nse/` plus pilot CSV).
- **Identity-evidence bhavcopy archive (`2017–2026`):** `108` official NSE ZIP files preserved immutably under `data/raw/nse/identity_evidence/`.
- **Full 10-year daily OHLCV (`2,474` trading dates in `2017–2026`):** **`NOT_YET_ACQUIRED`**.
- **Schema boundary:** NSE transitioned from `LEGACY_13COL` (`cmDDMMMYYYYbhav.csv.zip`, `DD-MMM-YYYY`) to `CM_UDIFF_34COL` (`BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip`, `YYYY-MM-DD`) on **`2024-07-08`**.
- **Normalizer readiness:** `backend/app/shared/data/bhavcopy_normalizer.py` implemented and verified against real archived 2024 `LEGACY_13COL` and `CM_UDIFF_34COL` ZIPs.

## Constraints Honored
- No anti-bot or CAPTCHA bypass attempted.
- No commercial data purchased.
- No existing raw archive files modified or overwritten.
