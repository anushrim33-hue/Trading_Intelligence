# Phase 11.8.16 — Primary Corporate-Action Evidence Resolution Report

**Date:** `2026-12-28`  
**Audit Script:** `scripts/audit_phase11_8_16_transitions.py`  
**Output Ledger:** `data/manifests/phase_11_8_16_isin_transitions_audit.json`  
**Scope:** All `41` unresolved same-issuer ISIN transition pairs

## Summary Results
- **Total transition pairs audited:** `41 / 41`
- **Both old & new ISIN EQ legs observed in NSE Parquet archive (`2016-12-30` → `2026-12-23`):** **`41 / 41`**
- **Primary corporate-action circulars archived locally:** `0 / 41` (`NOT_FOUND_LOCALLY`)
- **Final pair status:** **`41 / 41` `UNRESOLVED_PRIMARY_CIRCULAR_PENDING`** (`acquisition_status = INSUFFICIENT_EVIDENCE`, `evidence_confidence = EXCHANGE_OBSERVED_ONLY`)

## Key Finding (Why Exchange Data Alone Is Not Sufficient)
Across the observed pairs (e.g., `TR_001_JSWSTEEL` `1.0061`, `TR_002_NAVINFLUOR` `1.0022`, `TR_003_IGL` `1.0066`, `TR_004_BEL` `1.0048`, `TR_005_CANFINHOME` `1.0076`, `TR_007_YESBANK` `0.9993`, `TR_008_SUNTECK` `1.0000`), the ratio `new_first_open / old_last_close` sits near `1.0` because historical NSE bhavcopies already reflect post-event face-value/restructuring pricing on the transition boundary or par-value ISIN replacement.

Therefore, **no adjustment factor is invented or guessed** from bhavcopy price ratios. Every pair remains explicitly quarantined (`INSUFFICIENT_EVIDENCE`) until official NSE corporate-action circulars or issuer notices are downloaded, hashed, and human-verified.

## Strict Restrictions Honored
- Zero fabricated circulars, URLs, or adjustment ratios.
- Zero false promotion to `PRIMARY_SOURCE_CONFIRMED`.
- Original Phase 11.8.4 manifests preserved untouched.
