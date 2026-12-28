# Phase 11.6 — Corporate Action Source Report

**Date:** `2026-12-28`  
**Status:** **`NOT_YET_ACQUIRED_BULK_10_YEAR`**

## Findings
- Official NSE corporate-actions filings are publicly viewable, but bulk normalized 10-year (`2017–2026`) split, bonus, dividend, rights, merger, and demerger adjustment factors have **not yet been acquired**.
- Without verified adjustment factors, unadjusted bhavcopy prices **must not** be used to compute 20-day relative returns for model training.
- Existing Phase 11.5 schema status remains `PARTIAL_V1_0_0_PROPOSED_V1_1_0`.

## Carried-Over Open Defect
- **`TATACOFFEE` (`INE493A01027`) — NSE Circular `NSE/CML/60172` (`2024-01-09`, suspension w.e.f. `2024-01-15`):** **`MEDIUM` / `OPEN_DOCUMENTED`** (external PDF not yet locally archived).
