"""Next-eligible-bar order fill, partial fill, rejection, slippage, and impact simulator."""

from __future__ import annotations

import math

from app.intraday.execution.costs import estimate_intraday_cost
from app.intraday.execution.schemas import (
    IntradayCostConfig,
    OrderStatus,
    OrderType,
    SimulatedOrder,
)


def simulate_order_fill(
    order: SimulatedOrder,
    *,
    bar_open: float,
    bar_high: float,
    bar_low: float,
    bar_volume: float,
    max_participation: float = 0.05,
    cost_config: IntradayCostConfig | None = None,
) -> SimulatedOrder:
    """Simulate filling `order` strictly on the NEXT eligible bar (no lookahead)."""
    if order.status in (OrderStatus.FILLED, OrderStatus.CANCELLED, OrderStatus.REJECTED):
        raise ValueError(
            f"Cannot simulate fill for order '{order.order_id}' in terminal status '{order.status.value}'."
        )
    if order.remaining_quantity <= 0:
        raise ValueError(f"Order '{order.order_id}' has zero remaining quantity.")

    cfg = cost_config or IntradayCostConfig()
    if bar_open <= 0 or bar_high < bar_low or bar_volume <= 0:
        return order.model_copy(
            update={
                "status": OrderStatus.REJECTED,
                "rejection_reason": "INVALID_OR_ILLIQUID_NEXT_BAR",
            }
        )

    # Participation limit -> partial fill or rejection
    max_fillable_qty = int(math.floor(bar_volume * max_participation))
    if max_fillable_qty <= 0:
        return order.model_copy(
            update={
                "status": OrderStatus.REJECTED,
                "rejection_reason": "ZERO_PARTICIPATION_CAPACITY",
            }
        )

    # Limit order price check (with price improvement when bar opens better than limit)
    if order.order_type == OrderType.LIMIT:
        if order.limit_price is None or order.limit_price <= 0:
            return order.model_copy(
                update={
                    "status": OrderStatus.REJECTED,
                    "rejection_reason": "INVALID_LIMIT_PRICE",
                }
            )
        if order.side == "buy" and bar_low > order.limit_price:
            return order.model_copy(
                update={
                    "status": OrderStatus.CANCELLED,
                    "rejection_reason": "LIMIT_NOT_REACHED",
                }
            )
        if order.side == "sell" and bar_high < order.limit_price:
            return order.model_copy(
                update={
                    "status": OrderStatus.CANCELLED,
                    "rejection_reason": "LIMIT_NOT_REACHED",
                }
            )
        ref_price = (
            min(bar_open, order.limit_price)
            if order.side == "buy"
            else max(bar_open, order.limit_price)
        )
    else:
        ref_price = bar_open

    fill_qty_now = min(order.remaining_quantity, max_fillable_qty)
    total_filled_qty = order.filled_quantity + fill_qty_now
    participation = fill_qty_now / bar_volume
    slippage_bps = cfg.base_slippage_bps
    impact_bps = cfg.impact_coeff * math.sqrt(max(0.0, participation))
    total_adverse_bps = slippage_bps + impact_bps

    sign = 1.0 if order.side == "buy" else -1.0
    fill_price_now = ref_price * (1.0 + sign * total_adverse_bps * 1e-4)
    notional_now = fill_qty_now * fill_price_now

    prev_notional = order.filled_quantity * (order.avg_fill_price or 0.0)
    weighted_avg_price = (prev_notional + notional_now) / total_filled_qty

    slip_cost_now = fill_qty_now * ref_price * slippage_bps * 1e-4
    imp_cost_now = fill_qty_now * ref_price * impact_bps * 1e-4
    txn_cost_now = estimate_intraday_cost(notional_now, order.side, cfg)["total_cost"]

    status = OrderStatus.FILLED if total_filled_qty >= order.quantity else OrderStatus.PARTIALLY_FILLED
    return order.model_copy(
        update={
            "status": status,
            "filled_quantity": total_filled_qty,
            "avg_fill_price": round(weighted_avg_price, 6),
            "slippage_cost": round(order.slippage_cost + slip_cost_now, 4),
            "market_impact_cost": round(order.market_impact_cost + imp_cost_now, 4),
            "transaction_cost": round(order.transaction_cost + txn_cost_now, 4),
        }
    )
