"""Deterministic position-level and portfolio-level risk controls.

A hard risk veto ALWAYS overrides a positive prediction or strategy recommendation.
Every event distinguishes `execution_instruction` (hard veto) vs `research_alert`.
"""

from __future__ import annotations

import uuid

import numpy as np
import pandas as pd

from app.positional.portfolio.schemas import PortfolioConstraints, RiskEvent


def evaluate_position_risk(
    *,
    symbol: str,
    entry_price: float,
    current_price: float,
    peak_price: float,
    current_weight: float,
    volatility_daily: float | None = None,
    stop_loss_pct: float = 0.08,
    trailing_stop_pct: float = 0.12,
    vol_stop_multiple: float = 3.0,
    max_position_weight: float = 0.10,
) -> list[RiskEvent]:
    """Evaluate position-level stops, drawdown, and exposure limits."""
    sym = symbol.strip().upper()
    events: list[RiskEvent] = []

    if entry_price > 0:
        pnl_pct = (current_price / entry_price) - 1.0
        if pnl_pct <= -stop_loss_pct:
            events.append(
                RiskEvent(
                    event_id=uuid.uuid4().hex[:10],
                    scope="position",
                    rule_name="STOP_LOSS",
                    symbol=sym,
                    severity="hard_veto",
                    instruction_type="execution_instruction",
                    observed_value=round(pnl_pct, 6),
                    threshold=-stop_loss_pct,
                    message=f"{sym} breached stop-loss ({pnl_pct:.2%} <= {-stop_loss_pct:.2%}).",
                )
            )
        if volatility_daily is not None and volatility_daily > 0:
            vol_stop = -vol_stop_multiple * volatility_daily
            if pnl_pct <= vol_stop:
                events.append(
                    RiskEvent(
                        event_id=uuid.uuid4().hex[:10],
                        scope="position",
                        rule_name="VOLATILITY_STOP",
                        symbol=sym,
                        severity="hard_veto",
                        instruction_type="execution_instruction",
                        observed_value=round(pnl_pct, 6),
                        threshold=round(vol_stop, 6),
                        message=f"{sym} breached volatility-scaled stop ({pnl_pct:.2%} <= {vol_stop:.2%}).",
                    )
                )

    if peak_price > 0:
        dd = (current_price / peak_price) - 1.0
        if dd <= -trailing_stop_pct:
            events.append(
                RiskEvent(
                    event_id=uuid.uuid4().hex[:10],
                    scope="position",
                    rule_name="TRAILING_STOP",
                    symbol=sym,
                    severity="hard_veto",
                    instruction_type="execution_instruction",
                    observed_value=round(dd, 6),
                    threshold=-trailing_stop_pct,
                    message=f"{sym} breached trailing stop from peak ({dd:.2%} <= {-trailing_stop_pct:.2%}).",
                )
            )

    if current_weight > max_position_weight + 1e-6:
        events.append(
            RiskEvent(
                event_id=uuid.uuid4().hex[:10],
                scope="position",
                rule_name="MAX_POSITION_EXPOSURE",
                symbol=sym,
                severity="research_alert",
                instruction_type="research_alert",
                observed_value=round(current_weight, 6),
                threshold=max_position_weight,
                message=f"{sym} weight ({current_weight:.2%}) exceeds max ({max_position_weight:.2%}).",
            )
        )

    return events


def compute_historical_cvar(returns: pd.Series | np.ndarray, alpha: float = 0.05) -> float | None:
    """Compute historical Expected Shortfall / CVaR as a positive loss magnitude."""
    arr = np.asarray(returns, dtype="float64")
    arr = arr[np.isfinite(arr)]
    if len(arr) < 10:
        return None
    cutoff = float(np.quantile(arr, alpha))
    tail = arr[arr <= cutoff]
    if len(tail) == 0:
        return None
    return float(-np.mean(tail))


def evaluate_portfolio_risk(
    *,
    weights: dict[str, float],
    sector_map: dict[str, str],
    constraints: PortfolioConstraints,
    portfolio_returns: pd.Series | None = None,
    turnover: float = 0.0,
    max_drawdown_limit: float = 0.20,
    max_cvar_95: float = 0.05,
) -> list[RiskEvent]:
    """Evaluate portfolio-level concentration, exposure, drawdown, CVaR, and turnover."""
    events: list[RiskEvent] = []
    gross = sum(abs(w) for w in weights.values())
    if gross > constraints.max_gross_exposure + 1e-6:
        events.append(
            RiskEvent(
                event_id=uuid.uuid4().hex[:10],
                scope="portfolio",
                rule_name="MAX_GROSS_EXPOSURE",
                severity="hard_veto",
                instruction_type="execution_instruction",
                observed_value=round(gross, 6),
                threshold=constraints.max_gross_exposure,
                message=f"Gross exposure ({gross:.2%}) exceeds limit ({constraints.max_gross_exposure:.2%}).",
            )
        )

    # Sector concentration
    sector_totals: dict[str, float] = {}
    for sym, w in weights.items():
        sec = sector_map.get(sym, "UNKNOWN").upper()
        sector_totals[sec] = sector_totals.get(sec, 0.0) + w
    for sec, total_w in sector_totals.items():
        if total_w > constraints.max_sector_weight + 1e-6:
            events.append(
                RiskEvent(
                    event_id=uuid.uuid4().hex[:10],
                    scope="portfolio",
                    rule_name="SECTOR_CONCENTRATION",
                    severity="hard_veto",
                    instruction_type="execution_instruction",
                    observed_value=round(total_w, 6),
                    threshold=constraints.max_sector_weight,
                    message=f"Sector '{sec}' weight ({total_w:.2%}) exceeds cap ({constraints.max_sector_weight:.2%}).",
                )
            )

    if turnover > constraints.max_turnover + 1e-6:
        events.append(
            RiskEvent(
                event_id=uuid.uuid4().hex[:10],
                scope="portfolio",
                rule_name="MAX_TURNOVER",
                severity="research_alert",
                instruction_type="research_alert",
                observed_value=round(turnover, 6),
                threshold=constraints.max_turnover,
                message=f"Turnover ({turnover:.2%}) exceeds limit ({constraints.max_turnover:.2%}).",
            )
        )

    if portfolio_returns is not None and len(portfolio_returns) >= 10:
        r = portfolio_returns.dropna().to_numpy(dtype="float64")
        cvar = compute_historical_cvar(r, alpha=0.05)
        if cvar is not None and cvar > max_cvar_95:
            events.append(
                RiskEvent(
                    event_id=uuid.uuid4().hex[:10],
                    scope="portfolio",
                    rule_name="PORTFOLIO_CVAR_95",
                    severity="hard_veto",
                    instruction_type="execution_instruction",
                    observed_value=round(cvar, 6),
                    threshold=max_cvar_95,
                    message=f"Portfolio CVaR(95%) ({cvar:.2%}) exceeds limit ({max_cvar_95:.2%}).",
                )
            )
        equity = np.cumprod(1.0 + r)
        peaks = np.maximum.accumulate(equity)
        max_dd = float(np.max(1.0 - (equity / peaks)))
        if max_dd > max_drawdown_limit:
            events.append(
                RiskEvent(
                    event_id=uuid.uuid4().hex[:10],
                    scope="portfolio",
                    rule_name="PORTFOLIO_MAX_DRAWDOWN",
                    severity="hard_veto",
                    instruction_type="execution_instruction",
                    observed_value=round(max_dd, 6),
                    threshold=max_drawdown_limit,
                    message=f"Portfolio drawdown ({max_dd:.2%}) exceeds limit ({max_drawdown_limit:.2%}).",
                )
            )

    return events
