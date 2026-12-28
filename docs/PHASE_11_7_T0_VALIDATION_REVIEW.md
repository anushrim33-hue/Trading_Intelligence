# Phase 11.7 — T0 Series Validation Review (Remediation Round 2)

**Date:** `2026-12-28`  
**Authoritative Source:** Official NSE Circular on Optional T+0 Rolling Settlement (`nseindia.com` — Series `T0`, Settlement Type `0`)

## Official NSE `T0` Methodology (Confirmed)
1. **No Independent Closing Price:** NSE explicitly **does not compute a separate closing price or VWAP** for `T0` securities during the closing session.
2. **Inherited `T+1` Close:** The published `CLOSE` / `ClsPric` for every `T0`-series record in the regular daily bhavcopy is **directly inherited from the corresponding `T+1` (`EQ`) settled security's closing price**.
3. **Price Bands & Isolation:** `T0` trades start with a dynamic `±1%` price band based on the previous `T+1` close (recalibrated by `±0.5%` steps) and are **excluded** from headline index (e.g., Nifty 50 / Nifty 500) and derivative settlement computations.
4. **No Separate Bhavcopy:** `T0` records are embedded inside the standard daily bhavcopy under `SERIES = T0` / `SctySrs = T0`.

## Classification of All 13 Previously Quarantined Rows
| Classification | Count | Explanation |
| :--- | ---: | :--- |
| **`VALID_UNDER_NSE_T0_RULE_INHERITED_T1_CLOSE`** | **`13`** | `100%` of the 13 quarantined rows (`8` on `2024-03-28`, `1` on `2025-03-28`, `1` on `2025-09-29`, `3` on `2025-09-30`) have `series = T0` and low `T0` volume (`1`–`2,500`). Their `CLOSE` reflects the official `T+1` (`EQ`) closing price, which legitimately can lie outside the sparse `T0` intraday `[LOW, HIGH]` range. |
| **Genuinely corrupt `EQ` / `BE` / `BZ` / other rows** | **`0`** | Zero OHLC violations across all non-`T0` series. |

## Policy Decision
- **Raw values preserved unmodified** (no auto-repair).
- `T0` records remain isolated from `EQ` factor/return calculations and should be flagged explicitly rather than treated as corrupt data.
- Full original values remain archived in [`PHASE_11_7_QUARANTINED_ROWS_AUDIT.json`](PHASE_11_7_QUARANTINED_ROWS_AUDIT.json).
