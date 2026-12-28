# Phase 11.9 — Fingerprint Integrity Remediation Report

**Date:** `2026-12-28`  
**Module Added:** `backend/app/research/fingerprints.py`

## Original Finding
The initial Phase 11.9 `dataset_engine.py` reused the Phase 11.8 immutable source-data fingerprint (`16946387d2ccdd7c9cfef1288e4e52a4099c0bcce5524b5b83c8db72d01523ed`) as the `dataset_fingerprint` for all three datasets and walk-forward folds.

## Corrected Fingerprint Architecture (Deterministic Canonical SHA-256)
| Identity | SHA-256 | Represents |
| :--- | :--- | :--- |
| `source_data_fingerprint` | `16946387d2ccdd7c9cfef1288e4e52a4099c0bcce5524b5b83c8db72d01523ed` | **Preserved unchanged** — immutable Phase 11.8 raw source archive identity. |
| `feature_configuration_fingerprint` | `c71322dfc053a6f63bc586a86a0b587cdbcf214c22f8459139b438b0e4577043` | Track A ordered feature specs, definitions, lookbacks, and `feature_set_version`. |
| `target_configuration_fingerprint` | `69b2b73cbafda73f8123e0763abd23243dd8950b350375341c3c3398190a82fe` | Track A target definitions, `horizon_days=20`, `outperf_threshold=0.0`, and `target_version`. |
| `research_dataset_exploratory_fingerprint` | `c2a85d5228f130a1a1afcff189c94122b56823dd11a34925db388332c43971bf` | Track A Exploratory Unadjusted dataset identity (links source + feature + target + policy). |
| `research_dataset_ml_fingerprint` | `22d84586de7cb19242b1b7788ef4baae8160a658207c667e4b8ce7cab32a5874` | Track A Adjusted/Survivorship-Safe ML dataset identity (`BLOCKED`). |
| `research_dataset_intraday_fingerprint` | `36d61ac3ed7df0ab7e78e911040194f72e43e3b64947bc46c83841bfbe03f154` | Track B Intraday specification identity (`BLOCKED`). |
| `validation_configuration_fingerprint` *(expanding, 756/126/126, purge=20)* | `e20a40495d6758381352ae94e99906dfae0e305eee821aa5c70bccb8d3a74973` | Walk-forward validation configuration identity. |

Zero volatile fields (no timestamps, UUIDs, temp paths, or PIDs) enter any hash.
