"""Intraday position-level and portfolio-level exposure, correlation, and drawdown checks."""

from __future__ import annotations

import numpy as np

from app.intraday.risk.config import IntradayRiskConfig
from app.intraday.risk.schemas import RiskCheckDecision


def evaluate_position_and_portfolio_risk(
    *,
    capital: float,
    proposed_notional: float,
    symbol: str,
    sector: str,
    current_positions: dict[str, float],
    sector_map: dict[str, str],
    daily_pnl: float = 0.0,
    peak_equity: float | None = None,
    current_equity: float | None = None,
    max_pairwise_corr: float | None = None,
    config: IntradayRiskConfig | None = None,
) -> list[RiskCheckDecision]:
    cfg = config or IntradayRiskConfig()
    decisions: list[RiskCheckDecision] = []
    if capital <= 0:
        return [
            RiskCheckDecision(
                rule_id="IR_INVALID_CAPITAL",
                scope="position",
                passed=False,
                reason="Capital must be strictly positive.",
            )
        ]

    sym = symbol.strip().upper()
    inst_pct = (abs(current_positions.get(sym, 0.0)) + proposed_notional) / capital
    decisions.append(
        RiskCheckDecision(
            rule_id="IR_MAX_INSTRUMENT",
            scope="position",
            passed=inst_pct <= cfg.max_capital_per_instrument_pct + 1e-9,
            observed_value=round(inst_pct, 6),
            limit_value=cfg.max_capital_per_instrument_pct,
            reason="Instrument exposure within limit." if inst_pct <= cfg.max_capital_per_instrument_pct + 1e-9 else "Instrument exposure limit exceeded.",
        )
    )

    n_pos = len([s for s, v in current_positions.items() if abs(v) > 0]) + (0 if sym in current_positions else 1)
    decisions.append(
        RiskCheckDecision(
            rule_id="IR_MAX_POSITIONS",
            scope="position",
            passed=n_pos <= cfg.max_simultaneous_positions,
            observed_value=float(n_pos),
            limit_value=float(cfg.max_simultaneous_positions),
            reason="Simultaneous position count OK." if n_pos <= cfg.max_simultaneous_positions else "Maximum simultaneous positions reached.",
        )
    )

    gross_pct = (sum(abs(v) for v in current_positions.values()) + proposed_notional) / capital
    decisions.append(
        RiskCheckDecision(
            rule_id="IR_MAX_GROSS",
            scope="portfolio",
            passed=gross_pct <= cfg.max_gross_exposure_pct + 1e-9,
            observed_value=round(gross_pct, 6),
            limit_value=cfg.max_gross_exposure_pct,
            reason="Gross exposure OK." if gross_pct <= cfg.max_gross_exposure_pct + 1e-9 else "Gross exposure limit exceeded.",
        )
    )

    net_pct = abs(sum(current_positions.values()) + proposed_notional) / capital
    decisions.append(
        RiskCheckDecision(
            rule_id="IR_MAX_NET",
            scope="portfolio",
            passed=net_pct <= cfg.max_net_exposure_pct + 1e-9,
            observed_value=round(net_pct, 6),
            limit_value=cfg.max_net_exposure_pct,
            reason="Net exposure OK." if net_pct <= cfg.max_net_exposure_pct + 1e-9 else "Net exposure limit exceeded.",
        )
    )

    sec_key = sector.strip().upper()
    sec_val = sum(abs(v) for s, v in current_positions.items() if sector_map.get(s, "UNKNOWN").upper() == sec_key) + proposed_notional
    sec_pct = sec_val / capital
    decisions.append(
        RiskCheckDecision(
            rule_id="IR_MAX_SECTOR",
            scope="portfolio",
            passed=sec_pct <= cfg.max_sector_exposure_pct + 1e-9,
            observed_value=round(sec_pct, 6),
            limit_value=cfg.max_sector_exposure_pct,
            reason="Sector exposure OK." if sec_pct <= cfg.max_sector_exposure_pct + 1e-9 else f"Sector '{sec_key}' exposure limit exceeded.",
        )
    )

    if max_pairwise_corr is not None and np.isfinite(max_pairwise_corr):
        c_ok = abs(max_pairwise_corr) <= cfg.max_correlation
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_CORRELATION",
                scope="portfolio",
                passed=c_ok,
                observed_value=round(float(max_pairwise_corr), 4),
                limit_value=cfg.max_correlation,
                reason="Correlation concentration OK." if c_ok else "Correlation concentration exceeds limit.",
            )
        )

    daily_loss_pct = max(0.0, -daily_pnl / capital)
    decisions.append(
        RiskCheckDecision(
            rule_id="IR_DAILY_LOSS",
            scope="drawdown",
            passed=daily_loss_pct < cfg.max_daily_loss_pct,
            observed_value=round(daily_loss_pct, 6),
            limit_value=cfg.max_daily_loss_pct,
            reason="Daily loss within limit." if daily_loss_pct < cfg.max_daily_loss_pct else "Daily loss hard limit breached.",
        )
    )

    if peak_equity is not None and current_equity is not None and peak_equity > 0:
        dd = max(0.0, (peak_equity - current_equity) / peak_equity)
        decisions.append(
            RiskCheckDecision(
                rule_id="IR_PORTFOLIO_DRAWDOWN",
                scope="drawdown",
                passed=dd < cfg.max_portfolio_drawdown_pct,
                observed_value=round(dd, 6),
                limit_value=cfg.max_portfolio_drawdown_pct,
                reason="Portfolio drawdown within limit." if dd < cfg.max_portfolio_drawdown_pct else "Portfolio max drawdown breached.",
            )
        )

    return decisions
