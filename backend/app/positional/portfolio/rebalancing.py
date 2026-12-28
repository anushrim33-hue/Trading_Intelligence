"""Rebalancing trigger helpers (scheduled, threshold, and risk-triggered)."""

from __future__ import annotations

import pandas as pd

from app.positional.portfolio.schemas import RebalanceFrequency


def should_rebalance(
    *,
    frequency: RebalanceFrequency,
    current_date: pd.Timestamp,
    last_rebalance_date: pd.Timestamp | None,
    current_weights: dict[str, float],
    target_weights: dict[str, float],
    drift_threshold: float = 0.05,
    risk_triggered: bool = False,
) -> tuple[bool, str]:
    """Determine whether a rebalance should run on `current_date` (no look-ahead)."""
    if risk_triggered:
        return True, "RISK_TRIGGERED"
    if last_rebalance_date is None:
        return True, "INITIAL_REBALANCE"

    if frequency == RebalanceFrequency.MONTHLY:
        if (current_date.year, current_date.month) != (last_rebalance_date.year, last_rebalance_date.month):
            return True, "SCHEDULED_MONTHLY"
        return False, "NOT_DUE"

    if frequency == RebalanceFrequency.WEEKLY:
        if (current_date.year, current_date.isocalendar().week) != (
            last_rebalance_date.year,
            last_rebalance_date.isocalendar().week,
        ):
            return True, "SCHEDULED_WEEKLY"
        return False, "NOT_DUE"

    if frequency == RebalanceFrequency.THRESHOLD:
        all_syms = set(current_weights) | set(target_weights)
        max_drift = max(
            (abs(target_weights.get(s, 0.0) - current_weights.get(s, 0.0)) for s in all_syms),
            default=0.0,
        )
        if max_drift >= drift_threshold:
            return True, f"DRIFT_THRESHOLD_EXCEEDED:{max_drift:.4f}"
        return False, "WITHIN_DRIFT_BAND"

    return False, "NOT_DUE"
