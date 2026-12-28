"""Intraday liquidity controls: ADV, relative volume, participation, quote spread."""

from __future__ import annotations

from app.intraday.risk.config import IntradayRiskConfig
from app.intraday.risk.schemas import RiskCheckDecision


def evaluate_liquidity_risk(
    *,
    bar_dollar_volume: float | None,
    relative_volume: float | None = None,
    order_notional: float = 0.0,
    spread_bps: float | None = None,
    config: IntradayRiskConfig | None = None,
) -> list[RiskCheckDecision]:
    cfg = config or IntradayRiskConfig()
    decisions: list[RiskCheckDecision] = []

    if bar_dollar_volume is None or bar_dollar_volume < cfg.min_dollar_volume:
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_LIQ_DOLLAR_VOL",
                scope="liquidity",
                passed=False,
                observed_value=bar_dollar_volume,
                limit_value=cfg.min_dollar_volume,
                reason="Insufficient intraday dollar volume.",
            )
        )
    else:
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_LIQ_DOLLAR_VOL",
                scope="liquidity",
                passed=True,
                observed_value=bar_dollar_volume,
                limit_value=cfg.min_dollar_volume,
                reason="Dollar volume meets minimum threshold.",
            )
        )
        participation = order_notional / bar_dollar_volume if bar_dollar_volume > 0 else 1.0
        p_ok = participation <= cfg.max_order_participation
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_LIQ_PARTICIPATION",
                scope="liquidity",
                passed=p_ok,
                observed_value=round(participation, 6),
                limit_value=cfg.max_order_participation,
                reason="Order participation within limit." if p_ok else "Order exceeds max participation rate.",
            )
        )

    if relative_volume is not None:
        r_ok = relative_volume >= cfg.min_relative_volume
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_LIQ_REL_VOL",
                scope="liquidity",
                passed=r_ok,
                observed_value=relative_volume,
                limit_value=cfg.min_relative_volume,
                reason="Relative volume OK." if r_ok else "Relative volume below minimum.",
            )
        )

    if spread_bps is not None:
        s_ok = spread_bps <= cfg.max_spread_bps
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_LIQ_SPREAD",
                scope="liquidity",
                passed=s_ok,
                observed_value=spread_bps,
                limit_value=cfg.max_spread_bps,
                reason="Bid-ask spread OK." if s_ok else "Bid-ask spread exceeds cap.",
            )
        )

    return decisions
