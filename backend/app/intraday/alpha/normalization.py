"""Robust cross-sectional normalization for Track B intraday factors only."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.schemas import IntradayFactorDirection, IntradayFactorSpec

MAD_SCALE = 1.4826


def normalize_intraday_factor(
    factor_df: pd.DataFrame,
    spec: IntradayFactorSpec,
    *,
    clip: float = 3.0,
) -> pd.DataFrame:
    """Compute clipped median/MAD z-score with direction reversal and NaN preservation."""
    if factor_df.empty:
        return pd.DataFrame(columns=["symbol", "raw_value", "normalized_z"])

    work = factor_df.copy()
    raw = pd.to_numeric(work["value"], errors="coerce").astype("float64")
    valid = raw.dropna()
    if valid.empty:
        z = pd.Series(np.nan, index=work.index, dtype="float64")
    else:
        med = float(valid.median())
        mad = float((valid - med).abs().median())
        scale = MAD_SCALE * mad
        if scale == 0.0 or not np.isfinite(scale):
            z = pd.Series(np.nan, index=work.index, dtype="float64")
        else:
            z = ((raw - med) / scale).clip(lower=-clip, upper=clip)
            if spec.direction == IntradayFactorDirection.LOWER_IS_BETTER:
                z = -z

    return pd.DataFrame(
        {
            "symbol": work["symbol"].astype(str).str.strip().str.upper(),
            "raw_value": raw,
            "normalized_z": z,
        }
    )
