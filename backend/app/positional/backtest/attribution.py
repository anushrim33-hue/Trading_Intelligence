"""Performance attribution by strategy, stock, sector, regime, cost, and risk event."""

from __future__ import annotations

import pandas as pd


def compute_pnl_attribution(
    pnl_records: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """Aggregate positive, negative, and net PnL contribution by `group_col`."""
    if pnl_records.empty or group_col not in pnl_records.columns or "pnl" not in pnl_records.columns:
        return pd.DataFrame(columns=[group_col, "positive_pnl", "negative_pnl", "net_pnl", "trade_count"])

    work = pnl_records.copy()
    work["pnl"] = pd.to_numeric(work["pnl"], errors="coerce").fillna(0.0)

    rows = []
    for key, grp in work.groupby(group_col, sort=True):
        vals = grp["pnl"]
        rows.append(
            {
                group_col: key,
                "positive_pnl": round(float(vals[vals > 0].sum()), 4),
                "negative_pnl": round(float(vals[vals < 0].sum()), 4),
                "net_pnl": round(float(vals.sum()), 4),
                "trade_count": int(len(grp)),
            }
        )
    return pd.DataFrame(rows).sort_values("net_pnl", ascending=False).reset_index(drop=True)
