# Phase 11.6 — Ingestion Implementation Report

**Date:** `2026-12-28`

## Implemented Modules
1. **`backend/app/shared/data/bhavcopy_normalizer.py`**
   - Supports both **`LEGACY_13COL`** (pre-`2024-07-08`) and **`CM_UDIFF_34COL`** (post-`2024-07-08`) NSE daily equity bhavcopy formats.
   - Auto-detects schema from headers and **fails closed** (`ValueError`) on unrecognized schemas.
   - Preserves `EQ`, `BE`, `BZ`, and all other security series distinctly.
   - Quarantines rows with explicit reasons (`missing_required_identifier`, `invalid_trade_date`, `invalid_numeric_field`, `non_positive_price`, `invalid_ohlc_relationship`, `negative_volume_or_turnover`, `duplicate_isin_date_series`).
   - Attaches provenance (`source_format`, `source_file`, `source_sha256`) to every canonical row.
   - Never modifies raw source files.

2. **`tests/test_phase11_6_bhavcopy_normalizer.py`**
   - 3 tests validating real archived 2024 legacy (`cm27MAR2024bhav.csv.zip`) & CM-UDiFF (`BhavCopy_NSE_CM_0_0_0_20240927_F_0000.csv.zip`) ZIPs, synthetic quarantine rules, and unknown-schema fail-closed behavior.
