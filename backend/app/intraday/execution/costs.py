"""Versioned configurable intraday transaction cost calculations."""

from __future__ import annotations

from app.intraday.execution.schemas import IntradayCostConfig


def estimate_intraday_cost(
    notional: float,
    side: str,
    config: IntradayCostConfig | None = None,
) -> dict[str, float]:
    if notional < 0:
        raise ValueError("notional must be non-negative.")
    s = side.strip().lower()
    if s not in {"buy", "sell"}:
        raise ValueError("side must be 'buy' or 'sell'.")

    cfg = config or IntradayCostConfig()
    bps = 1e-4
    brokerage = notional * cfg.brokerage_bps * bps
    stt = notional * (cfg.stt_sell_bps * bps if s == "sell" else 0.0)
    exchange = notional * cfg.exchange_txn_bps * bps
    sebi = notional * cfg.sebi_charge_bps * bps
    gst = (brokerage + exchange + sebi) * cfg.gst_rate
    stamp = notional * (cfg.stamp_duty_buy_bps * bps if s == "buy" else 0.0)
    total = brokerage + stt + exchange + sebi + gst + stamp
    return {
        "brokerage": round(brokerage, 4),
        "stt": round(stt, 4),
        "exchange": round(exchange, 4),
        "sebi": round(sebi, 4),
        "gst": round(gst, 4),
        "stamp_duty": round(stamp, 4),
        "total_cost": round(total, 4),
    }
