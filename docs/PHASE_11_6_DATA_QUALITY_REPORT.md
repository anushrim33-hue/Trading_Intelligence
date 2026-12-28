# Phase 11.6 — Data Quality Report

**Date:** `2026-12-28`

## Validation Checks Executed
| Dataset | Check | Result |
| :--- | :--- | :--- |
| Nifty 500 TRI (2017–2026, 10 CSVs) | Exact column headers (`Total Returns Index`) | **PASS** (10/10 files) |
| Nifty 500 TRI (2017–2026) | Duplicate trading dates | **PASS** (`0` duplicates across `2,474` dates) |
| Nifty 500 TRI (2017–2026) | Non-positive / invalid values | **PASS** (`0` invalid) |
| Nifty 500 TRI (2017–2026) | Null `Net Total Return Index` | **PASS** (`0` nulls) |
| Nifty 500 TRI (2017–2026) | Overlap vs 20-session pilot TRI CSV | **PASS** (`20/20` exact matches, `0` mismatches) |
| Bhavcopy Normalizer (`LEGACY_13COL` + `CM_UDIFF_34COL`) | Quarantine of bad OHLC, non-positive prices, negative vol/turnover, duplicates | **PASS** (tested on real 2024 ZIPs + synthetic cases) |
| Bhavcopy Normalizer | Fail-closed rejection of unknown schema | **PASS** |
| Raw Archive Immutability | Zero overwrites of original `data/raw/` files | **PASS** |
