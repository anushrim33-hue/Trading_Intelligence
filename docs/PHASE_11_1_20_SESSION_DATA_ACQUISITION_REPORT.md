# Phase 11.1 — 20-Session Data Acquisition Report

**Date:** 2026-12-28  
**Track:** A — Positional Only  
**Window:** `2026-11-27` → `2026-12-24` (**20 consecutive NSE trading sessions**)  
**Pilot Acquisition Status:** **20 / 20 SESSIONS ACQUIRED & QUALITY-PASSED**  
**Full Historical Dataset Status:** **NOT `VERIFIED`** (20-session pilot only; multi-year history, historical Nifty 500 constituents, delisted securities, and corporate actions remain missing/blocked).

---

## 1. Summary Metrics
- **NSE CM-UDiFF Common Bhavcopy Final (zip):** `20 / 20` sessions acquired and validated (`18` newly downloaded + `2026-11-27` + existing `2026-12-24`).
- **NIFTY 500 TRI CSV:** `20 / 20` sessions acquired (`data/raw/nifty_indices/NIFTY_500_Historical_TR_27112026to24122026.csv`, SHA-256 `6ae21fd90a2c2eb459907504c19d4a26c00d4c76c90d1ba9238ecb1dc92bfade`).
- **Exact date-set match (NSE ↔ TRI):** **`True`** (`20` == `20`).
- **Total clean `EQ`-series rows:** **`56,009`** across 20 sessions.
- **Data quality errors across all 56,009 `EQ` rows:** `0` missing required values, `0` duplicates (`TradDt+TckrSymb+SctySrs` and `TradDt+ISIN`), `0` non-positive prices, `0` invalid OHLC relationships, `0` negative volumes, `0` zero volumes.
- **Failed dates:** None (`0`).
- **Compliance:** Zero CAPTCHAs/anti-bot controls bypassed; zero DAT or discontinued CSV reports substituted; existing `2026-12-24` originals preserved untouched; no models trained; no factors calculated.

---

## 2. Per-Session Validation & SHA-256 Manifest Table

| # | Trading Date | EQ Rows | Status | Issues (miss/dup/nonpos/ohlc/negv/zerov) | SHA-256 |
|---|---|---|---|---|---|
| 1 | `2026-11-27` | `2783` | **PASS** | `0/0/0/0/0/0` | `bcccf336c474fc1ba098a210dc13eba11a2d20f2b5cbc99ec1720ca4dddf7124` |
| 2 | `2026-11-30` | `2795` | **PASS** | `0/0/0/0/0/0` | `5f841ea34bd352e8d0f3f8efd58f6c62552de193740e2593cd8cd6a909f07e2c` |
| 3 | `2026-12-01` | `2791` | **PASS** | `0/0/0/0/0/0` | `4b6347249888278c4aada8927d466c95098bd3010eba1fc824706686a9fd521d` |
| 4 | `2026-12-02` | `2790` | **PASS** | `0/0/0/0/0/0` | `f65bd24e5805bd171214c68208f352ba1157ac6ad7a5c2ad4c224da3866ff8c` |
| 5 | `2026-12-03` | `2792` | **PASS** | `0/0/0/0/0/0` | `934552530dacbcbd0eda9609d648ddf0f06ca9f3ea6d52bfbf60b44a8647867a` |
| 6 | `2026-12-04` | `2787` | **PASS** | `0/0/0/0/0/0` | `cb12f47b2b9924e993f110fdf6434f67419f4dd9f7d62b0d4ea13a6cf9ec73d5` |
| 7 | `2026-12-07` | `2803` | **PASS** | `0/0/0/0/0/0` | `22eea73533f3a26eed104781781deada03ac7bbf9dda8b48606767b5589fd869` |
| 8 | `2026-12-08` | `2800` | **PASS** | `0/0/0/0/0/0` | `0211a00fc7d9f50dd6a9c48647a25d99082b2da96e84637361d9877dd8a5a201` |
| 9 | `2026-12-09` | `2797` | **PASS** | `0/0/0/0/0/0` | `aea91014301f689b99dc1b0001741c418d309ca625fbad19eb40d56ea02f5f3e` |
| 10 | `2026-12-10` | `2788` | **PASS** | `0/0/0/0/0/0` | `abfebd1f29d736f876f4dd2548cce77a16a0df60a023281998f41708c3cf9dfd` |
| 11 | `2026-12-11` | `2790` | **PASS** | `0/0/0/0/0/0` | `563078caadcc1ac311e12255c3f67e21085b52fa9ffc6c07c1ccf24722a188f4` |
| 12 | `2026-12-14` | `2804` | **PASS** | `0/0/0/0/0/0` | `aa7b0e399c0de9c881645c7f619a7ce7afda04904be33648188dc9d67a421375` |
| 13 | `2026-12-15` | `2803` | **PASS** | `0/0/0/0/0/0` | `6e81fc78cb52d325279e9b60a94e73b168f5961066afadba5b2be2b98e407bed` |
| 14 | `2026-12-16` | `2804` | **PASS** | `0/0/0/0/0/0` | `d2185b610a39f4ca1c5aeb6033b68610a16d6af9ba55c6d6f7e29ec7b526e0e4` |
| 15 | `2026-12-17` | `2808` | **PASS** | `0/0/0/0/0/0` | `b9405960c18a10d0a271023b1d9613bc3ef495a2cedf5f9aa35bc0ad9cb776d3` |
| 16 | `2026-12-18` | `2803` | **PASS** | `0/0/0/0/0/0` | `b0e849d3e139a776f24a950f6885b50b05e2f205a143d2a5282881aec1a43d5f` |
| 17 | `2026-12-21` | `2821` | **PASS** | `0/0/0/0/0/0` | `3be12fc8a4dfd2d93ea516b9eacde321d5faf8ba93a4a7663e02e63a22027278` |
| 18 | `2026-12-22` | `2819` | **PASS** | `0/0/0/0/0/0` | `2404cb8ba73cccc1ba7258f96da76a6465035739f9a7614c8d3b891241ad251e` |
| 19 | `2026-12-23` | `2817` | **PASS** | `0/0/0/0/0/0` | `87143fed8d1f0cfdc44fe97ddb7cc4d231dd5696ee14af0c7dbf75589e0a197f` |
| 20 | `2026-12-24` | `2814` | **PASS** | `0/0/0/0/0/0` | `cb5b55f2e820c7fe443af3c3f79848646e390c0313200d2c43e648cb04d8ee52` |

*(Full machine-readable manifest: `data/manifests/pilot_20_sessions_manifest.json`.)*

---

## 3. Remaining Unresolved Blockers Before Full Empirical Validation
1. **Multi-year history required** (20 sessions is a pilot only; not statistically sufficient for backtesting).
2. **Historical Nifty 500 constituents (incl. delisted)** — still `BLOCKED`.
3. **Corporate actions** (splits, bonuses, dividends, mergers, symbol changes) — still `MISSING`.
4. **Point-in-time fundamentals** (with actual public filing timestamps) — still `MISSING`.
