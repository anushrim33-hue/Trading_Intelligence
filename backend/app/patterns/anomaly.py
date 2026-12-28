"""Anomaly & market stress detection separating genuine market shocks from bad data."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.patterns.schemas import AnomalyEvent


def detect_return_and_volume_anomalies(
    df: pd.DataFrame,
    *,
    track: str,
    z_threshold: float = 3.5,
) -> list[AnomalyEvent]:
    """Flag abnormal market moves and corrupted/NaN input rows separately."""
    events: list[AnomalyEvent] = []
    if df.empty:
        return events

    work = df.copy()
    if "timestamp" not in work.columns:
        return events

    for col, atype in [("return", "ABNORMAL_RETURN"), ("volume", "ABNORMAL_VOLUME")]:
        if col not in work.columns:
            continue
        vals = pd.to_numeric(work[col], errors="coerce")

        # Separate corrupted/missing input records from genuine market shocks
        bad_mask = vals.isna() | (~np.isfinite(vals)) | (vals < 0 if col == "volume" else False)
        for idx in work.index[bad_mask]:
            events.append(
                AnomalyEvent(
                    timestamp=str(work.loc[idx, "timestamp"]),
                    track=track,
                    symbol=str(work.loc[idx, "symbol"]) if "symbol" in work.columns else None,
                    anomaly_type=f"DATA_CORRUPTION_{col.upper()}",
                    source_kind="data_quality_anomaly",
                    severity="high",
                    score=float("nan") if pd.isna(vals.loc[idx]) else float(vals.loc[idx]),
                    explanation=f"Invalid/missing {col} observation; exclude from model training.",
                )
            )

        clean = vals.loc[~bad_mask]
        if len(clean) >= 10:
            med = float(clean.median())
            mad = float((clean - med).abs().median())
            scale = 1.4826 * mad
            if scale > 0:
                z = (clean - med) / scale
                for idx in clean.index[z.abs() >= z_threshold]:
                    z_val = float(z.loc[idx])
                    events.append(
                        AnomalyEvent(
                            timestamp=str(work.loc[idx, "timestamp"]),
                            track=track,
                            symbol=str(work.loc[idx, "symbol"]) if "symbol" in work.columns else None,
                            anomaly_type=atype,
                            source_kind="market_anomaly",
                            severity="high" if abs(z_val) >= 5.0 else "medium",
                            score=round(z_val, 4),
                            explanation=f"Genuine {col} outlier detected (robust z={z_val:.2f}).",
                        )
                    )
    return events
