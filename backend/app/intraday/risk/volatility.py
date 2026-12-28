"""Intraday volatility controls: realized vol, ATR, spike detection, exposure scaling."""

from __future__ import annotations

from app.intraday.risk.config import IntradayRiskConfig
from app.intraday.risk.schemas import RiskCheckDecision


def evaluate_volatility_risk(
    *,
    realized_vol: float | None,
    baseline_vol: float | None = None,
    atr: float | None = None,
    entry_price: float | None = None,
    config: IntradayRiskConfig | None = None,
) -> tuple[list[RiskCheckDecision], float]:
    """Return volatility risk decisions and a bounded exposure scale factor in [0, 1]."""
    cfg = config or IntradayRiskConfig()
    decisions: list[RiskCheckDecision] = []
    scale = 1.0

    if realized_vol is None or realized_vol < 0:
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_VOL_MISSING",
                scope="volatility",
                passed=False,
                observed_value=realized_vol,
                limit_value=cfg.max_realized_vol,
                reason="Realized volatility missing or invalid.",
            )
        )
        return decisions, 0.0

    vol_ok = realized_vol <= cfg.max_realized_vol
    decisions.append(
        RiskCheckDecision(
            rule_id="IR_VOL_LIMIT",
            scope="volatility",
            passed=vol_ok,
            observed_value=realized_vol,
            limit_value=cfg.max_realized_vol,
            reason="Realized volatility within limit." if vol_ok else "Realized volatility exceeds cap.",
        )
    )
    if not vol_ok:
        scale = 0.0

    if baseline_vol is not None and baseline_vol > 0:
        ratio = realized_vol / baseline_vol
        spike_ok = ratio <= cfg.vol_spike_multiple
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_VOL_SPIKE",
                scope="volatility",
                passed=spike_ok,
                observed_value=round(ratio, 4),
                limit_value=cfg.vol_spike_multiple,
                reason="No volatility spike." if spike_ok else f"Volatility spike detected ({ratio:.2f}x baseline).",
            )
        )
        if not spike_ok:
            scale = min(scale, 0.5)

    if atr is not None and entry_price is not None and entry_price > 0:
        atr_pct = atr / entry_price
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_ATR_CHECK",
                scope="volatility",
                passed=atr_pct <= cfg.max_realized_vol,
                is_hard_veto=False,
                observed_value=round(atr_pct, 6),
                limit_value=cfg.max_realized_vol,
                reason="ATR% check evaluated.",
            )
        )

    return decisions, scale
