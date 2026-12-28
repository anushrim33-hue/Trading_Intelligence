# PHASE 11.10 — RESEARCH ELIGIBILITY SPECIFICATION

**Date:** `2026-12-28`  
**Mode:** **PLANNING ONLY** (extends existing `eligibility.py` without changing Phase 11.9 behavior)

## Separate Eligibility Matrix by Research Class

| Research Class | Mandatory Gates | Allowed Statuses | Current Status (Pre-11.10) |
| :--- | :--- | :--- | :--- |
| **1. Exploratory Daily Research** (`track_a_exploratory_unadjusted_v1`) | Valid NSE EOD OHLCV archive (`2,474` sessions); PIT-safe backward features; explicit `UNADJUSTED` label; no live/profitability claims | `RESEARCH_READY_WITH_LIMITATIONS` or `RESEARCH_READY` | **`RESEARCH_READY_WITH_LIMITATIONS`** |
| **2. Survivorship-Safe ML Training** (`track_a_ml_adjusted_survivorship_safe_v1`) | **100% of required historical universe membership events** human-approved (`0` `PENDING_REVIEW` in target window); valid anchor reconciliation; PIT-verified `available_at <= as_of`; `24/24` walk-forward folds `FOLD_VALIDATED` | `RESEARCH_READY` only (otherwise **`BLOCKED`**) | **`BLOCKED`** (`1,125` pending) |
| **3. Corporate-Action-Adjusted Research** | Verified primary circular SHA-256 + human sign-off for every split/bonus/consolidation/demerger affecting included ISINs; `0` unresolved ISIN transitions among included securities; uninvestigated ISINs explicitly excluded or quarantined | `RESEARCH_READY` (strict subset) or `QUARANTINED` (per ISIN) | **`BLOCKED`** (`41` pairs, `8,005` uninvestigated) |
| **4. Intraday Research (Track B: 15m/30m/60m)** | Genuine licensed historical 1m/5m bars; exchange-native timestamps; Phase 5 completeness & PIT audit; zero synthetic interpolation | `RESEARCH_READY` only (otherwise **`BLOCKED`**) | **`BLOCKED`** (no intraday feed) |

## Explicit Exclusion & Disclosure Rule
Whenever a subset dataset (e.g., human-approved Nifty 500 window or Tier 1–2 CA-verified ISINs) is generated, it must record:
- Exact included vs excluded security counts and reasons.
- Explicit universe/date scope (never extrapolate a partial verified window to the full 10-year window).
- Distinct `source_data_fingerprint`, `materialized_dataset_fingerprint` (content hash), `feature_configuration_fingerprint`, `target_configuration_fingerprint`, and `validation_configuration_fingerprint`.
