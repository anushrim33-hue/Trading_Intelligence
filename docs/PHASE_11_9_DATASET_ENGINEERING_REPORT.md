# Phase 11.9 — Dataset Engineering Report

**Date:** `2026-12-28`  
**Canonical Dataset Fingerprint:** `16946387d2ccdd7c9cfef1288e4e52a4099c0bcce5524b5b83c8db72d01523ed`

## Dataset Inventory

| Dataset ID | Track | Observations | Securities | Status | Reason / Limitations |
| :--- | :--- | ---: | ---: | :--- | :--- |
| `track_a_exploratory_unadjusted_v1` | `TRACK_A_POSITIONAL` | `4,373,387` | `3,758` | **`RESEARCH_READY_WITH_LIMITATIONS`** | Unadjusted raw NSE EQ EOD prices; `1,125` events pending human review; `41` ISIN transitions quarantined. |
| `track_a_ml_adjusted_survivorship_safe_v1` | `TRACK_A_POSITIONAL` | `0` | `0` | **`BLOCKED`** | Pending human approvals (`1,125`), unresolved ISIN transitions (`41`), uninvestigated CA ISINs (`8,005 / 8,087`). |
| `track_b_intraday_15m_30m_60m_v1` | `TRACK_B_INTRADAY` | `0` | `0` | **`BLOCKED`** | Zero genuine historical 1m/5m intraday data exists locally; synthetic candles prohibited. |

## Raw Source Immutability & Traceability
Every generated row carries `source_dataset = "nse_daily_eq_cache.parquet"`, `feature_set_version = "track_a_daily_v1"`, `target_version = "track_a_fwd20d_v1"`, `eligibility_status`, and `dataset_fingerprint`.
