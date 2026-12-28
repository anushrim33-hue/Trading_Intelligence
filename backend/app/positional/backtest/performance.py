"""Return, risk, and trading performance metrics for positional backtests."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.portfolio.risk import compute_historical_cvar


def compute_performance_summary(
    equity_curve: pd.DataFrame,
    trades: pd.DataFrame | None = None,
    *,
    total_costs: float = 0.0,
    total_turnover: float = 0.0,
    periods_per_year: int = 252,
    risk_free_rate: float = 0.0,
) -> dict[str, float | None]:
    """Compute return, risk, and trading metrics from a backtest equity curve."""
    if equity_curve.empty or len(equity_curve) < 2:
        return {}

    eq = equity_curve["equity"].to_numpy(dtype="float64")
    rets = pd.Series(eq).pct_change().dropna().to_numpy(dtype="float64")
    n_periods = len(rets)
    years = n_periods / float(periods_per_year)

    total_return = float((eq[-1] / eq[0]) - 1.0) if eq[0] > 0 else 0.0
    cagr = float((eq[-1] / eq[0]) ** (1.0 / years) - 1.0) if years > 0 and eq[0] > 0 and eq[-1] > 0 else None
    ann_return = float(np.mean(rets) * periods_per_year)
    ann_vol = float(np.std(rets, ddof=1) * np.sqrt(periods_per_year)) if n_periods > 1 else None

    rf_daily = risk_free_rate / periods_per_year
    excess = rets - rf_daily
    sharpe = float((np.mean(excess) / np.std(excess, ddof=1)) * np.sqrt(periods_per_year)) if n_periods > 1 and np.std(excess, ddof=1) > 0 else None

    downside = rets[rets < 0]
    downside_std = float(np.std(downside, ddof=1) * np.sqrt(periods_per_year)) if len(downside) > 1 else None
    sortino = float((ann_return - risk_free_rate) / downside_std) if downside_std and downside_std > 0 else None

    peaks = np.maximum.accumulate(eq)
    drawdowns = 1.0 - (eq / peaks)
    max_dd = float(np.max(drawdowns))
    calmar = float(cagr / max_dd) if cagr is not None and max_dd > 0 else None
    cvar_95 = compute_historical_cvar(rets, alpha=0.05)

    avg_exposure = (
        float(equity_curve["gross_exposure"].mean())
        if "gross_exposure" in equity_curve.columns
        else None
    )
    cost_pct = float(total_costs / eq[0]) if eq[0] > 0 else None

    pos_rets = rets[rets > 0]
    neg_rets = rets[rets < 0]
    win_rate = float(len(pos_rets) / n_periods) if n_periods > 0 else None
    avg_gain = float(np.mean(pos_rets)) if len(pos_rets) > 0 else None
    avg_loss = float(np.mean(neg_rets)) if len(neg_rets) > 0 else None
    gross_gains = float(np.sum(pos_rets)) if len(pos_rets) > 0 else 0.0
    gross_losses = float(abs(np.sum(neg_rets))) if len(neg_rets) > 0 else 0.0
    profit_factor = float(gross_gains / gross_losses) if gross_losses > 0 else None

    trade_count = int(len(trades)) if trades is not None else 0
    return {
        "total_return": round(total_return, 6),
        "cagr": round(cagr, 6) if cagr is not None else None,
        "annualized_return": round(ann_return, 6),
        "annualized_volatility": round(ann_vol, 6) if ann_vol is not None else None,
        "sharpe_ratio": round(sharpe, 6) if sharpe is not None else None,
        "sortino_ratio": round(sortino, 6) if sortino is not None else None,
        "max_drawdown": round(max_dd, 6),
        "calmar_ratio": round(calmar, 6) if calmar is not None else None,
        "cvar_95": round(cvar_95, 6) if cvar_95 is not None else None,
        "win_rate": round(win_rate, 6) if win_rate is not None else None,
        "avg_gain": round(avg_gain, 6) if avg_gain is not None else None,
        "avg_loss": round(avg_loss, 6) if avg_loss is not None else None,
        "profit_factor": round(profit_factor, 6) if profit_factor is not None else None,
        "total_turnover": round(total_turnover, 6),
        "avg_exposure": round(avg_exposure, 6) if avg_exposure is not None else None,
        "transaction_cost_pct": round(cost_pct, 6) if cost_pct is not None else None,
        "trade_count": trade_count,
    }
