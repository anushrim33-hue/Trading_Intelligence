"""Signal decay, IC half-life estimation, and proxy-based crowding alerts."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.patterns.schemas import SignalDecayReport


def analyze_signal_decay(
    ic_series: pd.Series,
    *,
    entity_id: str,
    track: str,
    recent_window: int = 20,
    min_observations: int = 40,
    proxy_turnover_elevated: bool = False,
) -> SignalDecayReport:
    """Distinguish temporary IC dips from statistically meaningful signal decay."""
    ics = pd.to_numeric(ic_series, errors="coerce").dropna()
    if len(ics) < min_observations:
        return SignalDecayReport(
            factor_or_strategy_id=entity_id,
            track=track,
            recent_ic=float(ics.tail(recent_window).mean()) if not ics.empty else None,
            historical_ic=float(ics.mean()) if not ics.empty else None,
            decay_pct=None,
            estimated_half_life_periods=None,
            statistically_meaningful=False,
            alert_level="OK",
            proxy_crowding_warning="Proxy crowding risk elevated (turnover rising)." if proxy_turnover_elevated else None,
            explanation=f"Insufficient IC history ({len(ics)} < {min_observations}).",
        )

    recent = ics.tail(recent_window)
    hist = ics.iloc[:-recent_window]
    r_mean = float(recent.mean())
    h_mean = float(hist.mean())
    r_std = float(recent.std(ddof=1)) if len(recent) > 1 else 0.0
    h_std = float(hist.std(ddof=1)) if len(hist) > 1 else 0.0

    decay_pct = ((h_mean - r_mean) / abs(h_mean)) * 100.0 if abs(h_mean) > 1e-6 else None
    # Two-sample Welch standard error (does not assume equal variance between windows)
    welch_var = (h_std ** 2 / max(len(hist), 1)) + (r_std ** 2 / max(len(recent), 1))
    se = float(np.sqrt(welch_var)) if welch_var > 0 else 0.0
    z_diff = (r_mean - h_mean) / se if se > 0 and np.isfinite(se) else 0.0
    stat_sig = bool(z_diff < -1.96 and h_mean > 0)

    # Estimate simple lag-1 autocorrelation half-life only when series has variance
    half_life: float | None = None
    if float(ics.std(ddof=1)) > 0:
        ac1 = float(ics.autocorr(lag=1))
        if np.isfinite(ac1) and 0.0 < ac1 < 1.0:
            half_life = round(float(-np.log(2.0) / np.log(ac1)), 2)

    if stat_sig:
        level = "DECAY_ALERT"
    elif decay_pct is not None and decay_pct > 30.0:
        level = "WATCH"
    else:
        level = "OK"

    return SignalDecayReport(
        factor_or_strategy_id=entity_id,
        track=track,
        recent_ic=round(r_mean, 6),
        historical_ic=round(h_mean, 6),
        decay_pct=round(decay_pct, 2) if decay_pct is not None else None,
        estimated_half_life_periods=half_life,
        statistically_meaningful=stat_sig,
        alert_level=level,
        proxy_crowding_warning=(
            "Proxy-based crowding warning only (direct institutional positioning unavailable)."
            if proxy_turnover_elevated
            else None
        ),
        explanation=(
            f"Recent IC={r_mean:.4f} vs historical IC={h_mean:.4f} (z={z_diff:.2f}, level={level})."
        ),
    )
