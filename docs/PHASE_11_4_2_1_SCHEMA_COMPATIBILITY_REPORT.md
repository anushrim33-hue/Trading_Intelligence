# Phase 11.4.2.1 — Legacy vs. CM-UDiFF Schema Compatibility Report

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Canonical column mapping between NSE's pre–July 8, 2024 **Legacy 13-column CSV** bhavcopy and post–July 8, 2024 **CM-UDiFF 34-column CSV** bhavcopy.  
**Rule:** Raw source archives are immutable; original column names and values are never overwritten.

---

## 1. Observed Source Formats in 2024 Archive

| Period | Format | Filename Pattern | Archive Member | Named Columns | Date Format | Verified Files |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Pre–2024-07-08 | `LEGACY` | `cmDDMMMYYYYbhav.csv.zip` | `cmDDMMMYYYYbhav.csv` | `13` (+ trailing empty `,`) | `DD-MMM-YYYY` (e.g. `27-MAR-2024`) | `cm27MAR2024bhav.csv.zip` (`2,729` rows), `cm28MAR2024bhav.csv.zip` (`2,716` rows) |
| Post–2024-07-08 | `UDIFF` | `BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip` | `BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv` | `34` | `YYYY-MM-DD` (e.g. `2024-09-27`) | `BhavCopy_NSE_CM_0_0_0_20240927_F_0000.csv.zip` (`2,899` rows), `BhavCopy_NSE_CM_0_0_0_20240930_F_0000.csv.zip` (`2,900` rows) |

---

## 2. Canonical Field Mapping Table

| Canonical Field | Legacy CSV Column (`cmDDMMMYYYYbhav.csv`) | CM-UDiFF CSV Column (`BhavCopy_NSE_CM_...csv`) | Normalization & Validation Notes |
| :--- | :--- | :--- | :--- |
| **`isin`** | `ISIN` | `ISIN` | Primary security identifier; strip whitespace; uppercase. Non-empty required for equity identity resolution. |
| **`symbol`** | `SYMBOL` | `TckrSymb` | Historical trading ticker; strip whitespace. Never used as sole primary key across dates. |
| **`series`** | `SERIES` | `SctySrs` | Equity settlement series (`EQ`, `BE`, `BZ`, `SM`, `ST`, etc.). **Important:** Do **not** filter strictly to `EQ` when resolving index constituents — ordinary equities temporarily trade in `BE` (see `PHASE_11_4_2_1_2024_ANOMALY_AUDIT.md`). |
| **`trade_date`** | `TIMESTAMP` | `TradDt` | Legacy requires parsing `DD-MMM-YYYY` → ISO `YYYY-MM-DD`. UDiFF is already ISO `YYYY-MM-DD`. Store timezone-aware session-close availability separately. |
| **`open`** | `OPEN` | `OpnPric` | Cast to float; validate `> 0` and OHLC consistency. |
| **`high`** | `HIGH` | `HghPric` | Cast to float; validate `high >= max(open, close, low)`. |
| **`low`** | `LOW` | `LwPric` | Cast to float; validate `low <= min(open, close, high)`. |
| **`close`** | `CLOSE` | `ClsPric` | Official closing price used for daily return calculation. |
| **`prev_close`** | `PREVCLOSE` | `PrvsClsgPric` | Previous session close (unadjusted reference only; corporate actions must still be applied separately). |
| **`volume`** | `TOTTRDQTY` | `TtlTradgVol` | Total traded share quantity (integer/numeric, `>= 0`). |
| **`turnover`** | `TOTTRDVAL` | `TtlTrfVal` | Total traded value in INR (float, `>= 0`). |
| *Trades (bonus)* | `TOTALTRADES` | `TtlNbOfTxsExctd` | Number of executed trades. |
| *Last price (bonus)* | `LAST` | `LastPric` | Last traded price (distinct from official closing price `close`). |

---

## 3. Format Differences & Edge Cases to Handle in Ingestion

1. **Trailing empty column in Legacy CSV:** `cm27MAR2024bhav.csv` and `cm28MAR2024bhav.csv` end every header line with a trailing comma (`...,TOTALTRADES,ISIN,`), producing an empty `''` header key in `csv.DictReader`. Readers must strip and ignore empty header keys.
2. **Additional metadata columns in CM-UDiFF:** CM-UDiFF adds `BizDt`, `Sgmt` (`CM`), `Src` (`NSE`), `FinInstrmTp` (`STK`, etc.), `FinInstrmId`, `FinInstrmNm`, `SttlmPric`, derivatives placeholders (`XpryDt`, `StrkPric`, `OptnTp`, `OpnIntrst`), `SsnId`, `NewBrdLotQty`, `Rmks`, and reserved fields (`Rsvd1`–`Rsvd4`). These must be preserved in raw archives even if omitted from canonical OHLCV tables.
3. **Debt / bond series sharing ticker symbols:** Both formats include corporate bonds/NCDs under the same `SYMBOL` / `TckrSymb` with different ISINs (e.g., `IREDA` has `EQ` `INE202E01016` alongside `N3`/`N6`/`N7` bond rows with `INE202E07...` ISINs). Equity identity resolvers must prioritize equity series (`EQ`, falling back to `BE`/`BZ` only when `EQ` is absent — never debt series `N*`, `Y*`, `GB`, `GS`, `TB`).
4. **Auto-detection rule:** Any future 2017–2023 bhavcopy loader must inspect headers explicitly (`"TckrSymb" in headers` → `UDIFF`; `"SYMBOL" in headers and "TIMESTAMP" in headers` → `LEGACY`; otherwise **fail closed**).

---

## 4. Compatibility Verdict

- **Status:** `COMPATIBLE_WITH_EXPLICIT_MAPPER`
- **All 11 required canonical fields** map 1-to-1 cleanly between `LEGACY` (13 columns) and `UDIFF` (34 columns) with zero data loss or guesswork.
- **No application code was modified** during this audit phase. Raw source files remain unmodified.
