"""Event-driven positional backtesting engine (research & paper simulation only).

Guarantees:
- Strict next-session close execution (`t+1` close for a signal generated after `t` close).
- No same-close execution and no look-ahead.
- Cash and share-level position accounting with duplicate-order prevention.
- Corporate actions support (stock splits and cash dividends).
- Delisted security liquidation handling (marks exit at last known price and logs event).
- Tracks trades, rejected orders, rebalance events, risk events, and daily equity curve.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from app.positional.portfolio.costs import estimate_trade_cost
from app.positional.portfolio.schemas import TransactionCostConfig


@dataclass
class BacktestResult:
    """Complete auditable output of a positional backtest run."""

    equity_curve: pd.DataFrame
    trades: pd.DataFrame
    rejected_orders: list[dict[str, Any]] = field(default_factory=list)
    rebalance_events: list[dict[str, Any]] = field(default_factory=list)
    risk_events: list[dict[str, Any]] = field(default_factory=list)
    holdings_history: list[dict[str, Any]] = field(default_factory=list)
    total_costs: float = 0.0
    total_turnover: float = 0.0


def run_positional_backtest(
    prices_df: pd.DataFrame,
    target_weights_by_date: dict[pd.Timestamp, dict[str, float]],
    *,
    initial_capital: float = 1_000_000.0,
    cost_config: TransactionCostConfig | None = None,
    corporate_actions_df: pd.DataFrame | None = None,
    delisted_dates: dict[str, pd.Timestamp] | None = None,
) -> BacktestResult:
    """Run an event-driven positional backtest with next-session execution."""
    cost_cfg = cost_config or TransactionCostConfig()
    pdf = prices_df.copy()
    pdf["symbol"] = pdf["symbol"].astype(str).str.strip().str.upper()
    pdf["timestamp"] = pd.to_datetime(pdf["timestamp"], utc=True, errors="coerce")
    pdf["close"] = pd.to_numeric(pdf["close"], errors="coerce")
    pdf = pdf.dropna(subset=["timestamp"]).sort_values(["timestamp", "symbol"], kind="mergesort")

    price_matrix = pdf.pivot_table(index="timestamp", columns="symbol", values="close", aggfunc="last")
    trading_dates = list(price_matrix.index)
    if len(trading_dates) < 2:
        raise ValueError("Backtest requires at least 2 trading dates for next-session execution.")

    # Normalize target schedule keys to UTC timestamps
    norm_targets: dict[pd.Timestamp, dict[str, float]] = {}
    for dt, weights in target_weights_by_date.items():
        ts = pd.Timestamp(dt)
        ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
        norm_targets[ts] = {s.strip().upper(): float(w) for s, w in weights.items()}

    # Index corporate actions by UTC ex_date
    ca_by_date: dict[pd.Timestamp, list[dict[str, Any]]] = {}
    if corporate_actions_df is not None and not corporate_actions_df.empty:
        ca = corporate_actions_df.copy()
        ca["ex_date"] = pd.to_datetime(ca["ex_date"], utc=True, errors="coerce")
        ca["symbol"] = ca["symbol"].astype(str).str.strip().str.upper()
        for _, row in ca.dropna(subset=["ex_date"]).iterrows():
            ca_by_date.setdefault(row["ex_date"], []).append(row.to_dict())

    cash = float(initial_capital)
    shares: dict[str, float] = {}
    pending_orders: dict[str, float] | None = None
    pending_signal_date: pd.Timestamp | None = None
    executed_signal_dates: set[pd.Timestamp] = set()

    equity_rows: list[dict[str, Any]] = []
    trade_rows: list[dict[str, Any]] = []
    rejected_orders: list[dict[str, Any]] = []
    rebalance_events: list[dict[str, Any]] = []
    risk_events: list[dict[str, Any]] = []
    holdings_history: list[dict[str, Any]] = []
    total_costs = 0.0
    total_turnover = 0.0
    last_known_price: dict[str, float] = {}

    for current_date in trading_dates:
        row_prices = price_matrix.loc[current_date]
        for sym, px in row_prices.items():
            if pd.notna(px) and px > 0:
                last_known_price[str(sym)] = float(px)

        # 1. Apply corporate actions on ex_date before valuing/executing
        for ca in ca_by_date.get(current_date, []):
            sym = str(ca["symbol"])
            if sym not in shares or shares[sym] <= 0:
                continue
            atype = str(ca.get("action_type", "")).lower()
            factor = float(ca.get("adjustment_factor", 1.0))
            if atype == "split" and factor > 0:
                shares[sym] *= factor
                risk_events.append(
                    {
                        "date": current_date.isoformat(),
                        "type": "CORPORATE_ACTION_SPLIT",
                        "symbol": sym,
                        "factor": factor,
                    }
                )
            elif atype == "dividend" and factor > 0:
                div_cash = shares[sym] * factor
                cash += div_cash
                risk_events.append(
                    {
                        "date": current_date.isoformat(),
                        "type": "CORPORATE_ACTION_DIVIDEND",
                        "symbol": sym,
                        "cash_credited": round(div_cash, 4),
                    }
                )

        # 2. Handle delisted securities
        if delisted_dates:
            for sym, delist_dt in delisted_dates.items():
                usym = sym.strip().upper()
                dts = pd.Timestamp(delist_dt)
                dts = dts.tz_localize("UTC") if dts.tzinfo is None else dts.tz_convert("UTC")
                if current_date >= dts and shares.get(usym, 0.0) > 0:
                    liq_price = last_known_price.get(usym, 0.0)
                    proceeds = shares[usym] * liq_price
                    cost = estimate_trade_cost(proceeds, "sell", cost_cfg).total_cost
                    cash += max(0.0, proceeds - cost)
                    total_costs += cost
                    shares.pop(usym, None)
                    risk_events.append(
                        {
                            "date": current_date.isoformat(),
                            "type": "DELISTED_LIQUIDATION",
                            "symbol": usym,
                            "price": liq_price,
                        }
                    )

        # Compute pre-execution equity at current close (t+1 execution price)
        holdings_val = sum(
            qty * last_known_price.get(sym, 0.0) for sym, qty in shares.items() if qty > 0
        )
        portfolio_equity = cash + holdings_val

        # 3. Execute pending target weights generated at prior close (`t`) -> executed at `t+1`
        if pending_orders is not None and pending_signal_date not in executed_signal_dates:
            day_turnover = 0.0
            all_syms = sorted(set(shares.keys()) | set(pending_orders.keys()))

            # Sells first to free cash
            deltas: list[tuple[str, float, float]] = []
            for sym in all_syms:
                px = row_prices.get(sym, np.nan)
                if pd.isna(px) or px <= 0:
                    if pending_orders.get(sym, 0.0) > 0 or shares.get(sym, 0.0) > 0:
                        rejected_orders.append(
                            {
                                "date": current_date.isoformat(),
                                "symbol": sym,
                                "reason": "MISSING_EXECUTION_PRICE",
                            }
                        )
                    continue
                target_val = max(0.0, pending_orders.get(sym, 0.0)) * portfolio_equity
                current_val = shares.get(sym, 0.0) * float(px)
                deltas.append((sym, target_val - current_val, float(px)))

            # Execute sells before buys
            deltas.sort(key=lambda x: x[1])
            for sym, val_delta, px in deltas:
                if abs(val_delta) < 1e-6:
                    continue
                side = "buy" if val_delta > 0 else "sell"
                notional = abs(val_delta)
                cost = estimate_trade_cost(notional, side, cost_cfg).total_cost

                if side == "buy" and (notional + cost) > cash:
                    available_notional = max(0.0, cash / (1.0 + (cost / notional if notional > 0 else 0.0)))
                    if available_notional <= 1e-6:
                        rejected_orders.append(
                            {
                                "date": current_date.isoformat(),
                                "symbol": sym,
                                "reason": "INSUFFICIENT_CASH",
                            }
                        )
                        continue
                    notional = available_notional
                    cost = estimate_trade_cost(notional, "buy", cost_cfg).total_cost
                    if (notional + cost) > cash:
                        notional = max(0.0, cash - cost)

                qty = notional / px
                if side == "buy":
                    shares[sym] = shares.get(sym, 0.0) + qty
                    cash -= notional + cost
                else:
                    sell_qty = min(shares.get(sym, 0.0), qty)
                    notional = sell_qty * px
                    cost = estimate_trade_cost(notional, "sell", cost_cfg).total_cost
                    shares[sym] = max(0.0, shares.get(sym, 0.0) - sell_qty)
                    if shares[sym] <= 1e-9:
                        shares.pop(sym, None)
                    cash += notional - cost

                total_costs += cost
                day_turnover += notional / portfolio_equity if portfolio_equity > 0 else 0.0
                trade_rows.append(
                    {
                        "signal_date": pending_signal_date.isoformat() if pending_signal_date else None,
                        "execution_date": current_date.isoformat(),
                        "symbol": sym,
                        "side": side,
                        "quantity": round(qty if side == "buy" else sell_qty, 6),
                        "price": px,
                        "notional": round(notional, 4),
                        "cost": round(cost, 4),
                    }
                )

            total_turnover += day_turnover
            if pending_signal_date is not None:
                executed_signal_dates.add(pending_signal_date)
            rebalance_events.append(
                {
                    "signal_date": pending_signal_date.isoformat() if pending_signal_date else None,
                    "execution_date": current_date.isoformat(),
                    "turnover": round(day_turnover, 6),
                }
            )
            pending_orders = None
            pending_signal_date = None

        # 4. End-of-day mark-to-market accounting
        holdings_val = sum(
            qty * last_known_price.get(sym, 0.0) for sym, qty in shares.items() if qty > 0
        )
        end_equity = cash + holdings_val
        equity_rows.append(
            {
                "date": current_date,
                "equity": round(end_equity, 4),
                "cash": round(cash, 4),
                "holdings_value": round(holdings_val, 4),
                "gross_exposure": round(holdings_val / end_equity, 6) if end_equity > 0 else 0.0,
            }
        )
        holdings_history.append(
            {
                "date": current_date.isoformat(),
                "holdings": {s: round(q, 6) for s, q in sorted(shares.items())},
            }
        )

        # 5. Queue new target weights generated AFTER close on `current_date` for `t+1`
        if current_date in norm_targets and current_date not in executed_signal_dates:
            pending_orders = norm_targets[current_date]
            pending_signal_date = current_date

    eq_df = pd.DataFrame(equity_rows)
    eq_df["return"] = eq_df["equity"].pct_change().fillna(0.0)
    return BacktestResult(
        equity_curve=eq_df,
        trades=pd.DataFrame(trade_rows),
        rejected_orders=rejected_orders,
        rebalance_events=rebalance_events,
        risk_events=risk_events,
        holdings_history=holdings_history,
        total_costs=round(total_costs, 4),
        total_turnover=round(total_turnover, 6),
    )
