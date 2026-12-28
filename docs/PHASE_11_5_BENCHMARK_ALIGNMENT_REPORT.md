# Phase 11.5 — Benchmark Alignment Report (`Nifty 500 TRI`)

**Date:** `2026-12-28` | **Status:** **`PARTIAL` (20-session pilot verified; 10-year history not yet acquired)**

- **Official Benchmark:** **Nifty 500 Total Returns Index (TRI)** (`data/raw/nifty_indices/NIFTY_500_Historical_TR_27112026to24122026.csv`, SHA-256 `6ae21fd90a2c2eb459907504c19d4a26c00d4c76c90d1ba9238ecb1dc92bfade`).
- **20-session pilot verification (`2026-11-27` → `2026-12-24`):** `20` rows, `0` missing values, `0` duplicate dates, exact 1-to-1 alignment with the 20 NSE bhavcopy dates.
- **Rules preserved:** Never mix Price Return Index (PRI) with TRI; never forward-fill missing TRI observations silently; target aligned to `Nifty500_TRI(t+21) / Nifty500_TRI(t+1) - 1`.
- **Gap:** Full 10-year (2017–2026) official Nifty 500 TRI daily series is still required before model training.
