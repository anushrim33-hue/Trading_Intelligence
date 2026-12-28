"""Six independent intraday position sizing methods with strict input validation."""

from __future__ import annotations

import math

from app.intraday.risk.config import IntradayRiskConfig
from app.intraday.risk.schemas import IntradaySizingMethod, SizingDecision


def compute_intraday_position_size(
    *,
    symbol: str,
    method: IntradaySizingMethod,
    available_capital: float,
    entry_price: float,
    stop_loss_distance: float | None = None,
    atr: float | None = None,
    realized_vol: float | None = None,
    bar_dollar_volume: float | None = None,
    risk_budget_fraction: float = 1.0,
    lot_size: int = 1,
    existing_exposure: float = 0.0,
    config: IntradayRiskConfig | None = None,
) -> SizingDecision:
    """Compute explainable, constraint-capped share quantity for one trade."""
    cfg = config or IntradayRiskConfig()
    sym = symbol.strip().upper()

    def _reject(reason: str) -> SizingDecision:
        return SizingDecision(
            symbol=sym,
            method=method,
            approved=False,
            quantity=0,
            notional=0.0,
            risk_amount=0.0,
            explanation=f"Sizing rejected for {sym}: {reason}",
            rejection_reason=reason,
        )

    if available_capital <= 0 or entry_price <= 0 or lot_size < 1:
        return _reject("Invalid capital, entry price, or lot size.")

    bounded_fraction = min(1.0, max(0.0, risk_budget_fraction))
    risk_budget = available_capital * cfg.max_risk_per_trade_pct * bounded_fraction
    if method in (IntradaySizingMethod.FIXED_FRACTIONAL_RISK, IntradaySizingMethod.RISK_BUDGET, IntradaySizingMethod.EQUAL_RISK):
        if stop_loss_distance is None or stop_loss_distance <= 0:
            return _reject("Positive stop_loss_distance required.")
        raw_qty = risk_budget / stop_loss_distance
    elif method == IntradaySizingMethod.ATR_BASED:
        if atr is None or atr <= 0:
            return _reject("Positive ATR required for ATR-based sizing.")
        stop_loss_distance = 2.0 * atr
        raw_qty = risk_budget / stop_loss_distance
    elif method == IntradaySizingMethod.VOLATILITY_TARGETED:
        if realized_vol is None or realized_vol <= 0:
            return _reject("Positive realized_vol required for volatility-targeted sizing.")
        target_notional = risk_budget / realized_vol
        raw_qty = target_notional / entry_price
        stop_loss_distance = stop_loss_distance or (entry_price * realized_vol)
    elif method == IntradaySizingMethod.LIQUIDITY_CONSTRAINED:
        if bar_dollar_volume is None or bar_dollar_volume <= 0:
            return _reject("Positive bar_dollar_volume required for liquidity-constrained sizing.")
        max_liq_notional = bar_dollar_volume * cfg.max_order_participation
        raw_qty = max_liq_notional / entry_price
        stop_loss_distance = stop_loss_distance or 0.0
    else:
        return _reject(f"Unsupported sizing method: {method}")

    # Apply max per-instrument exposure cap
    max_inst_notional = max(0.0, available_capital * cfg.max_capital_per_instrument_pct - max(0.0, existing_exposure))
    capped_notional = min(raw_qty * entry_price, max_inst_notional)

    # Apply liquidity participation cap whenever bar_dollar_volume is known
    if bar_dollar_volume is not None and bar_dollar_volume > 0:
        capped_notional = min(capped_notional, bar_dollar_volume * cfg.max_order_participation)

    qty = int(math.floor(capped_notional / entry_price / lot_size)) * lot_size
    if qty <= 0:
        return _reject("Computed quantity after caps and lot rounding is zero.")

    final_notional = qty * entry_price
    final_risk = qty * (stop_loss_distance or 0.0)
    return SizingDecision(
        symbol=sym,
        method=method,
        approved=True,
        quantity=qty,
        notional=round(final_notional, 4),
        risk_amount=round(final_risk, 4),
        explanation=(
            f"Sized {qty} units of {sym} using {method.value} "
            f"(notional={final_notional:.2f}, risk={final_risk:.2f})."
        ),
    )
