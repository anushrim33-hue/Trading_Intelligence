"""Change-point detection, regime transition tracking, and explicit optional HMM guard."""

from __future__ import annotations

import importlib.util

import numpy as np
import pandas as pd

from app.patterns.base import clean_numeric_series
from app.patterns.schemas import MarketRegimeLabel


def is_hmm_available() -> bool:
    """Return True only when optional `hmmlearn` dependency is installed."""
    return importlib.util.find_spec("hmmlearn") is not None


def fit_hmm_regimes_or_raise(*args, **kwargs):
    """Explicit fail-closed guard for optional HMM regime detection."""
    if not is_hmm_available():
        raise RuntimeError(
            "Optional dependency 'hmmlearn' is not installed. "
            "HMM regime switching is unavailable; no silent substitution performed."
        )
    raise NotImplementedError("HMM fitting requires hmmlearn runtime configuration.")


def detect_change_points(
    series: pd.Series,
    *,
    window: int = 15,
    z_threshold: float = 2.5,
) -> list[dict]:
    """Detect statistically notable mean/volatility shift points chronologically (no lookahead)."""
    s = clean_numeric_series(series)
    if len(s) < window * 2:
        return []

    events: list[dict] = []
    for idx in range(window * 2, len(s)):
        prev_win = s.iloc[idx - window * 2 : idx - window]
        curr_win = s.iloc[idx - window : idx]
        prev_std = float(prev_win.std(ddof=1))
        if prev_std <= 1e-12:
            continue
        z_mean_shift = (float(curr_win.mean()) - float(prev_win.mean())) / (prev_std / np.sqrt(window))
        if abs(z_mean_shift) >= z_threshold:
            events.append(
                {
                    "position": idx,
                    "timestamp": str(s.index[idx]),
                    "z_shift": round(float(z_mean_shift), 4),
                    "prev_mean": round(float(prev_win.mean()), 6),
                    "curr_mean": round(float(curr_win.mean()), 6),
                }
            )
    return events


def summarize_regime_transitions(
    regimes: list[MarketRegimeLabel],
) -> dict[str, object]:
    """Count transitions and persistence across a chronological sequence of regimes."""
    if len(regimes) < 2:
        return {"transition_count": 0, "transitions": [], "persistence_ratio": 1.0 if regimes else 0.0}

    transitions = []
    same = 0
    for i in range(1, len(regimes)):
        if regimes[i] == regimes[i - 1]:
            same += 1
        else:
            transitions.append({"index": i, "from": regimes[i - 1].value, "to": regimes[i].value})
    return {
        "transition_count": len(transitions),
        "transitions": transitions,
        "persistence_ratio": round(same / (len(regimes) - 1), 4),
    }
