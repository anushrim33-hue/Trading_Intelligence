# Data Sources & Adapter Interfaces

This system never makes unauthorized or undocumented requests to exchange endpoints and never hardcodes API keys. All providers plug in through abstract, provider-independent interfaces in `backend/app/shared/data/adapters.py`.

## Abstract Interfaces

| Interface | Target Partition | Purpose |
| --- | --- | --- |
| `DailyOHLCVAdapter` | `positional_daily` | Daily historical stock OHLCV for Track A. |
| `IntradayOHLCVAdapter` | `intraday_1m` / `intraday_5m` | 1-minute and 5-minute bars for Track B. |
| `Nifty500TRIAdapter` | `benchmarks` | Nifty 500 Total Return Index benchmark series. |
| `Nifty50Adapter` | `benchmarks` | Nifty 50 benchmark series. |
| `HistoricalConstituentsAdapter` | `universe_membership` | Point-in-time historical index constituent spans. |
| `FundamentalsAdapter` | `fundamentals` | Point-in-time quarterly/annual financial statements. |
| `CorporateActionsAdapter` | `corporate_actions` | Splits, bonuses, dividends, and adjustment factors. |
| `MacroVIXAdapter` | `macro_vix` | India VIX and macroeconomic indicators. |

## Built-in Configurable File Adapters

- `CSVFileAdapter`: Loads licensed/exported CSV files using `ColumnMappingConfig` (column renaming, source timezone normalization to UTC, symbol alias normalization, and PIT metadata attachment).
- `ParquetFileAdapter`: Loads Parquet files using the same `ColumnMappingConfig` pipeline.
- `AdapterRegistry`: Registers and resolves configured adapters by logical name.

## Synthetic Data Policy

Synthetic data is created **only** inside automated Pytest tests under temporary directories (`tmp_path`), explicitly marked `is_synthetic=True` and `source_id="synthetic_test*"`. It is never written into `data/` or presented as real market data.
