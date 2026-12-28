"""Shared validation and chronological slicing utilities for pattern intelligence."""

from __future__ import annotations

import pandas as pd


def clean_numeric_series(series: pd.Series) -> pd.Series:
    """Convert to float64 and drop NaN/non-numeric entries without filling with zero."""
    return pd.to_numeric(series, errors="coerce").dropna().astype("float64")


def split_chronological_fit_window(
    df: pd.DataFrame,
    fit_fraction: float = 0.70,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a time-ordered DataFrame chronologically so future rows never leak into fitting."""
    if not (0.1 <= fit_fraction <= 1.0):
        raise ValueError("fit_fraction must be between 0.1 and 1.0.")
    cut = max(1, int(len(df) * fit_fraction))
    return df.iloc[:cut].copy(), df.iloc[cut:].copy()
