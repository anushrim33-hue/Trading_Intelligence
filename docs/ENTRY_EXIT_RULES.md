# Entry & Exit Rules (`entry_exit.py`)

- **Execution timing:** strictly `next_session_close` (`t+1` close for a decision made after `t` close). No same-close execution.
- **Hard risk veto:** always overrides positive predictions (`EXIT` if held, `SKIP` otherwise).
- **New entry:** requires `prediction_score >= entry_threshold`, `ev_net > 0`, `liquidity_ok == True`, `target_weight > 0`, and cooldown satisfied if recently exited. A positive prediction alone never triggers `ENTER`.
- **Existing position:** `EXIT` on `prediction_score <= exit_threshold` or `target_weight == 0`; `ADD` / `REDUCE` when drift exceeds `rebalance_band`; otherwise `HOLD`.
