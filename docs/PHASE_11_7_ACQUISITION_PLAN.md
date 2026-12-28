# Phase 11.7 — Acquisition Plan

**Date:** `2026-12-28`  
**Budget:** `₹0` (official free NSE archives only)

## Priority & Workflow
1. **P0 — Inventory & Validate Existing Official Archives:** `128` already-archived official NSE CM bhavcopy ZIPs (`20` pilot sessions + `108` identity-evidence ZIPs) verified in place without moving or overwriting originals.
2. **P1 — Expected Session Ledger:** Built `2,474`-date calendar from verified Phase 11.6 official Nifty 500 TRI CSVs (`2017-01-02` → `2026-12-24`).
3. **P2 — Dual-Format Normalization:** `backend/app/shared/data/bhavcopy_normalizer.py` handles both `LEGACY_13COL` (`< 2024-07-08`) and `CM_UDIFF_34COL` (`>= 2024-07-08`), preserving all series distinctly.
4. **P3 — Reproducible Acquisition Module:** `backend/app/shared/data/nse_bhavcopy_acquisition.py` provides URL generation, atomic immutable writes, SHA-256 duplicate/conflict detection, ZIP integrity checks, ISIN-level coverage, and TRI alignment.
5. **P4 — Remaining Gap Acquisition (`2,346` sessions):** Bulk download via official `nsearchives.nseindia.com` endpoints in a network-enabled environment with respectful rate limiting, resuming incrementally into `data/raw/nse/daily_bhavcopy/YYYY/`.
