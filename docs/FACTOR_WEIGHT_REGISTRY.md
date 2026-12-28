# Factor Weight Registry (Approved — `1.0.0-phase2`)

| ID | Factor Name | Category | Weight (%) | Type / Gate |
| --- | --- | --- | ---: | --- |
| F01 | Beta / Downside Beta | GATE | 0.0 | risk_gate |
| F02 | Size | F | 0.5 | scoring |
| F03 | Value | F | 3.0 | scoring |
| F04 | Earnings / Cash-flow Yield | F | 2.0 | scoring |
| F05 | Investment / Asset Growth | F | 1.5 | scoring |
| F06 | Net Payout / Equity Issuance | F | 1.0 | scoring |
| F07 | Expected Growth | F | 1.0 | scoring |
| F08 | Gross Profitability | F | 3.0 | scoring |
| F09 | Operating Profitability / Quarterly ROE | F | 2.5 | scoring |
| F10 | Asset Turnover / Gross Margin Change | F | 1.5 | scoring |
| F11 | Sloan Accruals / Earnings Quality | F | 2.5 | scoring |
| F12 | Piotroski F-Score | F | 2.5 | scoring |
| F13 | Balance-sheet Safety / Leverage | F | 2.0 | scoring |
| F14 | Earnings / ROE Stability | F | 1.0 | scoring |
| F15 | Distress Risk | F | 1.0 | scoring |
| F16 | Risk-managed Cross-sectional Momentum | M | 7.0 | scoring |
| F17 | Volatility-scaled Momentum | M | 2.0 | scoring |
| F18 | Residual Momentum | M | 5.0 | scoring |
| F19 | Industry Momentum | M | 3.0 | scoring |
| F20 | 52-week-high Ratio | M | 2.0 | scoring |
| F21 | Multi-horizon Trend | M | 5.0 | scoring |
| F22 | Short-term Reversal | M | 3.0 | scoring |
| F23 | Momentum Gap / Market-state Conditioning | M | 3.0 | scoring |
| F24 | Betting Against Beta | L | 4.0 | scoring |
| F25 | Idiosyncratic Volatility | L | 2.0 | scoring |
| F26 | MAX / Maximum Daily Return | L | 1.0 | scoring |
| F27 | Downside Semivolatility / Skewness | L | 2.0 | scoring |
| F28 | Kurtosis / Tail Risk | L | 2.0 | scoring |
| F29 | Amihud Illiquidity | L | 0.0 | execution_gate |
| F30 | Strategy Capacity / Turnover | L | 0.0 | execution_gate |
| F31 | Order-flow Imbalance | L | 3.0 | scoring (specialist) |
| F32 | Market Impact / Kyle's Lambda | L | 0.0 | execution_gate (specialist) |
| F33 | Short Interest / Days-to-cover | L | 1.5 | scoring (specialist) |
| F34 | Securities-lending Fee Premium | L | 1.5 | scoring (specialist) |
| F35 | Matched Call/Put IV Spread* | L | 1.0 | scoring (specialist) |
| F36 | Volatility Smirk / Options OI Shift | L | 1.0 | scoring (specialist) |
| F37 | PIN | L | 1.0 | scoring (specialist) |
| F38 | PEAD | E | 4.0 | scoring |
| F39 | Opportunistic vs Routine Insider Trades | E | 3.0 | scoring (specialist) |
| F40 | Earnings-call Tone / Q&A Divergence / Guidance | E | 3.0 | scoring (specialist) |
| F41 | VIX Level / Term Structure | G | 3.0 | scoring |
| F42 | Credit Spreads / Excess Bond Premium | G | 2.0 | scoring (specialist) |
| F43 | Rate Uncertainty / USD Index | G | 2.0 | scoring |
| F44 | Cross-sectional Dispersion | G | 4.0 | scoring |
| F45 | Correlation Shocks / Macro Dominance | G | 4.0 | scoring |
| F46 | Marginal Contribution to Risk | GATE | 0.0 | portfolio_control |
| F47 | CVaR / Expected Shortfall / Drawdown | GATE | 0.0 | portfolio_control |
| F48 | Point-in-time / Survivorship Integrity | GATE | 0.0 | data_gate |
| F49 | Factor Crowding / Decay / Break-even Costs | GATE | 0.0 | deployment_gate |
| F50 | DSR / PBO / Minimum Backtest Length | GATE | 0.0 | validation_gate |

**Category Sums:** `F = 25.0%`, `M = 30.0%`, `L = 20.0%`, `E = 10.0%`, `G = 15.0%`, `GATE = 0.0%`, **Total = 100.0%**.

*\*F35 Caveat: The matched call/put IV spread is not a put-call parity deviation.*
