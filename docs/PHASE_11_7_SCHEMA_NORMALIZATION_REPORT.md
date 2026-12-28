# Phase 11.7 — Schema Normalization Report

**Date:** `2026-12-28`  
**Module:** `backend/app/shared/data/bhavcopy_normalizer.py`

## Format Breakdown Across 128 Verified ZIPs
| Format | Files | Effective Regime |
| :--- | ---: | :--- |
| `LEGACY_13COL` | `98` | Pre-`2024-07-08` (`cmDDMMMYYYYbhav.csv.zip`, `DD-MMM-YYYY`) |
| `CM_UDIFF_34COL` | `30` | On/after `2024-07-08` (`BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip`, `YYYY-MM-DD`) |

## Canonical Schema & Field Retention
- Retains `trade_date`, `isin`, `symbol`, `series`, `open`, `high`, `low`, `close`, `prev_close`, `last_price` (where available), `vwap` (`None` where absent — `SttlmPric` is **not** mislabeled as VWAP), `volume`, `turnover`, `trades`, `source_format`, `source_file`, and `source_sha256`.
- Unknown schemas **fail closed** (`ValueError`).
- All series preserved distinctly (top series by clean row count): `EQ` (`233,480`), `BE` (`19,347`), `SM` (`18,018`), `GB` (`4,054`), `BZ` (`3,405`), `ST` (`2,780`), `GS` (`2,029`), `N6` (`1,444`), `N2` (`1,320`), `N4` (`1,017`).
