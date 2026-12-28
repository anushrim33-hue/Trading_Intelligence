"""Phase 8.2 completion tests: registry, change points, HMM guard, 6 new detectors, crowding, adaptive, explainability."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.patterns.adaptive_intelligence import generate_adaptive_suggestions
from app.patterns.base import split_chronological_fit_window
from app.patterns.clustering import (
    detect_change_points,
    fit_hmm_regimes_or_raise,
    is_hmm_available,
    summarize_regime_transitions,
)
from app.patterns.crowding import analyze_crowding_proxies
from app.patterns.explainability import build_pattern_explanation
from app.patterns.pattern_discovery import (
    detect_breadth_divergence,
    detect_correlation_breakdown,
    detect_gap_moves,
    detect_momentum_exhaustion,
    detect_price_reversal,
    detect_sector_rotation,
)
from app.patterns.regime import classify_regime_snapshot
from app.patterns.registry import DEFAULT_PATTERN_REGISTRY
from app.patterns.schemas import MarketRegimeLabel
from app.patterns.signal_decay import analyze_signal_decay


def test_pattern_registry_has_8_stable_ids() -> None:
    items = DEFAULT_PATTERN_REGISTRY.all()
    assert len(items) == 8
    assert len({p.pattern_id for p in items}) == 8
    assert DEFAULT_PATTERN_REGISTRY.get("PAT_GAP_MOVE").name == "Gap Detection"


def test_change_points_transitions_and_hmm_explicit_guard() -> None:
    rng = np.random.default_rng(1)
    s = pd.Series(np.concatenate([rng.normal(0.0, 0.005, 25), rng.normal(0.05, 0.005, 25)]))
    cps = detect_change_points(s, window=10, z_threshold=2.5)
    assert len(cps) > 0

    trans = summarize_regime_transitions(
        [
            MarketRegimeLabel.BULL_TRENDING,
            MarketRegimeLabel.BULL_TRENDING,
            MarketRegimeLabel.MARKET_STRESS,
            MarketRegimeLabel.MARKET_STRESS,
        ]
    )
    assert trans["transition_count"] == 1
    assert trans["persistence_ratio"] == pytest.approx(2 / 3, abs=1e-4)

    if not is_hmm_available():
        with pytest.raises(RuntimeError, match="hmmlearn"):
            fit_hmm_regimes_or_raise()

    # Chronological split helper
    df = pd.DataFrame({"x": range(10)})
    tr, te = split_chronological_fit_window(df, fit_fraction=0.7)
    assert tr["x"].max() < te["x"].min()


def test_all_six_new_pattern_detectors() -> None:
    rng = np.random.default_rng(9)
    # Momentum exhaustion
    r_ex = pd.Series([0.001, -0.001] * 6 + [0.03, 0.03, 0.03, 0.03, 0.03, -0.02])
    assert detect_momentum_exhaustion(r_ex, track="positional", horizon_label="20d").pattern_id == "PAT_MOM_EXHAUSTION"

    # Price reversal
    r_rev = pd.Series([0.01, 0.01, 0.01, -0.01, -0.01, -0.01, -0.01, 0.02])
    rev = detect_price_reversal(r_rev, track="intraday", horizon_label="15m", run_length=3)
    assert rev.occurrence_count >= 2

    # Gap moves
    gaps = detect_gap_moves(pd.Series([100.0, 105.0, 97.0]), pd.Series([100.0, 100.0, 100.0]), track="positional", horizon_label="20d", gap_threshold=0.02)
    assert gaps.occurrence_count == 2

    # Breadth divergence
    brd = detect_breadth_divergence(pd.Series([0.01, 0.02, -0.01]), pd.Series([-0.05, 0.01, 0.04]), track="positional", horizon_label="20d")
    assert brd.occurrence_count == 2

    # Sector rotation
    sec_df = pd.DataFrame({"IT": [0.05, 0.01, 0.04], "BANK": [0.01, 0.06, 0.02]})
    assert detect_sector_rotation(sec_df, track="positional", horizon_label="20d").occurrence_count == 2

    # Correlation breakdown
    a = rng.normal(size=40)
    b = np.concatenate([a[:20], -a[20:]])
    cb = detect_correlation_breakdown(pd.Series(a), pd.Series(b), track="positional", horizon_label="20d", window=10, drop_threshold=0.5)
    assert cb.occurrence_count > 0


def test_crowding_adaptive_suggestions_and_explainability() -> None:
    cr = analyze_crowding_proxies(
        track="positional",
        entity_id="F16",
        avg_factor_correlation=0.9,
        turnover_ratio=2.5,
        signal_overlap_ratio=0.8,
        ic_decay_pct=60.0,
        cost_sensitivity_bps=40.0,
    )
    assert cr.level == "HIGH_PROXY_RISK"
    assert "Proxy-based" in cr.caveat

    rng = np.random.default_rng(3)
    reg = classify_regime_snapshot(
        timestamp="2025-01-03", track="positional", trend_return=-0.04,
        realized_vol=0.35, vol_baseline=0.12, prev_regime=MarketRegimeLabel.BULL_TRENDING,
    )
    decay = analyze_signal_decay(
        pd.Series(np.concatenate([rng.normal(0.08, 0.01, 40), rng.normal(-0.02, 0.01, 20)])),
        entity_id="F16", track="positional",
    )
    suggs = generate_adaptive_suggestions(
        track="positional", regime=reg, decay_reports=[decay], pattern_instability_ids=["PAT_GAP_MOVE"]
    )
    assert len(suggs) == 3
    assert all(s.requires_manual_approval is True and s.auto_applied is False for s in suggs)

    expl = build_pattern_explanation(
        track="positional", kind="crowding", entity_id="F16",
        summary=f"Crowding proxy {cr.level}", supporting_evidence=cr.components,
        confidence=cr.crowding_proxy_score, limitations=[cr.caveat],
    )
    assert expl.track == "positional" and expl.kind == "crowding"
