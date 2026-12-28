# Phase 11.9 — Walk-Forward Validation Report

**Date:** `2026-12-28`  
**Module:** `backend/app/research/walk_forward.py`  
**Split Policy:** `CHRONOLOGICAL_ONLY_NO_RANDOM_SPLIT`

## Supported Modes
- **Expanding Window:** Train starts at first trading date and expands by `step_days` each fold.
- **Rolling Window:** Fixed `train_days` window sliding forward by `step_days`.

## Default Parameters
- `train_days`: `756` (~3 years)
- `val_days`: `126` (~6 months)
- `test_days`: `126` (~6 months)
- `purge_days`: `20` (matches the 20-trading-day forward target horizon so zero overlapping labels cross boundaries)
- `step_days`: `126`

Every fold satisfies strict chronological inequality: `train_end < val_start < val_end < test_start < test_end`, and records the canonical dataset fingerprint `16946387d2ccdd7c9cfef1288e4e52a4099c0bcce5524b5b83c8db72d01523ed`.
