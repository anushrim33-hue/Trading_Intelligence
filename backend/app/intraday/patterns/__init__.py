"""Track B — Intraday Pattern Intelligence (1m/5m / 15-30-60m horizons only).

Never mixes positional daily features, labels, normalization windows, or validation folds.
"""

from __future__ import annotations

import pandas as pd

from app.patterns.anomaly import detect_return_and_volume_anomalies
from app.patterns.factor_interactions import analyze_factor_interactions
from app.patterns.pattern_discovery import detect_volatility_contraction_breakout
from app.patterns.regime import classify_regime_snapshot
from app.patterns.signal_decay import analyze_signal_decay

TRACK_NAME = "intraday"


def classify_intraday_regime(**kwargs):
    return classify_regime_snapshot(track=TRACK_NAME, **kwargs)


def analyze_intraday_factor_interactions(factor_matrix: pd.DataFrame, as_of: str, **kwargs):
    return analyze_factor_interactions(factor_matrix, track=TRACK_NAME, as_of=as_of, **kwargs)


def analyze_intraday_signal_decay(ic_series: pd.Series, entity_id: str, **kwargs):
    return analyze_signal_decay(ic_series, entity_id=entity_id, track=TRACK_NAME, **kwargs)


def detect_intraday_vol_contraction(returns: pd.Series, horizon_label: str = "15m", **kwargs):
    return detect_volatility_contraction_breakout(returns, track=TRACK_NAME, horizon_label=horizon_label, **kwargs)


def detect_intraday_anomalies(df: pd.DataFrame, **kwargs):
    return detect_return_and_volume_anomalies(df, track=TRACK_NAME, **kwargs)
