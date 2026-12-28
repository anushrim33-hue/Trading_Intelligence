"""Probabilistic & rule-based market regime detection (uncertainty-aware)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture

from app.patterns.schemas import MarketRegimeLabel, RegimeAssignment


def classify_regime_snapshot(
    *,
    timestamp: str,
    track: str,
    trend_return: float | None,
    realized_vol: float | None,
    vol_baseline: float | None,
    avg_correlation: float | None = None,
    dispersion: float | None = None,
    prev_regime: MarketRegimeLabel | None = None,
) -> RegimeAssignment:
    """Classify a single point-in-time market regime with explicit uncertainty."""
    probs: dict[str, float] = {
        MarketRegimeLabel.BULL_TRENDING.value: 0.0,
        MarketRegimeLabel.BEAR_TRENDING.value: 0.0,
        MarketRegimeLabel.SIDEWAYS_RANGING.value: 0.0,
        MarketRegimeLabel.MARKET_STRESS.value: 0.0,
    }
    features = {
        "trend_return": trend_return,
        "realized_vol": realized_vol,
        "vol_baseline": vol_baseline,
        "avg_correlation": avg_correlation,
        "dispersion": dispersion,
    }

    if trend_return is None or realized_vol is None or not np.isfinite(trend_return) or not np.isfinite(realized_vol):
        return RegimeAssignment(
            timestamp=timestamp,
            track=track,
            primary_regime=MarketRegimeLabel.UNCERTAIN,
            probabilities=probs,
            confidence=0.0,
            is_uncertain=True,
            is_transition=False,
            contributing_features=features,
            explanation="Insufficient point-in-time inputs for regime classification.",
        )

    vol_ratio = (realized_vol / vol_baseline) if (vol_baseline and vol_baseline > 0) else 1.0
    is_stress = vol_ratio >= 2.0 or (avg_correlation is not None and avg_correlation >= 0.80)

    if is_stress:
        probs[MarketRegimeLabel.MARKET_STRESS.value] = 0.70
        probs[MarketRegimeLabel.BEAR_TRENDING.value if trend_return < 0 else MarketRegimeLabel.SIDEWAYS_RANGING.value] = 0.30
    elif trend_return >= 0.02:
        probs[MarketRegimeLabel.BULL_TRENDING.value] = 0.75 if vol_ratio < 1.5 else 0.55
        probs[MarketRegimeLabel.SIDEWAYS_RANGING.value] = round(1.0 - probs[MarketRegimeLabel.BULL_TRENDING.value], 4)
    elif trend_return <= -0.02:
        probs[MarketRegimeLabel.BEAR_TRENDING.value] = 0.75 if vol_ratio < 1.5 else 0.55
        probs[MarketRegimeLabel.SIDEWAYS_RANGING.value] = round(1.0 - probs[MarketRegimeLabel.BEAR_TRENDING.value], 4)
    else:
        probs[MarketRegimeLabel.SIDEWAYS_RANGING.value] = 0.65
        probs[MarketRegimeLabel.BULL_TRENDING.value] = 0.175
        probs[MarketRegimeLabel.BEAR_TRENDING.value] = 0.175

    top_label_str, top_prob = max(probs.items(), key=lambda kv: kv[1])
    candidate_primary = MarketRegimeLabel(top_label_str)
    is_uncertain = top_prob < 0.60
    primary = MarketRegimeLabel.UNCERTAIN if is_uncertain else candidate_primary
    is_transition = (
        prev_regime is not None
        and prev_regime != MarketRegimeLabel.UNCERTAIN
        and primary != MarketRegimeLabel.UNCERTAIN
        and prev_regime != primary
    )

    return RegimeAssignment(
        timestamp=timestamp,
        track=track,
        primary_regime=primary,
        probabilities=probs,
        confidence=round(float(top_prob), 4),
        is_uncertain=is_uncertain,
        is_transition=is_transition,
        contributing_features=features,
        explanation=(
            f"Classified {primary.value} (top_candidate={candidate_primary.value}, p={top_prob:.2f}, vol_ratio={vol_ratio:.2f})."
            + (" Transition detected." if is_transition else "")
        ),
    )


def fit_probabilistic_gmm_regimes(
    features_df: pd.DataFrame,
    *,
    n_components: int = 3,
    random_state: int = 42,
) -> tuple[pd.DataFrame, dict]:
    """Fit a Gaussian Mixture Model returning posterior regime probabilities per row."""
    clean = features_df.apply(pd.to_numeric, errors="coerce").dropna()
    if len(clean) < max(10, n_components * 3):
        raise ValueError("Insufficient observations for reliable GMM regime clustering.")
    if (clean.std(axis=0) <= 1e-12).any():
        raise ValueError("GMM regime clustering requires non-constant feature columns.")
    gmm = GaussianMixture(n_components=n_components, covariance_type="full", random_state=random_state)
    gmm.fit(clean.to_numpy(dtype="float64"))
    probs = gmm.predict_proba(clean.to_numpy(dtype="float64"))
    labels = probs.argmax(axis=1)
    out = pd.DataFrame(
        {
            "cluster": labels,
            "confidence": probs.max(axis=1),
            **{f"prob_{i}": probs[:, i] for i in range(n_components)},
        },
        index=clean.index,
    )
    return out, {"method": "GMM", "n_components": n_components, "bic": float(gmm.bic(clean.to_numpy(dtype="float64")))}


def fit_kmeans_regimes(
    features_df: pd.DataFrame,
    *,
    n_clusters: int = 3,
    random_state: int = 42,
) -> tuple[pd.Series, float]:
    """Fit deterministic K-Means clustering on standardized feature matrix."""
    clean = features_df.apply(pd.to_numeric, errors="coerce").dropna()
    if len(clean) < max(6, n_clusters * 2):
        raise ValueError("Insufficient observations for K-Means regime clustering.")
    arr = clean.to_numpy(dtype="float64")
    stds = np.where(arr.std(axis=0) > 0, arr.std(axis=0), 1.0)
    z = (arr - arr.mean(axis=0)) / stds
    km = KMeans(n_clusters=n_clusters, n_init=10, random_state=random_state)
    labels = km.fit_predict(z)
    return pd.Series(labels, index=clean.index, name="cluster"), float(km.inertia_)
