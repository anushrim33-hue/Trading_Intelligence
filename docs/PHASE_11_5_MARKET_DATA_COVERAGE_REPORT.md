# Phase 11.5 — Market Data Coverage Report

**Date:** `2026-12-28`

## 1. Daily Stock OHLCV Coverage
- **Current clean pilot:** `20` trading sessions (`2026-11-27` → `2026-12-24`), **`56,009`** clean `EQ` rows (`data/manifests/pilot_20_sessions_manifest.json`), `0` errors.
- **Event-date identity archive (2017–2026):** `112` official NSE bhavcopy ZIPs across both **Legacy 13-column CSV** (2017 – Mar 2024) and **CM-UDiFF 34-column CSV** (Sep 2024 – 2026) — **`0` bad OHLC rows, `0` duplicate `(ISIN, series)` keys, `0` nulls** across all newly acquired 2017–2024 archives.
- **Full 10-year continuous daily OHLCV (~2,470 sessions):** **`NOT_YET_ACQUIRED` (`BLOCKED` for training)**.

## 2. Schema & Series Rules Verified
- Explicit Legacy ↔ CM-UDiFF canonical mapper documented (`PHASE_11_4_2_1_SCHEMA_COMPATIBILITY_REPORT.md`).
- Non-`EQ` series (`BE` and `BZ`) preserved across historical constituent evidence (`2017`: `NITINFIRE` [`BE`], `SHILPI` [`BZ`]; `2018`: `BRFL`, `JBFIND`; `2019`: `DEN`, `JETAIRWAYS`, `COFFEEDAY`; `2020`: `GAYAPROJ`, `IBULISL`, `JISLJALEQS`, `RELCAPITAL`; `2021`: `HEMIPROP`, `CGPOWER`, `HGS`, `PRAJIND`, `TTML`; `2022`: `BCG`, `PATANJALI`; `2024`: `HSCL`, `JAIBALAJI`, `SCHNEIDER`, `GET&D`, `PTCIL`).
