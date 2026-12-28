# Phase 11.8.1 — Independent ISIN & Hash Verification

**Date:** `2026-12-28`

## Hash Re-Verification
- **`8 / 8`** original `indices_data<MMM><YYYY>.zip` SHA-256 hashes independently recomputed: **`PASS` (`0` mismatches)**.
- **`8 / 8`** inner `NIFTY 500` PDF SHA-256 hashes independently recomputed: **`PASS` (`0` mismatches)**.

## `2016-12-30` Official Bhavcopy Acquisition & Exact-Date Check
- **Downloaded:** `data/raw/nse/daily_bhavcopy/2016/cm30DEC2016bhav.csv.zip` (`61,159` bytes, SHA-256 `c96736c70bf09c724ffc47eb4764da155f300c15970f90661eb43b64543e9175`) from `https://nsearchives.nseindia.com/content/historical/EQUITIES/2016/DEC/cm30DEC2016bhav.csv.zip`.
- **Exact-date check (unfiltered across all series):** `486 / 501` matched uniquely; `15` symbols shared multi-series rows (e.g., debt/NCD series under the same symbol). Conservatively retained `2016-12-30` as **`PARTIAL_IDENTITY_REVIEW_NEEDED`** rather than auto-promoting it.

## Exact-Date Status Across All `8` Snapshots
- **`7 / 8` `VERIFIED_ANCHOR`** (`2017-01-31` → `2022-03-31`)
- **`1 / 8` `PARTIAL_IDENTITY_REVIEW_NEEDED`** (`2016-12-30`)
