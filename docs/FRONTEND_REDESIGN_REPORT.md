# Frontend Redesign Report — Professional Trading Terminal

**Date:** 2026-12-28  
**Project:** Trading Intelligence System (`trading-intelligence-system`)  
**Status:** COMPLETED & LIVE BROWSER VERIFIED (Research & Paper-Only Mode)

---

## 1. Objective & Design Direction

Transformed the existing React/Vite frontend from a generic SaaS admin layout into an institutional dark equity research and trading intelligence terminal inspired by TradingView:

- **Palette:** Dark charcoal/navy canvas (`#080c14` / `#0d121d` / `#111724`), subtle hairline borders (`#1d2638`), TradingView bullish green (`#26a69a`) and bearish red (`#ef5350`), tabular monospace numbers (`font-variant-numeric: tabular-nums`).
- **Default Landing Screen:** Interactive **Charts** 3-column trading workspace instead of an administrative overview table.
- **Persistent Navigation:** Top navigation bar (`Market Overview`, `Charts`, `Stock Screener`, `Watchlist`, `Research Intelligence` dropdown, `Paper Portfolio`, `PAPER ONLY`, `API ONLINE`, Settings) + compact **Market Summary Strip**.

---

## 2. Files Added & Modified

### Backend & Data Cache (Strictly Read-Only, Zero Raw File Modification)
- `scripts/build_terminal_market_cache.py` *(added)* — Vectorized pandas/PyArrow builder over the 2,474 official NSE daily equity bhavcopy ZIPs (`LEGACY_13COL` + `CM_UDIFF_34COL`). Filters to `EQ` series only, validates OHLC integrity, deduplicates `(trade_date, isin, series)`, and writes `data/warehouse/nse_daily_eq_cache.parquet`.
- `data/warehouse/nse_daily_eq_cache.parquet` *(generated, 100.16 MB)* — **4,373,387 EQ rows**, **3,758 symbols**, **3,835 ISINs**, **2,474 sessions** (`2016-12-30` → `2026-12-23`).
- `backend/app/api/routes/terminal_market.py` *(added)* — Read-only FastAPI router (`/api/v1/terminal/*`) powered by DuckDB over Parquet + official Nifty 500 TRI CSVs + verified `2022-03-31` anchor snapshot metadata.
- `backend/app/api/router.py` *(modified)* — Registered `terminal_market.router`.
- `backend/tests/test_terminal_market_api.py` *(added)* — 6 API tests covering summary, watchlist pagination/search, equity OHLCV + `1D` honesty note, `NIFTY500_TRI` close-only handling, `404` unknown symbol, instrument detail, and screener filtering.

### Frontend
- `frontend/package.json` *(modified)* — Added `lightweight-charts` `^5.4.0` (TradingView Lightweight Charts v5).
- `frontend/src/types/terminal.ts` *(modified)* — Added typed terminal market interfaces (`TerminalSummary`, `WatchlistItem`, `WatchlistResponse`, `ScreenerResponse`, `HistoryBar`, `HistoryResponse`, `InstrumentDetail`, `Timeframe`, `UniverseFilter`).
- `frontend/src/services/terminalApi.ts` *(added)* — Typed fetch client using `buildApiUrl(...)` plus Indian-locale number & volume formatters.
- `frontend/src/components/MarketStrip.tsx` *(added)* — Compact market summary strip showing Nifty 50 (`N/A — NO ARCHIVE`), Nifty 500 TRI (clickable to chart), Nifty Bank (`N/A — NO ARCHIVE`), EQ Breadth ratio & bar, Advancers/Decliners/Unchanged, Total Turnover, and Last Data Date.
- `frontend/src/components/TradingChart.tsx` *(added)* — TradingView Lightweight Charts v5 component with OHLC candlesticks (or Area/Line for close-only `NIFTY500_TRI`), volume histogram overlay, interactive crosshair OHLCV legend, zoom/pan, `ResizeObserver`, timeframe selector (`1D`, `1W`, `1M`, `3M`, `6M`, `1Y`, `5Y`, `ALL`), overlay toggles (`SMA20`, `SMA50`, `SMA200`, `EMA20`, `BB`), synced `RSI (14)` & `MACD (12,26,9)` sub-panels, and honest EOD/insufficient-history notices.
- `frontend/src/pages/TerminalWorkspacePage.tsx` *(added)* — 3-column trading terminal (left watchlist, center interactive chart, right instrument details panel with OHLC grid, 52W range bar, unadjusted archive returns, ISIN, and provenance).
- `frontend/src/pages/ScreenerPage.tsx` *(added)* — Filterable, sortable NSE EQ screener (universe, symbol/company search, industry, gainers/losers, price/volume bounds); clicking any row opens its chart.
- `frontend/src/components/TerminalShell.tsx` *(modified)* — Replaced SaaS sidebar with top navigation bar, Research Intelligence dropdown preserving all Phase 10/11 screens, and persistent `MarketStrip`.
- `frontend/src/App.tsx` *(modified)* — Default route set to `charts`; wired `screener`, `watchlist`, and live `terminal/summary` loading.
- `frontend/src/index.css` *(modified)* — Dark trading-terminal theme and responsive layout breakpoints.

---

## 3. APIs Added & Reused

### Added (Read-Only)
| Endpoint | Purpose |
| :--- | :--- |
| `GET /api/v1/terminal/summary` | Latest EOD market summary, breadth (adv/dec/unch/turnover), and Nifty 500 TRI (honest `null` for Nifty 50 & Nifty Bank). |
| `GET /api/v1/terminal/watchlist` | Searchable, sortable, paginated watchlist (`nifty50`, `nifty500`, `all`). |
| `GET /api/v1/terminal/screener` | Multi-filter stock screener over latest archived NSE EQ session. |
| `GET /api/v1/terminal/history/{symbol}` | Full-history indicator calculation + timeframe-sliced OHLCV bars (`NIFTY500_TRI` returns `INDEX_CLOSE_ONLY`). |
| `GET /api/v1/terminal/instrument/{symbol}` | Snapshot metrics, 52W range, 20D avg volume, 1M/3M/1Y unadjusted returns, ISIN, and provenance. |

### Reused (Unchanged)
- `/api/v1/health`, `/api/v1/dashboard/overview`
- `/api/v1/membership-review/*` (1,125 events, human review workflow & history)
- `/api/v1/ai-review/*` (`RULE_BASED_BASELINE` AI evidence checks)
- `/api/v1/factors/*`, `/api/v1/strategies`, `/api/v1/patterns`, `/api/v1/backtests`, `/api/v1/governance/*`, `/api/v1/data-center/catalog`, `/api/v1/paper/*`

---

## 4. Chart Data Sources & Integrity

- **Equity OHLCV:** Official NSE daily equity bhavcopy archive (`data/warehouse/nse_daily_eq_cache.parquet`, built from 2,474 ZIPs under `data/raw/nse/`, `2016-12-30` → `2026-12-23`, **unadjusted raw EOD prices**, `EQ` series only).
- **Nifty 500 TRI:** Official Nifty Indices TRI CSVs (`data/raw/nifty_indices/tri_2017_2026/`, `2017-01-02` → `2026-12-24`, plotted as `INDEX_CLOSE_ONLY` without fabricated OHLC).
- **Constituent Metadata (Names / Industries / Weights):** Verified anchor snapshot `data/processed/historical_universe/anchors/nifty500_anchor_2022-03-31.json` (explicitly labeled `*Anchor 2022-03-31` in the UI).
- **Zero Fabrication:** Nifty 50 and Nifty Bank index levels display `N/A (NO ARCHIVE)`; `1D` displays an amber daily-EOD notice without inventing intraday bars.

---

## 5. Features Completed vs. Incomplete / Not Connected

### Completed
- Dark TradingView-inspired top-nav shell & persistent market summary strip.
- Interactive `lightweight-charts` v5 candlestick + volume histogram chart with crosshair legend, mouse-wheel zoom, pan, fit-to-content, and responsive resizing.
- Timeframes: `1D`, `1W`, `1M`, `3M`, `6M`, `1Y`, `5Y`, `ALL`.
- Server-computed indicators from full available history: `SMA 20`, `SMA 50`, `SMA 200`, `EMA 20`, `Bollinger Bands (20,2)`, `RSI (14)`, and `MACD (12, 26, 9)`.
- Searchable `N50*` / `N500*` / `All EQ` watchlist with click-to-load chart & right-side instrument details.
- Filterable NSE EQ stock screener with click-to-chart.
- All existing research & governance modules preserved under the **Research Intelligence** dropdown (`Membership Review & AI Check`, `Factor Laboratory`, `Strategy Center`, `Pattern Intelligence`, `Backtesting`, `Data Center`, `Model Governance`, `Reports & Experiments`).

### Honestly Unavailable / Future Scope
- **Live market feed & intraday 1m/5m bars:** Not connected (EOD archive only).
- **Nifty 50 & Nifty Bank index levels:** No local official historical archive exists yet (`N/A`).
- **Live index constituent lists:** Watchlist `N50*` / `N500*` tags use the verified `2022-03-31` anchor snapshot (47 of 50 top-weight symbols match active 2026 EQ tickers; 453 of 501 for Nifty 500 due to ticker changes/mergers/delistings since 2022).
- **Price adjustment:** Raw unadjusted EOD bhavcopy prices are plotted (`UNADJUSTED_RAW_BHAVCOPY`).
- **Governance status:** All `1,125 / 1,125` historical Nifty 500 membership events remain `PENDING_REVIEW`.

---

## 6. Verification & Test Results

- **Cache build:** `python scripts/build_terminal_market_cache.py` — `2,474 / 2,474 ZIPs`, `4,373,387 EQ rows`, `0` duplicates, `60.1s`, `100.16 MB`.
- **New API tests:** `pytest backend/tests/test_terminal_market_api.py -v` — **6 passed, 0 failed**.
- **Full repository suite:** `pytest -q` — **189 passed, 1 skipped, 0 failed** (`31.43s`, `54` pre-existing warnings).
- **Frontend production build:** `npm run build` (`tsc --noEmit && vite build`) — **PASS** (`2,688` modules, `0` errors).
- **Live browser verification (`http://127.0.0.1:5173/`):**
  - Zero console errors, zero HTTP 4xx/5xx responses.
  - Verified live `RELIANCE` (`₹1,235.00`, `249 / 2474` bars, `SMA20 1,305.12`, `SMA50 1,286.24`, `RSI14 30.82`, `MACD -22.30`) and `TCS` (`₹2,500.00`, `-1.30%`, `5Y` → `1242` bars, `1D` → `2` bars + daily EOD notice, `SMA200 2,349.97`, `BB`, `MACD 13.04`).
  - Verified `Stock Screener` (`2026-12-23`, `453` matching symbols in `nifty500` anchor).
  - Verified `Research Intelligence → Membership Review & AI Check` (`1125` pending events, HTTP 200).
