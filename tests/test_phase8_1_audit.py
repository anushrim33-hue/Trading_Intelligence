"""Phase 8.1 technical audit regression tests."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.patterns.factor_interactions import analyze_factor_interactions
from app.patterns.pattern_discovery import detect_volatility_expansion
from app.patterns.regime import classify_regime_snapshot, fit_probabilistic_gmm_regimes
from app.patterns.schemas import MarketRegimeLabel
from app.patterns.signal_decay import analyze_signal_decay


def test_gmm_rejects_constant_features() -> None:
    const_df = pd.DataFrame({"ret": [0.01] * 20, "vol": [0.02] * 20})
    with pytest.raises(ValueError, match="non-constant"):
        fit_probabilistic_gmm_regimes(const_df, n_components=2)


def test_regime_explanation_consistent_when_uncertain() -> None:
    r = classify_regime_snapshot(
        timestamp="2025-01-02",
        track="positional",
        trend_return=0.05,
        realized_vol=0.16,
        vol_baseline=0.10,  # vol_ratio = 1.6 >= 1.5 -> top_prob = 0.55 < 0.60
        prev_regime=MarketRegimeLabel.SIDEWAYS_RANGING,
    )
    assert r.primary_regime == MarketRegimeLabel.UNCERTAIN
    assert r.is_uncertain is True
    assert r.is_transition is False
    assert "Classified uncertain" in r.explanation


def test_factor_interactions_enforces_min_periods() -> None:
    tiny = pd.DataFrame({"F1": [1.0, 2.0, 3.0], "F2": [2.0, 4.0, 6.0]})
    report = analyze_factor_interactions(tiny, track="positional", as_of="2025-01-02", min_periods=10)
    assert report.pairwise_pearson["F1"]["F2"] is None
    assert report.redundant_pairs == []


def test_signal_decay_constant_series_no_false_positive_or_nan_half_life() -> None:
    const_ic = pd.Series([0.05] * 60)
    rep = analyze_signal_decay(const_ic, entity_id="F16", track="positional")
    assert rep.statistically_meaningful is False
    assert rep.estimated_half_life_periods is None
    assert rep.alert_level == "OK"


def test_volatility_expansion_pattern_detection() -> None:
    rng = np.random.default_rng(11)
    rets = pd.Series(np.concatenate([rng.normal(0, 0.005, 30), rng.normal(0, 0.03, 20)]))
    pat = detect_volatility_expansion(rets, track="positional", horizon_label="20d")
    assert pat.pattern_id == "PAT_VOL_EXPANSION"
    assert pat.occurrence_count > 0
    assert pat.oos_validated is False
