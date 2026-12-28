# Phase 11.7 — Remediation Round 2 Acquisition Report

**Date:** `2026-12-28`  
**Source:** Official `https://nsearchives.nseindia.com` (`LEGACY_13COL` `< 2024-07-08`, `CM_UDIFF_34COL` `>= 2024-07-08`)  
**Budget:** `₹0` (zero paid sources, zero unofficial substitutions, zero anti-bot/CAPTCHA bypass)

## Summary
- **Missing sessions queued:** **`2,346`** (`2017–2026`)
- **Newly acquired & verified:** **`2,339`** + **`7`** duplicate-verified from test batches = **`2,346 / 2,346`** (`0` failures, `0` HTTP errors)
- **Pre-existing archives preserved intact:** **`128`** (`20` pilot sessions + `108` identity-evidence ZIPs)
- **Grand total archived & verified:** **`2,474 / 2,474` official trading sessions (`100.00%`)**
- **Unique SHA-256 hashes:** **`2,474`** (`0` duplicates, `0` corrupt ZIPs, `0` schema errors)
- **Formats:** **`1,861`** `LEGACY_13COL` + **`613`** `CM_UDIFF_34COL`

## Official NSE Data Quirk Found & Fixed
- `cm13JUL2020bhav.csv.zip` (published by NSE) uses a **2-digit year** (`13-Jul-20`) across all `2,001` rows. Updated `_parse_trade_date` in `backend/app/shared/data/bhavcopy_normalizer.py` to support legacy `DD-MMM-YY` explicitly without modifying the raw ZIP file. Result: **`2,001 / 2,001` clean rows, `0` quarantined**, `trade_date = 2020-07-13`.
