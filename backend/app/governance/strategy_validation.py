"""Track-aware batch strategy validation runner."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.governance.schemas import TrackIdentity
from app.governance.statistical_tests import compute_deflated_sharpe_ratio


def validate_strategy_batch(
    strategy_returns: dict[str, pd.Series],
    *,
    track: TrackIdentity,
    benchmark_returns: pd.Series | None = None,
    periods_per_year: int = 252,
    num_trials: int | None = None,
) -> pd.DataFrame:
    """Evaluate net risk-adjusted metrics and DSR across a track's candidate strategies."""
    trials = num_trials if num_trials is not None else max(1, len(strategy_returns))
    rows = []

    for sid, ret_s in strategy_returns.items():
        r = pd.to_numeric(ret_s, errors="coerce").dropna().to_numpy(dtype="float64")
        if len(r) < 10:
            rows.append(
                {
                    "track": track.value,
                    "strategy_id": sid,
                    "status": "INSUFFICIENT_DATA",
                    "n_obs": len(r),
                    "total_return": None,
                    "sharpe": None,
                    "sortino": None,
                    "max_drawdown": None,
                    "calmar": None,
                    "cvar_95": None,
                    "excess_total_return": None,
                    "dsr": None,
                }
            )
            continue

        eq = np.cumprod(1.0 + r)
        total_ret = float(eq[-1] - 1.0)
        std = float(np.std(r, ddof=1))
        sharpe = float((np.mean(r) / std) * np.sqrt(periods_per_year)) if std > 0 else None
        down = r[r < 0]
        down_std = float(np.std(down, ddof=1)) if len(down) > 1 else 0.0
        sortino = float((np.mean(r) / down_std) * np.sqrt(periods_per_year)) if down_std > 0 else None

        peaks = np.maximum.accumulate(eq)
        max_dd = float(np.max(1.0 - eq / peaks))
        years = len(r) / float(periods_per_year)
        cagr = float(eq[-1] ** (1.0 / years) - 1.0) if years > 0 and eq[-1] > 0 else None
        calmar = float(cagr / max_dd) if (cagr is not None and max_dd > 0) else None
        cutoff = float(np.quantile(r, 0.05))
        cvar = float(-np.mean(r[r <= cutoff]))

        excess_ret: float | None = None
        if benchmark_returns is not None:
            br = pd.to_numeric(benchmark_returns, errors="coerce").dropna().to_numpy(dtype="float64")
            if len(br) == len(r):
                excess_ret = float(total_ret - (np.prod(1.0 + br) - 1.0))

        dsr = compute_deflated_sharpe_ratio(r, num_trials=trials)
        rows.append(
            {
                "track": track.value,
                "strategy_id": sid,
                "status": "EVALUATED",
                "n_obs": len(r),
                "total_return": round(total_ret, 6),
                "sharpe": round(sharpe, 6) if sharpe is not None else None,
                "sortino": round(sortino, 6) if sortino is not None else None,
                "max_drawdown": round(max_dd, 6),
                "calmar": round(calmar, 6) if calmar is not None else None,
                "cvar_95": round(cvar, 6),
                "excess_total_return": round(excess_ret, 6) if excess_ret is not None else None,
                "dsr": dsr,
            }
        )

    return pd.DataFrame(rows)
