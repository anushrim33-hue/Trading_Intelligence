# Phase 11 — Implementation Plan

**Status:** Awaiting explicit human approval before ingesting historical data or executing empirical validation.

---

## Execution Order (Once Approved & P0 Data Supplied)

### Stage 1 — Track A P0 Data Ingestion & Governance
1. Register approved vendor provenance metadata in PostgreSQL `data_catalog`.
2. Ingest Nifty 500 historical constituents (with `effective_from` / `effective_to` half-open intervals, incl. delisted tickers).
3. Ingest daily OHLCV + turnover + corporate actions into Track A Parquet partitions with `BarTimestampMode.DAILY_SESSION` / explicit `available_at`.
4. Ingest Nifty 500 TRI & Nifty 50 benchmarks.
5. Run Phase 1 validators, quarantine invalid rows, and produce dataset quality reports.
- **Gate:** Zero unrecorded missing sessions or look-ahead violations.

### Stage 2 — Track A P1 Fundamentals, Macro & Formula Sign-Off
1. Human review and sign-off of the 50 positional factor formulas currently marked `PROPOSED_PENDING_REVIEW`.
2. Ingest point-in-time fundamentals (preserving actual public filing dates) + India VIX & macro series.
3. Verify statutory transaction cost assumptions against current NSE/SEBI circulars.

### Stage 3 — Track A Empirical 50-Factor Research
1. Compute all available factors via existing `backend/app/positional/factors/` (specialist factors without feeds remain explicit `NOT_AVAILABLE`).
2. Evaluate coverage, missingness, cross-sectional distributions, IC, Rank IC, turnover, decay, correlation/redundancy.
3. Run chronological walk-forward validation (purged, embargoed, untouched 504-day final holdout) comparing against: Nifty 500 TRI, plain 12–1 momentum, and fixed-weight baseline.
4. Record every trial in the experiment ledger + persistent model governance (`APPROVED_FOR_PAPER_TRADING` requires explicit `ADMIN` approval; no auto-approval).

### Stage 4 — Track B Intraday Ingestion & Empirical Alpha Research (Isolated)
1. Ingest verified NSE holiday & special-session calendar.
2. Ingest licensed 1m / 5m OHLCV bars into Track B Parquet partitions (`Asia/Kolkata` → UTC, completed-bar enforcement).
3. Compute the 41 OHLCV-sufficient factors (`I01–I50`, excluding 9 specialist factors `I17–I20, I29–I33`).
4. Run session-aware walk-forward validation for 15/30/60m horizons (zero overnight contamination, next-bar execution, cost stress).

### Stage 5 — Dashboard Research Visibility
Add explicit data-verification badges distinguishing:
- `SOFTWARE VERIFIED`
- `DATA VERIFIED`
- `IN-SAMPLE RESULTS`
- `OUT-OF-SAMPLE RESULTS`
- `HOLDOUT RESULTS`
- `PAPER-TRADING APPROVED`

Add charts for real IC, factor decay, coverage, walk-forward curves, cost sensitivity, DSR, and PBO (only when backed by actual empirical runs).

---

## Stop Condition
**Do not start Stage 1 until the user approves this plan and supplies licensed historical data files/credentials.**
