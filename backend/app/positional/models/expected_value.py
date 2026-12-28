"""Cost-aware expected value calculation separating gross and net returns.

Formula:
    EV_net = p * mean_positive_return - (1 - p) * mean_absolute_negative_return - round_trip_cost

A positive predicted gross excess return alone NEVER triggers an actionable signal:
both positive net expected value AND passing hard control gates are required.
"""

from __future__ import annotations

import numpy as np

from app.positional.models.schemas import ExpectedValueResult


def compute_cost_aware_ev(
    *,
    prob_outperform: float | None,
    mean_positive_return: float | None,
    mean_abs_negative_return: float | None,
    round_trip_cost: float = 0.003,  # e.g., 30 bps default placeholder
    hard_gate_passed: bool = True,
) -> ExpectedValueResult:
    """Compute gross and cost-adjusted net expected value for one prediction."""
    if round_trip_cost < 0:
        raise ValueError("round_trip_cost must be non-negative.")

    if (
        prob_outperform is None
        or mean_positive_return is None
        or mean_abs_negative_return is None
        or not np.isfinite(prob_outperform)
        or not np.isfinite(mean_positive_return)
        or not np.isfinite(mean_abs_negative_return)
    ):
        return ExpectedValueResult(
            prob_outperform=prob_outperform,
            mean_positive_return=mean_positive_return,
            mean_abs_negative_return=mean_abs_negative_return,
            round_trip_cost=round_trip_cost,
            ev_gross=None,
            ev_net=None,
            hard_gate_passed=hard_gate_passed,
            is_actionable=False,
            reason="Missing probability or conditional return estimate; EV preserved as None.",
        )

    if mean_positive_return < 0:
        raise ValueError("mean_positive_return must be non-negative.")
    if mean_abs_negative_return < 0:
        raise ValueError("mean_abs_negative_return must be non-negative.")

    p = float(np.clip(prob_outperform, 0.0, 1.0))
    ev_gross = (p * float(mean_positive_return)) - ((1.0 - p) * abs(float(mean_abs_negative_return)))
    ev_net = ev_gross - float(round_trip_cost)

    if not hard_gate_passed:
        return ExpectedValueResult(
            prob_outperform=p,
            mean_positive_return=float(mean_positive_return),
            mean_abs_negative_return=abs(float(mean_abs_negative_return)),
            round_trip_cost=round_trip_cost,
            ev_gross=round(ev_gross, 8),
            ev_net=round(ev_net, 8),
            hard_gate_passed=False,
            is_actionable=False,
            reason="Blocked by failed hard control gate.",
        )

    if ev_net <= 0.0:
        return ExpectedValueResult(
            prob_outperform=p,
            mean_positive_return=float(mean_positive_return),
            mean_abs_negative_return=abs(float(mean_abs_negative_return)),
            round_trip_cost=round_trip_cost,
            ev_gross=round(ev_gross, 8),
            ev_net=round(ev_net, 8),
            hard_gate_passed=True,
            is_actionable=False,
            reason="Net expected value after round-trip cost is non-positive.",
        )

    return ExpectedValueResult(
        prob_outperform=p,
        mean_positive_return=float(mean_positive_return),
        mean_abs_negative_return=abs(float(mean_abs_negative_return)),
        round_trip_cost=round_trip_cost,
        ev_gross=round(ev_gross, 8),
        ev_net=round(ev_net, 8),
        hard_gate_passed=True,
        is_actionable=True,
        reason="Positive net expected value and hard gates passed.",
    )
