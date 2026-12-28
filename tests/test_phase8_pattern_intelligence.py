"""Phase 8 tests: regimes, GMM/K-Means clustering, patterns, interactions, decay, anomalies, suitability.

Deterministic synthetic fixtures only; zero real-market predictive claims.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.patterns import classify_intraday_regime, detect_intraday_anomalies
from app.patterns.regime import fit_kmeans_regimes, fit_probabilistic_gmm_regimes
from app.patterns.schemas import MarketRegimeLabel
from app.patterns.strategy_suitability import (
    create_adaptive_suggestion,
    score_strategy_regime_compatibility,
)
from app.positional.patterns import (
    analyze_positional_factor_interactions,
    analyze_positional_signal_decay,
    classify_positional_regime,
    detect_positional_vol_contraction,
)


def test_regime_classification_transition_and_uncertainty() -> None:
    bull = classify_positional_regime(
        timestamp="2025-01-02", trend_return=0.05, realized_vol=0.12, vol_baseline=0.12
    )
    assert bull.primary_regime == MarketRegimeLabel.BULL_TRENDING
    assert bull.is_uncertain is False

    stress = classify_positional_regime(
        timestamp="2025-01-03",
        trend_return=-0.04,
        realized_vol=0.35,
        vol_baseline=0.12,
        prev_regime=bull.primary_regime,
    )
    assert stress.primary_regime == MarketRegimeLabel.MARKET_STRESS
    assert stress.is_transition is True

    uncertain = classify_intraday_regime(
        timestamp="2025-01-03T10:00:00Z", trend_return=None, realized_vol=None, vol_baseline=None
    )
    assert uncertain.primary_regime == MarketRegimeLabel.UNCERTAIN
    assert uncertain.is_uncertain is True


def test_gmm_and_kmeans_clustering_deterministic() -> None:
    rng = np.random.default_rng(42)
    df = pd.DataFrame(
        {
            "ret": np.concatenate([rng.normal(-0.02, 0.005, 15), rng.normal(0.02, 0.005, 15)]),
            "vol": np.concatenate([rng.normal(0.03, 0.003, 15), rng.normal(0.01, 0.002, 15)]),
        }
    )
    gmm_out, gmm_meta = fit_probabilistic_gmm_regimes(df, n_components=2, random_state=42)
    assert gmm_meta["method"] == "GMM"
    assert len(gmm_out) == 30
    assert np.allclose(gmm_out["prob_0"] + gmm_out["prob_1"], 1.0)

    labels, inertia = fit_kmeans_regimes(df, n_clusters=2, random_state=42)
    assert len(labels) == 30 and inertia >= 0.0


def test_pattern_discovery_factor_interactions_and_signal_decay() -> None:
    rng = np.random.default_rng(7)
    rets = pd.Series(np.concatenate([rng.normal(0, 0.02, 30), rng.normal(0, 0.004, 20)]))
    pat = detect_positional_vol_contraction(rets)
    assert pat.pattern_id == "PAT_VOL_CONTRACTION"
    assert pat.occurrence_count > 0
    assert pat.oos_validated is False  # never falsely claims OOS validation

    x = rng.normal(size=50)
    fmat = pd.DataFrame({"F16": x, "F17": x * 0.98 + rng.normal(scale=0.05, size=50), "F03": rng.normal(size=50)})
    inter = analyze_positional_factor_interactions(fmat, as_of="2025-01-02")
    assert any(p["factor_a"] == "F16" and p["factor_b"] == "F17" for p in inter.redundant_pairs)

    ic = pd.Series(np.concatenate([rng.normal(0.08, 0.01, 40), rng.normal(-0.02, 0.01, 20)]))
    decay = analyze_positional_signal_decay(ic, entity_id="F16", proxy_turnover_elevated=True)
    assert decay.statistically_meaningful is True
    assert decay.alert_level == "DECAY_ALERT"
    assert decay.proxy_crowding_warning is not None


def test_anomaly_separation_suitability_and_adaptive_manual_approval() -> None:
    df = pd.DataFrame(
        {
            "timestamp": [f"2025-01-02T09:{15+i:02d}:00Z" for i in range(15)],
            "symbol": ["INFY"] * 15,
            "return": [0.001 + (0.0002 * (i % 3)) for i in range(13)] + [0.08, np.nan],
            "volume": [1000.0] * 14 + [-10.0],
        }
    )
    events = detect_intraday_anomalies(df)
    kinds = {e.source_kind for e in events}
    assert "market_anomaly" in kinds
    assert "data_quality_anomaly" in kinds

    suit = score_strategy_regime_compatibility(
        strategy_id="STRAT_CS_MOM",
        track="positional",
        regime="bull_trending",
        historical_regime_returns=[0.02] * 25,
        allowed_regimes={"bull_trending"},
    )
    assert suit.research_only is True
    assert suit.compatibility_score > 0.8

    sugg = create_adaptive_suggestion(
        track="positional",
        category="signal_decay",
        summary="Review F16 decay in research queue",
        evidence={"alert_level": "DECAY_ALERT"},
    )
    assert sugg.requires_manual_approval is True
    assert sugg.auto_applied is False
