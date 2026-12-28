# Factor Specifications (Approved 50-Factor Registry — `1.0.0-phase2`)

All 50 factor IDs, names, categories, individual weights, and control gate designations match the signed-off specification (`identity_weight_approval = approved`). Individual mathematical formulas carry independent `formula_approval = proposed_pending_review` until formula-level sign-off.

## Mandatory Factor 35 Caveat
> **F35 (`Matched Call/Put IV Spread`, weight `1.0%`):** The matched call/put IV spread is not a put-call parity deviation.

## Category Mapping & Weights
- **Controls (`F01`, `F46–F50`, plus zero-weight execution gates `F29`, `F30`, `F32`):** `0.0%`
- **Category `F` — Fundamental Value and Quality (`F02–F15`):** `25.0%`
- **Category `M` — Price Trend and Momentum (`F16–F23`):** `30.0%`
- **Category `L` — Risk-adjusted Strength and Market Activity (`F24–F37`):** `20.0%`
- **Category `E` — Earnings and Information Events (`F38–F40`):** `10.0%`
- **Category `G` — Macro Regime and Market Opportunity (`F41–F45`):** `15.0%`

## Approved Control Gate Mapping
- `F01`: Beta / Downside Beta (risk gate)
- `F29`: Amihud Illiquidity (execution gate)
- `F30`: Strategy Capacity / Turnover (execution gate)
- `F32`: Market Impact / Kyle's Lambda (execution gate)
- `F46`: Marginal Contribution to Risk (portfolio control)
- `F47`: CVaR / Expected Shortfall / Drawdown (portfolio control)
- `F48`: Point-in-time / Survivorship Integrity (data gate)
- `F49`: Factor Crowding / Decay / Break-even Costs (deployment gate)
- `F50`: DSR / PBO / Minimum Backtest Length (validation gate)
