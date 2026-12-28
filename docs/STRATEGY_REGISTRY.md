# Strategy Registry (7 Independent Strategies)

| Strategy ID | Name | Required Factors | Holding (d) | Rebalance | Allowed Regimes |
| --- | --- | --- | ---: | --- | --- |
| `STRAT_CS_MOM` | Cross-sectional Momentum | `F16, F17, F20, F21` | 20 | monthly | `bull_low_vol, bull_high_vol` |
| `STRAT_QUALITY_VALUE` | Quality + Value | `F03, F04, F08, F09, F11, F12, F13` | 60 | monthly | `bull_low_vol, sideways, bear_high_vol` |
| `STRAT_RESIDUAL_MOM` | Residual Momentum | `F18, F25` | 20 | monthly | `bull_low_vol, bull_high_vol, sideways` |
| `STRAT_SECTOR_ROTATION` | Sector Rotation | `F19, F44, F45` | 20 | monthly | `bull_low_vol, sideways` |
| `STRAT_VOL_ADJ_MOM` | Volatility-adjusted Momentum | `F16, F17, F24, F25` | 20 | monthly | `bull_low_vol, sideways` |
| `STRAT_MEAN_REVERSION` | Mean Reversion | `F22, F25` | 10 | weekly | `sideways, bull_high_vol` |
| `STRAT_REGIME_ADAPTIVE` | Market-regime Adaptive Strategy | `F16, F08, F03, F41, F44, F45` | 20 | monthly | all regimes |
