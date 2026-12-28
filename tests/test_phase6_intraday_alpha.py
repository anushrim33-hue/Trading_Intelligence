"""Phase 6 tests: Track B intraday 50-factor alpha engine and 15/30/60m labels.

Synthetic temporary fixtures only; no real-market performance claims.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.intraday.alpha.explainability import build_intraday_explanation
from app.intraday.alpha.gates import evaluate_intraday_gates
from app.intraday.alpha.microstructure import compute_intraday_microstructure_factors
from app.intraday.alpha.momentum import compute_intraday_momentum_factors
from app.intraday.alpha.normalization import normalize_intraday_factor
from app.intraday.alpha.regime import compute_intraday_regime_factors
from app.intraday.alpha.registry import DEFAULT_INTRADAY_REGISTRY
from app.intraday.alpha.relative_strength import compute_intraday_relative_strength_factors
from app.intraday.alpha.schemas import (
    INTRADAY_CATEGORY_WEIGHTS,
    IntradayCalcStatus,
    IntradayFactorCategory,
)
from app.intraday.alpha.scoring import compute_intraday_alpha_scores
from app.intraday.alpha.time_of_day import compute_intraday_tod_factors
from app.intraday.alpha.volatility import compute_intraday_volatility_factors
from app.intraday.alpha.volume import compute_intraday_volume_factors
from app.intraday.data.schemas import IntradayBarTimestampMode, IntradayInterval
from app.intraday.data.timestamps import normalize_bar_timestamps
from app.intraday.labels.horizons import build_intraday_horizon_labels


def _make_synthetic_bars(n_bars: int = 40, symbols: list[str] | None = None) -> pd.DataFrame:
    syms = symbols or ["AAA", "BBB", "CCC"]
    starts = pd.date_range("2025-01-02 09:15", periods=n_bars, freq="5min", tz="Asia/Kolkata")
    rows = []
    for idx, sym in enumerate(syms):
        for t, ts in enumerate(starts):
            close = 100.0 + (idx + 1) * 0.2 * t
            rows.append(
                {
                    "symbol": sym,
                    "timestamp": ts,
                    "open": close - 0.1,
                    "high": close + 0.3,
                    "low": close - 0.3,
                    "close": close,
                    "volume": 1000.0 + 50.0 * t + 100.0 * idx,
                }
            )
    raw = pd.DataFrame(rows)
    return normalize_bar_timestamps(
        raw, interval=IntradayInterval.MIN_5, mode=IntradayBarTimestampMode.BAR_START
    )


def test_intraday_registry_50_factors_and_exact_category_weights() -> None:
    specs = DEFAULT_INTRADAY_REGISTRY.all()
    assert len(specs) == 50
    assert len({s.factor_id for s in specs}) == 50
    assert abs(sum(INTRADAY_CATEGORY_WEIGHTS.values()) - 1.0) < 1e-12

    for cat, expected in INTRADAY_CATEGORY_WEIGHTS.items():
        actual = sum(s.weight for s in DEFAULT_INTRADAY_REGISTRY.by_category(cat))
        assert abs(actual - expected) < 1e-6

    # Tick / L1 / L2 microstructure factors marked non-OHLCV
    assert len(DEFAULT_INTRADAY_REGISTRY.specialist_unavailable_factors()) >= 9


def test_all_7_categories_compute_and_specialist_return_not_available() -> None:
    bars = _make_synthetic_bars(n_bars=40)
    idx_bars = _make_synthetic_bars(n_bars=40, symbols=["NIFTY"])
    as_of = bars["bar_end"].max()
    syms = ["AAA", "BBB", "CCC"]
    sector_map = {"AAA": "IT", "BBB": "IT", "CCC": "BANK"}

    # Inject an incomplete bar at the end — must be excluded from calculations
    bars_with_inc = bars.copy()
    bars_with_inc.loc[bars_with_inc.index[-1], "is_complete"] = False

    mom = compute_intraday_momentum_factors(bars_with_inc, as_of)
    vol = compute_intraday_volume_factors(bars_with_inc, as_of)
    risk = compute_intraday_volatility_factors(bars_with_inc, as_of)
    mic = compute_intraday_microstructure_factors(bars_with_inc, as_of)
    rs = compute_intraday_relative_strength_factors(bars_with_inc, as_of, index_bars_df=idx_bars, sector_map=sector_map)
    tod = compute_intraday_tod_factors(as_of, syms)
    reg = compute_intraday_regime_factors(bars_with_inc, as_of, index_bars_df=idx_bars)

    assert mom["I01"].status == IntradayCalcStatus.COMPUTED
    assert vol["I11"].status == IntradayCalcStatus.COMPUTED
    assert vol["I17"].status == IntradayCalcStatus.NOT_AVAILABLE  # tick order-flow
    assert risk["I21"].status == IntradayCalcStatus.COMPUTED
    assert mic["I29"].status == IntradayCalcStatus.NOT_AVAILABLE  # L1 bid/ask
    assert mic["I35"].status == IntradayCalcStatus.COMPUTED  # CLV proxy
    assert rs["I38"].status == IntradayCalcStatus.COMPUTED
    assert tod["I45"].status == IntradayCalcStatus.COMPUTED
    assert tod["I43"].status == IntradayCalcStatus.NOT_AVAILABLE  # multi-day seasonal
    assert reg["I47"].status == IntradayCalcStatus.COMPUTED

    all_res = {**mom, **vol, **risk, **mic, **rs, **tod, **reg}
    assert len(all_res) == 50

    normalized = {
        fid: normalize_intraday_factor(res.data, DEFAULT_INTRADAY_REGISTRY.get(fid))
        for fid, res in all_res.items()
    }
    scores = compute_intraday_alpha_scores(normalized, syms, min_coverage=0.50)
    assert len(scores) == 3

    gates = evaluate_intraday_gates(
        data_quality_ok=True,
        pit_integrity_ok=True,
        session_eligible=True,
        coverage_pct=float(scores.iloc[0]["coverage_pct"]),
        dollar_volume=5_000_000.0,
        realized_vol=0.01,
    )
    exp = build_intraday_explanation(
        symbol="AAA",
        as_of=as_of.isoformat(),
        score_row=scores.iloc[0].to_dict(),
        normalized_factors=normalized,
        gates=gates,
    )
    assert exp.symbol == "AAA"
    assert len(exp.gates) == 6
    assert len(exp.missing_factors) > 0


def test_intraday_15_30_60m_labels_no_same_bar_and_no_overnight() -> None:
    bars = _make_synthetic_bars(n_bars=25, symbols=["AAA"])
    for h in (15, 30, 60):
        lbl = build_intraday_horizon_labels(
            bars, interval=IntradayInterval.MIN_5, horizon_minutes=h, round_trip_cost=0.001
        )
        # First row: entry MUST be NEXT bar (bar_end[1]), not signal bar_end[0]
        assert lbl.iloc[0]["entry_timestamp"] == bars.iloc[1]["bar_end"]
        assert lbl.iloc[0]["label_available_at"] == lbl.iloc[0]["exit_timestamp"]
        # Last row lacks exit inside session -> NaN (never crosses overnight)
        assert pd.isna(lbl.iloc[-1]["gross_return"])
