# Phase 11.6 — Daily OHLCV Coverage Report

**Date:** `2026-12-28`  
**Target Window:** `2017-01-02` → `2026-12-24` (`2,474` official NSE/TRI trading dates)

| Coverage Segment | Sessions Available | Percentage of 10-Yr Window | Status |
| :--- | ---: | ---: | :--- |
| Full continuous daily OHLCV pilot (`2026-11-27` → `2026-12-24`) | `20` | `0.81%` | **VERIFIED_PILOT** (`56,009` clean `EQ` rows) |
| Point-date identity-evidence bhavcopies (`2017–2026`) | `108` ZIPs | — | **ARCHIVED_IDENTITY_ONLY** (not continuous) |
| Remaining continuous daily sessions (`2017–2026`) | `~2,346+` missing | `~99%` gap | **`NOT_YET_ACQUIRED`** |

## Key Readiness Note
The dual-format normalizer (`backend/app/shared/data/bhavcopy_normalizer.py`) is ready to ingest both `LEGACY_13COL` (pre-`2024-07-08`) and `CM_UDIFF_34COL` (post-`2024-07-08`) daily archives once acquired.
