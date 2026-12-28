# Target & Label Definition (Track A — Positional)

For a signal generated after market close on trading day `t`:
- **Entry:** next trading session close (`t + 1`)
- **Exit:** 20 trading sessions after entry (`t + 21`)
- **Stock return:** `(close[t+21] / close[t+1]) - 1`
- **Benchmark return:** `(nifty500_tri[t+21] / nifty500_tri[t+1]) - 1`
- **Regression target:** `y_excess_return = stock_return - nifty500_tri_return`
- **Classification target:** `y_outperform = 1 if y_excess_return > 0 else 0`
- **Label availability:** `label_available_at = exit_date`

Same-close (`t`) execution is strictly prohibited. Incomplete forward windows retain `NaN`.
