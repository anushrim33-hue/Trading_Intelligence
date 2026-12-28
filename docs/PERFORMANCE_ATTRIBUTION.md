# Performance Attribution & Comparison

- `backtest/performance.py` calculates total return, CAGR, annualized return/volatility, Sharpe, Sortino, max drawdown, Calmar, CVaR(95%), turnover, average exposure, transaction cost %, and trade count.
- `backtest/attribution.py` aggregates `positive_pnl`, `negative_pnl`, `net_pnl`, and `trade_count` by any grouping dimension (`strategy`, `symbol`, `sector`, `regime`, `decision`).
- `backtest/comparison.py` builds side-by-side comparison tables with explicit overfitting warnings (`MULTIPLE_TESTING_RISK`, `SHORT_HISTORY_WARNING`, `DO_NOT_SELECT_ON_RETURN_ALONE`).
