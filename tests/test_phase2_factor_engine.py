"""Phase 2 tests: 50-factor registry, calculations, normalization, scoring, gates, explainability.

All sample data constructed in this module is explicitly synthetic test data.
It is never real market data or historical performance.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.positional.factors.events import compute_event_factors
from app.positional.factors.explainability import build_score_explanation
from app.positional.factors.fundamental import compute_fundamental_factors
from app.positional.factors.gates import evaluate_symbol_control_gates
from app.positional.factors.macro import compute_macro_factors
from app.positional.factors.momentum import compute_momentum_factors
from app.positional.factors.normalization import (
    MAD_CONSISTENCY_CONSTANT,
    normalize_factor_cross_section,
)
from app.positional.factors.registry import DEFAULT_REGISTRY
from app.positional.factors.risk_activity import compute_risk_activity_factors
from app.positional.factors.schemas import (
    CATEGORY_WEIGHTS,
    CalculationStatus,
    FactorCategory,
    GateOutcome,
    ScoreStatus,
)
from app.positional.factors.scoring import compute_symbol_scores


def _make_synthetic_daily_prices(n_days: int = 260, symbols: list[str] | None = None) -> pd.DataFrame:
    syms = symbols or ["AAA", "BBB", "CCC"]
    dates = pd.bdate_range("2024-01-01", periods=n_days, tz="Asia/Kolkata") + pd.Timedelta(hours=15, minutes=30)
    dates_utc = dates.tz_convert("UTC")
    rows = []
    for idx, sym in enumerate(syms):
        slope = 0.25 * (idx + 1)
        for t, ts in enumerate(dates_utc):
            close = 100.0 + slope * t
            rows.append(
                {
                    "symbol": sym,
                    "timestamp": ts,
                    "open": close - 0.5,
                    "high": close + 1.0,
                    "low": close - 1.0,
                    "close": close,
                    "volume": 100000.0 + 1000.0 * idx,
                    "available_at": ts,
                }
            )
    return pd.DataFrame(rows)


def test_registry_has_50_factors_and_exact_category_weights() -> None:
    all_factors = DEFAULT_REGISTRY.all()
    assert len(all_factors) == 50
    assert [f.factor_number for f in all_factors] == list(range(1, 51))

    # Category weights sum to 100%
    scoring_weight_sum = sum(
        w for cat, w in CATEGORY_WEIGHTS.items() if cat != FactorCategory.CONTROL_GATE
    )
    assert abs(scoring_weight_sum - 1.0) < 1e-12

    # Individual factor weights sum to each approved category weight
    for cat, expected in CATEGORY_WEIGHTS.items():
        actual = sum(f.weight for f in DEFAULT_REGISTRY.by_category(cat))
        assert abs(actual - expected) < 1e-9

    # Control gates have zero weight
    for gate_f in DEFAULT_REGISTRY.gate_factors():
        assert gate_f.weight == 0.0

    # Factor 35 mandatory caveat preserved
    f35 = DEFAULT_REGISTRY.get("F35")
    assert f35.caveat is not None
    assert "matched call/put iv spread is not a put-call parity deviation" in f35.caveat.lower()


def test_fundamental_hand_calculated_and_pit_no_leakage() -> None:
    prices = pd.DataFrame(
        {
            "symbol": ["INFY", "INFY"],
            "timestamp": pd.to_datetime(["2024-09-30T15:30:00+05:30", "2024-11-01T15:30:00+05:30"], utc=True),
            "close": [1000.0, 1200.0],
            "available_at": pd.to_datetime(["2024-09-30T15:30:00+05:30", "2024-11-01T15:30:00+05:30"], utc=True),
        }
    )
    fundamentals = pd.DataFrame(
        {
            "symbol": ["INFY", "INFY", "INFY"],
            "metric_name": ["ttm_eps", "ttm_eps", "ttm_net_income"],
            "metric_value": [50.0, 999.0, 200.0],
            "event_date": pd.to_datetime(["2024-06-30", "2024-09-30", "2024-06-30"], utc=True),
            # 999.0 EPS is NOT publicly available until Oct 17 -> must NOT leak on Sep 30
            "available_at": pd.to_datetime(["2024-07-15", "2024-10-17", "2024-07-15"], utc=True),
        }
    )
    res_sep = compute_fundamental_factors(fundamentals, prices, "2024-09-30T15:30:00+05:30")
    f02_sep = res_sep["F02"].data
    assert res_sep["F02"].status == CalculationStatus.COMPUTED
    assert abs(float(f02_sep.loc[0, "value"]) - 0.05) < 1e-9  # 50 / 1000 = 0.05


def test_momentum_hand_calculated_and_insufficient_history() -> None:
    prices = _make_synthetic_daily_prices(n_days=260, symbols=["AAA"])
    obs_date = prices["timestamp"].max()
    res = compute_momentum_factors(prices, obs_date)

    # Hand-check F16: close[t-21] / close[t-252] - 1
    c = prices["close"].values
    expected_f16 = (c[-22] / c[-253]) - 1.0
    assert res["F16"].status == CalculationStatus.COMPUTED
    assert abs(float(res["F16"].data.loc[0, "value"]) - expected_f16) < 1e-9

    # Short history returns INSUFFICIENT_HISTORY with NaN preserved
    short_prices = prices.tail(10).copy()
    short_res = compute_momentum_factors(short_prices, obs_date)
    assert short_res["F16"].status == CalculationStatus.INSUFFICIENT_HISTORY
    assert pd.isna(short_res["F16"].data.loc[0, "value"])


def test_specialist_factors_return_not_available_without_proxies() -> None:
    prices = _make_synthetic_daily_prices(n_days=130, symbols=["AAA", "BBB"])
    obs_date = prices["timestamp"].max()

    risk_res = compute_risk_activity_factors(prices, obs_date)
    for fid in ("F31", "F32", "F33", "F34", "F35", "F36", "F37"):
        assert risk_res[fid].status == CalculationStatus.NOT_AVAILABLE
        assert risk_res[fid].data["value"].isna().all()
    assert "not a put-call parity deviation" in (risk_res["F35"].reason or "").lower()

    event_res = compute_event_factors(obs_date, symbols=["AAA", "BBB"])
    assert event_res["F39"].status == CalculationStatus.NOT_AVAILABLE
    assert event_res["F40"].status == CalculationStatus.NOT_AVAILABLE

    macro_res = compute_macro_factors(obs_date, symbols=["AAA", "BBB"], prices_df=prices)
    assert macro_res["F44"].status == CalculationStatus.NOT_AVAILABLE
    assert macro_res["F45"].status == CalculationStatus.COMPUTED


def test_normalization_formula_zero_mad_missing_reversal_and_sector_relative() -> None:
    obs_date = "2025-01-02T15:30:00+05:30"
    f16 = DEFAULT_REGISTRY.get("F16")  # higher_is_better
    f22 = DEFAULT_REGISTRY.get("F22")  # Short-term Reversal (lower_is_better)

    df = pd.DataFrame(
        {
            "symbol": ["A", "B", "C", "D"],
            "value": [10.0, 20.0, 30.0, np.nan],
        }
    )
    norm_df, meta = normalize_factor_cross_section(df, f16, obs_date)
    # median=20, MAD=10, scale=14.826 -> z(A) = -10/14.826, z(B)=0, z(C)=+10/14.826, z(D)=NaN
    expected_pos = 10.0 / (MAD_CONSISTENCY_CONSTANT * 10.0)
    assert abs(float(norm_df.loc[0, "normalized_z"]) + expected_pos) < 1e-9
    assert abs(float(norm_df.loc[1, "normalized_z"])) < 1e-9
    assert abs(float(norm_df.loc[2, "normalized_z"]) - expected_pos) < 1e-9
    assert pd.isna(norm_df.loc[3, "normalized_z"])
    assert meta.missing_count == 1
    assert meta.missing_pct == 25.0

    # Lower-is-better reverses sign
    rev_df, rev_meta = normalize_factor_cross_section(df, f22, obs_date)
    assert rev_meta.direction_reversed is True
    assert abs(float(rev_df.loc[0, "normalized_z"]) - expected_pos) < 1e-9

    # Zero MAD safely yields NaN and records zero_mad_groups
    const_df = pd.DataFrame({"symbol": ["A", "B", "C"], "value": [5.0, 5.0, 5.0]})
    z_const, c_meta = normalize_factor_cross_section(const_df, f16, obs_date)
    assert z_const["normalized_z"].isna().all()
    assert "UNIVERSE" in c_meta.zero_mad_groups

    # Sector-relative normalization
    sec_df = pd.DataFrame(
        {
            "symbol": ["T1", "T2", "T3", "B1", "B2", "B3"],
            "value": [10.0, 20.0, 30.0, 100.0, 200.0, 300.0],
        }
    )
    sector_map = {"T1": "IT", "T2": "IT", "T3": "IT", "B1": "BANK", "B2": "BANK", "B3": "BANK"}
    s_norm, s_meta = normalize_factor_cross_section(
        sec_df, f16, obs_date, sector_map=sector_map, use_sector_relative=True
    )
    assert s_meta.sector_relative is True
    # Within each sector, middle stock has z == 0.0
    t2_z = float(s_norm.loc[s_norm["symbol"] == "T2", "normalized_z"].iloc[0])
    b2_z = float(s_norm.loc[s_norm["symbol"] == "B2", "normalized_z"].iloc[0])
    assert abs(t2_z) < 1e-9 and abs(b2_z) < 1e-9


def test_scoring_no_silent_renormalization_coverage_and_hard_gate_veto() -> None:
    # Provide z=+1.0 for every scoring factor on AAA; only partial factors on BBB
    full_norm = {
        f.factor_id: pd.DataFrame({"symbol": ["AAA"], "normalized_z": [1.0]})
        for f in DEFAULT_REGISTRY.scoring_factors()
    }
    # Verify exact arithmetic S = 0.25*1 + 0.30*1 + 0.20*1 + 0.10*1 + 0.15*1 = 1.0
    scores_full = compute_symbol_scores(full_norm, ["AAA"], min_coverage=0.60)
    assert scores_full.loc[0, "score_status"] == ScoreStatus.COMPLETE.value
    assert abs(float(scores_full.loc[0, "composite_score"]) - 1.0) < 1e-9
    assert scores_full.loc[0, "coverage_pct"] == 100.0

    # Low coverage -> BLOCKED_LOW_COVERAGE (no silent renormalization to 1.0)
    low_norm = {"F16": pd.DataFrame({"symbol": ["BBB"], "normalized_z": [2.0]})}
    scores_low = compute_symbol_scores(low_norm, ["BBB"], min_coverage=0.60)
    assert scores_low.loc[0, "score_status"] == ScoreStatus.BLOCKED_LOW_COVERAGE.value
    assert pd.isna(scores_low.loc[0, "composite_score"])
    assert abs(float(scores_low.loc[0, "raw_composite_unblocked"]) - (0.070 * 2.0)) < 1e-6

    # Hard gate veto overrides perfect composite score
    failed_gates = evaluate_symbol_control_gates(
        symbol="AAA",
        pit_integrity_ok=False,  # hard gate fail
        universe_member_ok=True,
        beta=1.0,
        amihud_illiquidity=0.2,
    )
    assert any(g.outcome == GateOutcome.FAIL for g in failed_gates)
    scores_vetoed = compute_symbol_scores(
        full_norm,
        ["AAA"],
        gate_results_by_symbol={"AAA": failed_gates},
    )
    assert scores_vetoed.loc[0, "score_status"] == ScoreStatus.BLOCKED_HARD_GATE.value
    assert pd.isna(scores_vetoed.loc[0, "composite_score"])

    # Explainability traceability check
    explanation = build_score_explanation(
        symbol="AAA",
        observation_date="2025-01-02T15:30:00+05:30",
        score_row=scores_vetoed.iloc[0].to_dict(),
        factor_results={},
        normalized_factors=full_norm,
        gate_results=failed_gates,
        data_quality_status="passed",
    )
    assert explanation.symbol == "AAA"
    assert len(explanation.factor_details) == 50
    assert explanation.hard_gate_passed is False
    assert "G_PIT_SURVIVORSHIP" in explanation.failed_gates
