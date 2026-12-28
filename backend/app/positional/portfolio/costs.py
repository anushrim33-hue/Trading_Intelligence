"""Versioned, configurable Indian equity transaction cost model (no double counting)."""

from __future__ import annotations

from app.positional.portfolio.schemas import CostBreakdown, TransactionCostConfig


def estimate_trade_cost(
    notional: float,
    side: str,
    config: TransactionCostConfig | None = None,
) -> CostBreakdown:
    """Compute itemized research-grade transaction cost for a buy or sell trade."""
    if notional < 0:
        raise ValueError("notional must be non-negative.")
    normalized_side = side.strip().lower()
    if normalized_side not in {"buy", "sell"}:
        raise ValueError("side must be 'buy' or 'sell'.")

    cfg = config or TransactionCostConfig()
    bps = 1e-4

    brokerage = notional * cfg.brokerage_bps * bps
    stt = notional * (cfg.stt_buy_bps if normalized_side == "buy" else cfg.stt_sell_bps) * bps
    exchange_charges = notional * cfg.exchange_txn_bps * bps
    sebi_charges = notional * cfg.sebi_charge_bps * bps
    gst = (brokerage + exchange_charges + sebi_charges) * cfg.gst_rate
    stamp_duty = notional * (cfg.stamp_duty_buy_bps if normalized_side == "buy" else 0.0) * bps
    slippage = notional * cfg.slippage_bps * bps
    market_impact = notional * cfg.market_impact_bps * bps

    total = brokerage + stt + exchange_charges + sebi_charges + gst + stamp_duty + slippage + market_impact
    total_bps = (total / notional) * 1e4 if notional > 0 else 0.0

    return CostBreakdown(
        notional=round(notional, 4),
        side=normalized_side,
        brokerage=round(brokerage, 4),
        stt=round(stt, 4),
        exchange_charges=round(exchange_charges, 4),
        sebi_charges=round(sebi_charges, 4),
        gst=round(gst, 4),
        stamp_duty=round(stamp_duty, 4),
        slippage=round(slippage, 4),
        market_impact=round(market_impact, 4),
        total_cost=round(total, 4),
        total_cost_bps=round(total_bps, 4),
    )


def estimate_round_trip_cost_rate(config: TransactionCostConfig | None = None) -> float:
    """Return total round-trip cost (buy + sell) as a decimal fraction of notional."""
    buy = estimate_trade_cost(1.0, "buy", config)
    sell = estimate_trade_cost(1.0, "sell", config)
    return float(buy.total_cost + sell.total_cost)


def compute_breakeven_cost_bps(gross_return: float, turnover: float) -> float | None:
    """Return break-even one-way cost in bps before gross alpha is exhausted."""
    if turnover <= 0:
        return None
    return float((gross_return / turnover) * 1e4)
