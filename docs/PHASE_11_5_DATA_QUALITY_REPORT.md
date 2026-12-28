# Phase 11.5 — Data Quality Report

**Date:** `2026-12-28`

| Dataset | Scope | Files | Errors / Bad OHLC | Duplicate Keys | Nulls | Status |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Daily Pilot (`OHLCV`) | `2026-11-27` → `2026-12-24` | `20` | `0` | `0` | `0` | **PASS** (`56,009` `EQ` rows) |
| Benchmark (`Nifty 500 TRI`) | `2026-11-27` → `2026-12-24` | `1` | `0` | `0` | `0` | **PASS** (`20` rows) |
| Reconstitution Archive | `2017`–`2026` | `180` | `0` | `0` | `0` | **PASS** (`1,125` events, `0` hash mismatches) |
| Full 10-Yr Daily OHLCV | `2017`–`2026` (~2,470 sessions) | — | — | — | — | **BLOCKED** (not yet acquired) |
| Full 10-Yr Corporate Actions | `2017`–`2026` | — | — | — | — | **BLOCKED** (not yet acquired) |
