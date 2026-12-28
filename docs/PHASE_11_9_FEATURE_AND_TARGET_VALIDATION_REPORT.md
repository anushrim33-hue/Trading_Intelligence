# Phase 11.9 — Feature & Target Validation Report

**Date:** `2026-12-28`  
**Feature Set Version:** `track_a_daily_v1` (`26` daily features)  
**Target Version:** `track_a_fwd20d_v1` (`20`-trading-day horizon)

## Track A Feature Groups (`26` PIT-Safe Features)
- **Price & Return (11):** `ret_1d`, `ret_5d`, `ret_10d`, `ret_20d`, `ret_60d`, `vol_20d`, `downside_vol_20d`, `gap_pct`, `hl_range_pct`, `dist_high_20d`, `dist_low_20d`.
- **Trend (6):** `sma_10_ratio`, `sma_20_ratio`, `sma_50_ratio`, `sma_100_ratio`, `sma_200_ratio`, `sma_20_50_cross`.
- **Momentum (4):** `rsi_14`, `macd`, `macd_signal`, `macd_hist`.
- **Volume (2):** `rel_vol_20d`, `vol_chg_1d`.
- **Market-Relative vs Nifty 500 TRI (3):** `rel_ret_20d_vs_tri`, `corr_60d_vs_tri`, `beta_60d_vs_tri`.

All features are strictly backward-looking; insufficient lookbacks emit `NaN` (never zero-filled or forward-filled from future observations).

## Target Definitions (`7` Total)
- **Track A (`4`):** `fwd_ret_20d`, `bench_fwd_ret_20d`, `rel_ret_20d`, `outperf_label_20d` (threshold `> 0.0`, research label only — NOT BUY/SELL).
- **Track B (`3` — `BLOCKED`):** `intraday_fwd_15m`, `intraday_fwd_30m`, `intraday_fwd_60m`.

Incomplete trailing `20` trading days per security have `target_complete = False` and `outperf_label_20d = NaN`.
