"""Recurring market pattern discovery (8 deterministic detectors; OOS honesty enforced)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.patterns.schemas import DiscoveredPattern


def detect_volatility_contraction_breakout(
    returns: pd.Series,
    *,
    track: str,
    horizon_label: str,
    short_window: int = 5,
    long_window: int = 20,
    min_occurrences: int = 10,
) -> DiscoveredPattern:
    r = pd.to_numeric(returns, errors="coerce").dropna()
    if len(r) < long_window + 5:
        return DiscoveredPattern(
            pattern_id="PAT_VOL_CONTRACTION", track=track, name="Volatility Contraction",
            definition=f"std(r, {short_window}) < 0.6 * std(r, {long_window})",
            detection_method="rolling_vol_ratio", required_inputs=("returns",),
            time_horizon=horizon_label, occurrence_count=0, confidence=0.0,
            statistical_reliable=False, oos_validated=False,
            limitations="Insufficient history; not out-of-sample validated.",
        )
    short_vol = r.rolling(short_window).std()
    long_vol = r.rolling(long_window).std()
    count = int((short_vol < 0.6 * long_vol).fillna(False).sum())
    return DiscoveredPattern(
        pattern_id="PAT_VOL_CONTRACTION", track=track, name="Volatility Contraction",
        definition=f"std(r, {short_window}) < 0.6 * std(r, {long_window})",
        detection_method="rolling_vol_ratio", required_inputs=("returns",),
        time_horizon=horizon_label, occurrence_count=count,
        conditional_mean_outcome=None,
        confidence=round(min(1.0, count / max(min_occurrences * 2, 1)), 4),
        statistical_reliable=count >= min_occurrences, oos_validated=False,
        limitations="Requires out-of-sample forward validation before treating as predictive.",
    )


def detect_volatility_expansion(
    returns: pd.Series,
    *,
    track: str,
    horizon_label: str,
    short_window: int = 5,
    long_window: int = 20,
    min_occurrences: int = 10,
) -> DiscoveredPattern:
    r = pd.to_numeric(returns, errors="coerce").dropna()
    if len(r) < long_window + 5:
        return DiscoveredPattern(
            pattern_id="PAT_VOL_EXPANSION", track=track, name="Volatility Expansion",
            definition=f"std(r, {short_window}) > 1.5 * std(r, {long_window})",
            detection_method="rolling_vol_ratio", required_inputs=("returns",),
            time_horizon=horizon_label, occurrence_count=0, confidence=0.0,
            statistical_reliable=False, oos_validated=False,
            limitations="Insufficient history; not out-of-sample validated.",
        )
    short_vol = r.rolling(short_window).std()
    long_vol = r.rolling(long_window).std()
    count = int((short_vol > 1.5 * long_vol).fillna(False).sum())
    return DiscoveredPattern(
        pattern_id="PAT_VOL_EXPANSION", track=track, name="Volatility Expansion",
        definition=f"std(r, {short_window}) > 1.5 * std(r, {long_window})",
        detection_method="rolling_vol_ratio", required_inputs=("returns",),
        time_horizon=horizon_label, occurrence_count=count,
        conditional_mean_outcome=None,
        confidence=round(min(1.0, count / max(min_occurrences * 2, 1)), 4),
        statistical_reliable=count >= min_occurrences, oos_validated=False,
        limitations="Requires out-of-sample forward validation before treating as predictive.",
    )


def detect_momentum_exhaustion(
    returns: pd.Series,
    *,
    track: str,
    horizon_label: str,
    z_threshold: float = 2.0,
) -> DiscoveredPattern:
    r = pd.to_numeric(returns, errors="coerce").dropna()
    if len(r) < 15:
        return DiscoveredPattern(
            pattern_id="PAT_MOM_EXHAUSTION", track=track, name="Momentum Exhaustion",
            definition="abs(rolling_5_ret_z) > threshold followed by opposite sign return",
            detection_method="extreme_return_deceleration", required_inputs=("returns",),
            time_horizon=horizon_label, occurrence_count=0, confidence=0.0,
            statistical_reliable=False, oos_validated=False,
            limitations="Insufficient history; extreme moves can persist in strong trends.",
        )
    cum5 = r.rolling(5).sum()
    std5 = cum5.rolling(10).std().replace(0.0, np.nan)
    z = (cum5 / std5).shift(1)
    events = ((z.abs() >= z_threshold) & (np.sign(z) * np.sign(r) < 0)).fillna(False)
    count = int(events.sum())
    return DiscoveredPattern(
        pattern_id="PAT_MOM_EXHAUSTION", track=track, name="Momentum Exhaustion",
        definition="abs(rolling_5_ret_z) > threshold followed by opposite sign return",
        detection_method="extreme_return_deceleration", required_inputs=("returns",),
        time_horizon=horizon_label, occurrence_count=count,
        confidence=round(min(1.0, count / 10.0), 4),
        statistical_reliable=count >= 5, oos_validated=False,
        limitations="Extreme moves may persist during strong trends; OOS check required.",
    )


def detect_price_reversal(returns: pd.Series, *, track: str, horizon_label: str, run_length: int = 3) -> DiscoveredPattern:
    r = pd.to_numeric(returns, errors="coerce").dropna()
    if len(r) < run_length + 2:
        return DiscoveredPattern(
            pattern_id="PAT_PRICE_REVERSAL", track=track, name="Price Reversal",
            definition=f"Sign flip after {run_length} consecutive same-sign returns",
            detection_method="sign_flip_after_run", required_inputs=("returns",),
            time_horizon=horizon_label, occurrence_count=0, confidence=0.0,
            statistical_reliable=False, oos_validated=False,
            limitations="Insufficient history.",
        )
    signs = np.sign(r)
    prev_sum = signs.shift(1).rolling(run_length).sum()
    count = int(((prev_sum.abs() == run_length) & (np.sign(prev_sum) * signs < 0)).sum())
    return DiscoveredPattern(
        pattern_id="PAT_PRICE_REVERSAL", track=track, name="Price Reversal",
        definition=f"Sign flip after {run_length} consecutive same-sign returns",
        detection_method="sign_flip_after_run", required_inputs=("returns",),
        time_horizon=horizon_label, occurrence_count=count,
        confidence=round(min(1.0, count / 10.0), 4),
        statistical_reliable=count >= 5, oos_validated=False,
        limitations="Sensitive to noise and transaction costs; OOS check required.",
    )


def detect_gap_moves(open_prices: pd.Series, prev_close_prices: pd.Series, *, track: str, horizon_label: str, gap_threshold: float = 0.02) -> DiscoveredPattern:
    op = pd.to_numeric(open_prices, errors="coerce")
    pc = pd.to_numeric(prev_close_prices, errors="coerce").replace(0.0, np.nan)
    gaps = ((op / pc) - 1.0).dropna()
    count = int((gaps.abs() >= gap_threshold).sum())
    return DiscoveredPattern(
        pattern_id="PAT_GAP_MOVE", track=track, name="Gap Detection",
        definition=f"|open/prev_close - 1| >= {gap_threshold:.2%}",
        detection_method="robust_gap_ratio", required_inputs=("open", "prev_close"),
        time_horizon=horizon_label, occurrence_count=count,
        confidence=round(min(1.0, count / 10.0), 4),
        statistical_reliable=count >= 5, oos_validated=False,
        limitations="Unadjusted corporate actions can mimic price gaps.",
    )


def detect_breadth_divergence(index_returns: pd.Series, breadth_deltas: pd.Series, *, track: str, horizon_label: str) -> DiscoveredPattern:
    aligned = pd.concat([pd.to_numeric(index_returns, errors="coerce").rename("idx"), pd.to_numeric(breadth_deltas, errors="coerce").rename("brd")], axis=1).dropna()
    count = int((np.sign(aligned["idx"]) * np.sign(aligned["brd"]) < 0).sum())
    return DiscoveredPattern(
        pattern_id="PAT_BREADTH_DIVERGENCE", track=track, name="Breadth Divergence",
        definition="index return sign disagrees with market breadth change sign",
        detection_method="sign_divergence", required_inputs=("index_return", "breadth_delta"),
        time_horizon=horizon_label, occurrence_count=count,
        confidence=round(min(1.0, count / 10.0), 4),
        statistical_reliable=count >= 5, oos_validated=False,
        limitations="Proxy depends on universe completeness.",
    )


def detect_sector_rotation(sector_returns_df: pd.DataFrame, *, track: str, horizon_label: str) -> DiscoveredPattern:
    if sector_returns_df.empty or len(sector_returns_df) < 2 or sector_returns_df.shape[1] < 2:
        return DiscoveredPattern(
            pattern_id="PAT_SECTOR_ROTATION", track=track, name="Sector Rotation",
            definition="Leading sector changes between consecutive periods",
            detection_method="leader_rank_change", required_inputs=("sector_returns",),
            time_horizon=horizon_label, occurrence_count=0, confidence=0.0,
            statistical_reliable=False, oos_validated=False,
            limitations="Requires >= 2 sectors and >= 2 periods.",
        )
    leaders = sector_returns_df.idxmax(axis=1)
    count = int((leaders != leaders.shift(1)).iloc[1:].sum())
    return DiscoveredPattern(
        pattern_id="PAT_SECTOR_ROTATION", track=track, name="Sector Rotation",
        definition="Leading sector changes between consecutive periods",
        detection_method="leader_rank_change", required_inputs=("sector_returns",),
        time_horizon=horizon_label, occurrence_count=count,
        confidence=round(min(1.0, count / 10.0), 4),
        statistical_reliable=count >= 5, oos_validated=False,
        limitations="High turnover risk if acted on naively.",
    )


def detect_correlation_breakdown(series_a: pd.Series, series_b: pd.Series, *, track: str, horizon_label: str, window: int = 15, drop_threshold: float = 0.5) -> DiscoveredPattern:
    aligned = pd.concat([pd.to_numeric(series_a, errors="coerce").rename("a"), pd.to_numeric(series_b, errors="coerce").rename("b")], axis=1).dropna()
    if len(aligned) < window * 2:
        return DiscoveredPattern(
            pattern_id="PAT_CORR_BREAKDOWN", track=track, name="Correlation Breakdown",
            definition=f"|corr_window - prev_corr_window| >= {drop_threshold}",
            detection_method="rolling_correlation_shift", required_inputs=("series_a", "series_b"),
            time_horizon=horizon_label, occurrence_count=0, confidence=0.0,
            statistical_reliable=False, oos_validated=False,
            limitations="Insufficient overlapping history.",
        )
    rc = aligned["a"].rolling(window).corr(aligned["b"])
    shift = (rc - rc.shift(window)).abs()
    count = int((shift >= drop_threshold).fillna(False).sum())
    return DiscoveredPattern(
        pattern_id="PAT_CORR_BREAKDOWN", track=track, name="Correlation Breakdown",
        definition=f"|corr_window - prev_corr_window| >= {drop_threshold}",
        detection_method="rolling_correlation_shift", required_inputs=("series_a", "series_b"),
        time_horizon=horizon_label, occurrence_count=count,
        confidence=round(min(1.0, count / 10.0), 4),
        statistical_reliable=count >= 3, oos_validated=False,
        limitations="Correlation != causation; unstable in short windows.",
    )
