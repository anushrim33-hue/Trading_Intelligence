# Phase 11 — Data Source Evaluation (Indian Equities)

**Important:** No restricted data has been scraped, no authentication bypassed, no API endpoints invented, and no subscriptions purchased. This document catalogs legitimate licensing categories for human procurement review. Pricing and commercial licensing terms must be confirmed directly with each vendor.

---

## 1. Required Datasets Overview

| Priority | Dataset | Track | Required History | Purpose |
|---|---|---|---|---|
| P0 | Nifty 500 historical constituents (incl. additions/removals/delistings) | A | 10+ years | Survivorship-bias-free universe |
| P0 | Daily stock OHLCV + turnover (incl. delisted symbols) | A | 10+ years | Price factors & execution simulation |
| P0 | Corporate actions (splits, bonuses, dividends, mergers, symbol changes) | A | 10+ years | Adjustments & continuity |
| P0 | Nifty 500 TRI & Nifty 50 daily benchmarks | A | 10+ years | Excess-return target (`t+1` to `t+21`) & baselines |
| P1 | Point-in-time fundamentals (with filing/public-release timestamps) | A | 10+ years | Factors `F02–F15`, `F38` |
| P1 | India VIX & macro indicators (RBI/G-Sec yields, USD/INR) | A | 10+ years | Factors `F41`, `F43`, regimes |
| P1 | Verified NSE holiday & special-session calendar (e.g., Muhurat) | A & B | 10+ years | Calendar validation & session integrity |
| P2 | Historical 1m & 5m OHLCV bars (liquid Nifty 100/200) | B | 3–5+ years | 41 OHLCV-sufficient intraday factors & 15/30/60m labels |
| P3 | Specialist feeds (options chain IV/OI, SLB, short interest, insider classification, earnings transcripts, credit spreads, L2 order book) | A & B | Varies | `F31–F37, F39, F40, F42` and `I17–I20, I29–I33` |

---

## 2. Legitimate Vendor Categories

### A. Official Exchange Data Products (NSE Data & Analytics / DotEx)
- **Coverage:** Authoritative historical EOD OHLCV, corporate actions, bhavcopy archives, historical indices & TRI, and licensed intraday/tick products.
- **Access:** Licensed SFTP / download portals / authorized vendor redistribution agreements.
- **Licensing / Commercial:** Strict redistribution and commercial-use terms; separate licenses for personal research vs commercial display/execution.
- **Strengths:** Gold-standard exchange provenance, official TRI and corporate actions, highest defensibility for point-in-time audits.
- **Limitations:** Pricing and onboarding require direct commercial inquiry; some historical intraday/order-book archives carry substantial licensing fees.

### B. Licensed Market-Data Vendors (Indian Equities)
- **Examples of categories:** Authorized NSE data redistributors providing historical EOD, corporate-action-adjusted series, intraday 1m/5m archives, and index constituents (e.g., institutional data vendors such as Refinitiv/LSEG, Bloomberg, S&P Capital IQ, FactSet, or Indian licensed vendors such as Global Datafeeds, TrueData, TickerPlant, Accord Fintech / CMIE Prowess for fundamentals).
- **Fundamental PIT note:** **CMIE Prowess** and institutional filing databases are typically required to get true announcement/filing dates (not just fiscal period end dates) and delisted securities.
- **Licensing / Commercial:** Verify explicitly whether **point-in-time filing dates**, **delisted securities**, and **historical index constituent membership** are included — many retail APIs omit these and introduce severe survivorship bias!
- **Pricing:** Not publicly standardized across tiers; confirm directly with vendor before procurement.

### C. Official Public Macro & Index Reference Data
- **RBI DBIE / CCIL:** Policy rates, G-Sec yields, FX reference rates (subject to respective terms of use).
- **NSE Indices official disclosures:** Benchmark index methodology & TRI history (verify permitted programmatic usage and terms before automated ingestion).

---

## 3. Data Acceptance Checklist (Mandatory Before Ingestion)
Any candidate vendor dataset must pass these checks before entering `data/raw/`:
1. **License verified** for internal quantitative research (and documented in `docs/DATA_SOURCES.md`).
2. **Delisted securities included** (for Track A backtests).
3. **True `available_at` / filing timestamps** provided for fundamentals (no restatement look-ahead).
4. **Explicit bar timestamp semantics** confirmed (`bar_start` vs `bar_end` vs `daily_session`, `Asia/Kolkata` timezone).
5. **Corporate actions** supplied with ex-date, announcement date, and ratio/type.
6. **Sample file validated** through existing Phase 1 / Phase 5 validators with zero silent imputation.

**Current Recommendation:** Procure P0 datasets first (Track A EOD + delisted + corporate actions + Nifty 500 historical constituents + Nifty 500 TRI) before investing in P2 intraday or P3 specialist feeds. Until P0 datasets are licensed and provided locally, **empirical validation remains `BLOCKED`**.
