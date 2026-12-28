# PHASE 11.10 — PLANNING PROPOSAL (PROPOSAL ONLY — NOT STARTED)

**Date:** `2026-12-28`  
**Status:** **PLANNING PROPOSAL ONLY** (awaiting explicit user approval before any implementation)  
**Prerequisite:** Phase 11.9 formally closed as `ACCEPTED WITH UPSTREAM DATA LIMITATIONS`

## Proposed Objective
Systematically close the highest-leverage upstream blockers while enabling **strictly quarantined, exploratory Track A statistical baselines** — without violating governance gates or enabling live trading.

## Proposed Workstreams

### 1. Pilot Human Review Execution (`25` Events First)
- Execute authentic, JWT-authenticated human review of the existing `25`-event pilot (`docs/PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv`, including both `REVOCATION` events and multi-year samples).
- Measure reviewer throughput, inter-check consistency, and disk PDF usability before scaling to the remaining `1,100` events.

### 2. Primary Corporate-Action Circular Acquisition (`41` `CRITICAL` ISIN Pairs)
- Target official NSE corporate-action circulars / issuer filings for the `41` `CRITICAL` ISIN transition pairs (starting with the pairs appearing inside Nifty 500 membership events, score `87/100`).
- Register every acquired PDF via `register_acquired_document(...)` (`DOWNLOADED_PENDING_REVIEW` — never auto-verified).
- Derive verified split/bonus/consolidation price-adjustment records only after primary-source confirmation.

### 3. Exploratory Track A Baseline Benchmarks (Strictly Labeled `UNADJUSTED_EXPLORATORY`)
- Add non-ML reference baselines (`historical mean`, `20D momentum`, `mean-reversion`, and `Nifty 500 TRI` benchmark) evaluated across the **24 verified chronological walk-forward folds** on `track_a_exploratory_unadjusted_v1`.
- Persist outputs in the existing `WorkspaceRepository` with full 5-fingerprint traceability and explicit `RESEARCH_READY_WITH_LIMITATIONS` banner (zero profitability claims, zero ML training on blocked adjusted datasets).

### 4. Track B Intraday Data Readiness (Optional Source Evaluation)
- Evaluate legitimate public/licensed historical 1m/5m Indian equity data providers (budget decision required).
- Keep `Track B` strictly **`BLOCKED`** until genuine intraday bars are acquired and audited.

### 5. Local Index Level Archives (Optional UI Enhancement)
- Optionally acquire official historical daily archives for **Nifty 50** and **Nifty Bank** so the trading terminal Market Summary Strip replaces `N/A (NO ARCHIVE)` with real archived levels.

## Strict Guardrails Carried Forward
- No fabricated evidence, human approvals, or prices.
- No premature ML training on `BLOCKED` datasets.
- No live broker integration or real-money execution.
- Stop and obtain explicit approval before starting implementation.
