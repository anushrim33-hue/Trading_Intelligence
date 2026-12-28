"""Common comparison framework enforcing apples-to-apples strategy evaluation."""

from __future__ import annotations

import pandas as pd


def compare_strategies(
    results_by_strategy: dict[str, dict[str, float | None]],
    *,
    num_trials: int = 1,
    min_observations_warning: int = 252,
    observation_count: int | None = None,
) -> dict[str, object]:
    """Compare strategies side-by-side and attach explicit overfitting warnings."""
    rows = []
    for strat_id, metrics in results_by_strategy.items():
        rows.append({"strategy_id": strat_id, **metrics})
    table = pd.DataFrame(rows)

    warnings: list[str] = []
    if num_trials > 5:
        warnings.append(
            f"MULTIPLE_TESTING_RISK: {num_trials} strategy trials evaluated; apply DSR/PBO checks before selection."
        )
    if observation_count is not None and observation_count < min_observations_warning:
        warnings.append(
            f"SHORT_HISTORY_WARNING: only {observation_count} observations (< {min_observations_warning}); metrics are statistically fragile."
        )
    warnings.append(
        "DO_NOT_SELECT_ON_RETURN_ALONE: evaluate drawdown, turnover, costs, and out-of-sample robustness together."
    )

    return {
        "comparison_table": table,
        "num_trials": num_trials,
        "warnings": warnings,
    }
