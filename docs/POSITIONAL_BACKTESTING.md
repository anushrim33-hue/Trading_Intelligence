# Positional Backtesting (`backtest/engine.py`)

- Event-driven daily loop with strict **next-session close execution** (`t+1` close for signal at `t` close).
- No same-close execution and duplicate-order protection via `executed_signal_dates`.
- Full cash and share-level accounting; sells execute before buys.
- Handles corporate actions (`split`, `dividend`) on `ex_date` and delisted security liquidations.
- Records equity curve, trades, rejected orders, rebalance events, risk events, and holdings history.
