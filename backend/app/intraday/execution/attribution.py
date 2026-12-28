"""Intraday execution & risk PnL attribution helpers."""

from __future__ import annotations

import pandas as pd


def compute_intraday_attribution(records: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Aggregate gross PnL, slippage, transaction costs, and net PnL by `group_col`."""
    if records.empty or group_col not in records.columns:
        return pd.DataFrame(columns=[group_col, "gross_pnl", "slippage", "transaction_cost", "net_pnl", "count"])

    work = records.copy()
    for col in ("gross_pnl", "slippage", "transaction_cost"):
        if col not in work.columns:
            work[col] = 0.0
        work[col] = pd.to_numeric(work[col], errors="coerce").fillna(0.0)
    work["net_pnl"] = work["gross_pnl"] - work["slippage"] - work["transaction_cost"]

    rows = []
    for key, grp in work.groupby(group_col, sort=True):
        rows.append(
            {
                group_col: key,
                "gross_pnl": round(float(grp["gross_pnl"].sum()), 4),
                "slippage": round(float(grp["slippage"].sum()), 4),
                "transaction_cost": round(float(grp["transaction_cost"].sum()), 4),
                "net_pnl": round(float(grp["net_pnl"].sum()), 4),
                "count": int(len(grp)),
            }
        )
    return pd.DataFrame(rows).sort_values("net_pnl", ascending=False).reset_index(drop=True)
