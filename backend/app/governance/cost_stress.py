"""Configurable transaction-cost and execution stress-testing scenarios."""

from __future__ import annotations

from app.governance.schemas import StressScenarioResult


def run_cost_stress_scenarios(
    *,
    gross_return: float,
    base_total_cost: float,
    multipliers: tuple[float, ...] = (1.0, 1.5, 2.0, 3.0),
    extra_slippage_penalty: float = 0.002,
    delayed_execution_penalty: float = 0.001,
) -> list[StressScenarioResult]:
    """Evaluate net return survival across base, multiplied cost, slippage, and delay scenarios."""
    results: list[StressScenarioResult] = []
    for mult in multipliers:
        cost = base_total_cost * mult
        net = gross_return - cost
        results.append(
            StressScenarioResult(
                scenario_name=f"cost_{mult:.1f}x",
                cost_multiplier=mult,
                gross_return=round(gross_return, 6),
                total_cost=round(cost, 6),
                net_return=round(net, 6),
                survives_positive=net > 0.0,
            )
        )

    slip_cost = base_total_cost + extra_slippage_penalty
    results.append(
        StressScenarioResult(
            scenario_name="elevated_slippage_and_impact",
            cost_multiplier=round(slip_cost / base_total_cost, 4) if base_total_cost > 0 else 0.0,
            gross_return=round(gross_return, 6),
            total_cost=round(slip_cost, 6),
            net_return=round(gross_return - slip_cost, 6),
            survives_positive=(gross_return - slip_cost) > 0.0,
        )
    )

    delay_cost = base_total_cost + delayed_execution_penalty
    results.append(
        StressScenarioResult(
            scenario_name="delayed_execution",
            cost_multiplier=round(delay_cost / base_total_cost, 4) if base_total_cost > 0 else 0.0,
            gross_return=round(gross_return, 6),
            total_cost=round(delay_cost, 6),
            net_return=round(gross_return - delay_cost, 6),
            survives_positive=(gross_return - delay_cost) > 0.0,
        )
    )
    return results
