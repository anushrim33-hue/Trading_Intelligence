# Phase 11.9 — Final Independent Integrity Verification Audit

**Date:** `2026-12-28`  
**Audit Scope:** Independent semantic audit of fingerprints, mathematical audit of all 24 expanding & rolling walk-forward folds, live API verification, live browser verification, full regression suite, and production build.  
**Final Verdict:** **`PASS` (Integrity & Remediation Scope)** / **`CONDITIONAL PASS` (Overall Phase 11.9 — upstream Phase 11.8 human-review & corporate-action blockers remain open)**

---

## 1. Fingerprint Semantic Audit

| Field Name | SHA-256 | True Semantic Object | Materialized Artifact? |
| :--- | :--- | :--- | :--- |
| `source_data_fingerprint` | `16946387d2ccdd7c9cfef1288e4e52a4099c0bcce5524b5b83c8db72d01523ed` | Immutable Phase 11.8 source-data identity (`2,474` sessions, EQ unadjusted) | Yes (`nse_daily_eq_cache.parquet`) |
| `feature_configuration_fingerprint` | `c71322dfc053a6f63bc586a86a0b587cdbcf214c22f8459139b438b0e4577043` | Track A feature specification & lookback config (`track_a_daily_v1`, 26 features) | Config spec |
| `target_configuration_fingerprint` | `69b2b73cbafda73f8123e0763abd23243dd8950b350375341c3c3398190a82fe` | Track A target specification (`track_a_fwd20d_v1`, `horizon=20`, `threshold=0.0`) | Config spec |
| `research_dataset_exploratory_fingerprint` | `c2a85d5228f130a1a1afcff189c94122b56823dd11a34925db388332c43971bf` | **Dataset-definition fingerprint** for `track_a_exploratory_unadjusted_v1` | Built on demand (`POST /datasets/exploratory/build`) |
| `research_dataset_ml_fingerprint` | `22d84586de7cb19242b1b7788ef4baae8160a658207c667e4b8ce7cab32a5874` | **Dataset-definition specification fingerprint** *(NOT a materialized dataset — `BLOCKED`, `0` rows)* | **No (`BLOCKED`)** |
| `research_dataset_intraday_fingerprint` | `36d61ac3ed7df0ab7e78e911040194f72e43e3b64947bc46c83841bfbe03f154` | **Dataset-definition specification fingerprint** *(NOT a materialized dataset — `BLOCKED`, `0` rows)* | **No (`BLOCKED`)** |
| `validation_configuration_fingerprint` (expanding) | `e20a40495d6758381352ae94e99906dfae0e305eee821aa5c70bccb8d3a74973` | Expanding walk-forward config (`756/126/126`, `purge=20`) | Config spec |
| `validation_configuration_fingerprint` (rolling) | `71eaeed1abb305f2267dca22eda6f9273e4457723f065487318e7ce579f1b3b4` | Rolling walk-forward config (`756/126/126`, `purge=20`) | Config spec |

> **Semantic Clarification:** `research_dataset_ml_fingerprint` and `research_dataset_intraday_fingerprint` strictly identify their **dataset specifications/definitions** (`0` materialized observations, `BLOCKED`). They must not be interpreted as hashes of materialized training datasets.

All determinism, key-order invariance, and sensitivity assertions verified in `tests/test_phase11_9_remediation_fingerprints_and_purge.py`.

---

## 2. Independent Fold-by-Fold Walk-Forward Audit (`24 / 24` Folds Passed)

Verified against the actual NSE trading calendar (`NSE_TRADING_CALENDAR_TRI_2017_2026`, `2,474` sessions). Every single fold has **exactly `20` trading days** (`28–34` calendar days depending on weekends/holidays) of purge gap on both boundaries:

### Expanding Folds (`WF_EXPANDING_01` – `WF_EXPANDING_12`)
| Fold | Train Window | `train_target_end_max` | `val_start` (gap) | `val_target_end_max` | `test_start` (gap) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `WF_EXPANDING_01` | `2017-01-02..2020-01-23 (756d)` | `2020-02-19` | `2020-02-20` (`20td/28cd`) | `2020-09-22` | `2020-09-23` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_02` | `2017-01-02..2020-07-28 (882d)` | `2020-08-25` | `2020-08-26` (`20td/29cd`) | `2021-03-24` | `2021-03-25` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_03` | `2017-01-02..2021-01-25 (1008d)` | `2021-02-23` | `2021-02-24` (`20td/30cd`) | `2021-09-28` | `2021-09-29` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_04` | `2017-01-02..2021-07-30 (1134d)` | `2021-08-30` | `2021-08-31` (`20td/32cd`) | `2022-03-31` | `2022-04-01` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_05` | `2017-01-02..2022-02-01 (1260d)` | `2022-03-02` | `2022-03-03` (`20td/30cd`) | `2022-10-03` | `2022-10-04` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_06` | `2017-01-02..2022-08-03 (1386d)` | `2022-09-05` | `2022-09-06` (`20td/34cd`) | `2023-04-06` | `2023-04-10` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_07` | `2017-01-02..2023-02-06 (1512d)` | `2023-03-06` | `2023-03-08` (`20td/30cd`) | `2023-10-10` | `2023-10-11` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_08` | `2017-01-02..2023-08-10 (1638d)` | `2023-09-08` | `2023-09-11` (`20td/32cd`) | `2024-04-12` | `2024-04-15` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_09` | `2017-01-02..2024-02-13 (1764d)` | `2024-03-12` | `2024-03-13` (`20td/29cd`) | `2024-10-15` | `2024-10-16` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_10` | `2017-01-02..2024-08-19 (1890d)` | `2024-09-16` | `2024-09-17` (`20td/29cd`) | `2025-04-21` | `2025-04-22` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_11` | `2017-01-02..2025-02-14 (2016d)` | `2025-03-18` | `2025-03-19` (`20td/33cd`) | `2025-10-20` | `2025-10-21` (`20td`) | `FOLD_VALIDATED` |
| `WF_EXPANDING_12` | `2017-01-02..2025-08-21 (2142d)` | `2025-09-19` | `2025-09-22` (`20td/32cd`) | `2026-04-27` | `2026-04-28` (`20td`) | `FOLD_VALIDATED` |

### Rolling Folds (`WF_ROLLING_01` – `WF_ROLLING_12`)
All `12 / 12` rolling folds verified fixed `756d` training window, `20td` purge gaps (`28–34cd`), `train_target_end_max < val_start`, `val_target_end_max < test_start`, and `FOLD_VALIDATED`.

### Fail-Closed Verification
- `GET /api/v1/research/validation/folds?mode=expanding&purge_days=5` → `all_boundaries_verified: False`, `fold0_status: INVALID_INSUFFICIENT_PURGE`, `fold0_elig: BLOCKED`.

---

## 3. Verification Commands & Results

- **`python -m pytest -q`:** **`212 passed, 1 skipped, 0 failed`** (`21.12s`, `54` pre-existing warnings; `1` skipped is live host PostgreSQL already verified `9/9 + 2/2` in Phase 11.8.8).
- **`npm run build`:** **`PASS`** (`2,689` modules, `6.55s`, `0` errors).
- **Live Browser Verification (`http://127.0.0.1:5173/`):** **`PASS`** — `0` console errors, `0` HTTP `4xx`/`5xx`:
  - `Charts` TradingView terminal intact (`RELIANCE`, `249 / 2474` bars, `RSI 14: 30.82`, `47 / 47` watchlist).
  - `Research Overview` displays all 4 distinct fingerprints & exact badges (`RESEARCH_READY_WITH_LIMITATIONS`, `BLOCKED`, `BLOCKED`).
  - `Validation Workspace` displays both `Expanding` (`e20a...4973`) and `Rolling` (`71ea...3b4`) with `Boundaries Verified: YES` and all `FOLD_VALIDATED` badges.
  - `Dataset Explorer` shows `ML` and `Intraday` as `BLOCKED` (`0 / 0`).
  - `Experiment Registry` shows honest empty state (`0` experiments).
  - Fresh screenshot: `browser_evidence/639aef31-2f34-4eb7-bab0-923eeea34f4d/final_step_14.png`.

---

## 4. Remaining Limitations (Unchanged)
- `1,125 / 1,125` membership events remain `PENDING_HUMAN_REVIEW`.
- `41` ISIN transition pairs lack primary official circulars.
- `8,005 / 8,087` observed ISINs remain `NOT_YET_INVESTIGATED`.
- Zero genuine historical 1m/5m intraday feed exists locally (`Track B` `BLOCKED`).

**STOP:** No Phase 12 started, no models trained, no live trading enabled. Awaiting explicit user approval.
