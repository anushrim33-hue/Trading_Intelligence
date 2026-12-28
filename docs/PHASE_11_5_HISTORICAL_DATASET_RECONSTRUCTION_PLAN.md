# Phase 11.5 — Historical Dataset Reconstruction Plan

**Project:** Trading Intelligence System (Track A — Positional Only)  
**Date:** `2026-12-28`

## Architecture & Pipeline
1. **Verified Anchor Snapshot (`AnchorSnapshot`):** Load an officially sourced, SHA-256-verified historical Nifty 500 constituent snapshot (ISIN-primary). **Currently `BLOCKED` at ₹0 budget.**
2. **Human-Reviewed Event Application (`reconstruct_historical_universe`):** Reuses `HistoricalUniverseRegistry`. Accepts **only** `EventReviewStatus.VERIFIED` events (`PENDING_REVIEW`, `REJECTED`, `CONFLICTED` skipped). Handles `ADDITION`, `REMOVAL`, and `REVOCATION` (`supersedes_event_id`) chronologically with half-open `[effective_from, effective_to)` intervals.
3. **Daily Market Data Integration:** Expand beyond the verified 20-session pilot (`2026-11-27` → `2026-12-24`, `56,009` clean `EQ` rows) using explicit Legacy 13-column and CM-UDiFF 34-column mappers (no `EQ`-only drop for `BE`/`BZ` constituents).
4. **Corporate Actions & Benchmark Alignment:** Separate corporate actions from membership events; align strictly to **Nifty 500 TRI** (never price index).
5. **Approved Positional Target Definition (Unchanged):**
   - Signal generated after close `t`
   - Entry at next session close `t+1`, exit at `t+21`
   - Stock return: `P(i,t+21) / P(i,t+1) - 1`
   - Benchmark return: `Nifty500_TRI(t+21) / Nifty500_TRI(t+1) - 1`
   - Excess return: `stock_return - benchmark_return`
6. **Zero model training or factor evaluation** until all blockers in `PHASE_11_5_TRAINING_READINESS_MATRIX.md` are resolved.
