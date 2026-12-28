# Phase 11.6 — Security Coverage Report

**Date:** `2026-12-28`

## Status Summary
- **Primary identifier:** `ISIN` (never merged by ticker symbol alone).
- **20-session pilot identity records:** `2,887` reconciled records preserved from Phase 11.2 (`BOSCHLTD`, `INTERARCH`, `KAPSTON`, `SPAL` kept as separate unresolved multi-ISIN cases).
- **10-year (`2017–2026`) Nifty 500 reconstitution events:** `1,125` events archived with `108` NSE identity-evidence ZIPs and `74` official PDFs; **`1,125 / 1,125` remain `PENDING_REVIEW`** (`0` approved, `0` accepted into `HistoricalUniverseRegistry`).
- **Historical anchor constituent snapshot:** **`BLOCKED`** (no free historical Nifty 500 snapshot archive available under `₹0` budget).
- **Series handling:** `bhavcopy_normalizer.py` preserves `EQ`, `BE`, `BZ`, and all other series distinctly without silent dropping or merging.
