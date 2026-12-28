"""Strict Phase 2.1 tests verifying exact restoration of the signed-off 50-factor spec."""

from __future__ import annotations

from app.positional.factors.gates import evaluate_symbol_control_gates
from app.positional.factors.registry import DEFAULT_REGISTRY
from app.positional.factors.schemas import ApprovalStatus, CATEGORY_WEIGHTS, FactorCategory

EXPECTED_SPEC: dict[str, tuple[str, FactorCategory, float]] = {
    "F01": ("Beta / Downside Beta", FactorCategory.CONTROL_GATE, 0.0),
    "F02": ("Size", FactorCategory.FUNDAMENTAL, 0.5),
    "F03": ("Value", FactorCategory.FUNDAMENTAL, 3.0),
    "F04": ("Earnings / Cash-flow Yield", FactorCategory.FUNDAMENTAL, 2.0),
    "F05": ("Investment / Asset Growth", FactorCategory.FUNDAMENTAL, 1.5),
    "F06": ("Net Payout / Equity Issuance", FactorCategory.FUNDAMENTAL, 1.0),
    "F07": ("Expected Growth", FactorCategory.FUNDAMENTAL, 1.0),
    "F08": ("Gross Profitability", FactorCategory.FUNDAMENTAL, 3.0),
    "F09": ("Operating Profitability / Quarterly ROE", FactorCategory.FUNDAMENTAL, 2.5),
    "F10": ("Asset Turnover / Gross Margin Change", FactorCategory.FUNDAMENTAL, 1.5),
    "F11": ("Sloan Accruals / Earnings Quality", FactorCategory.FUNDAMENTAL, 2.5),
    "F12": ("Piotroski F-Score", FactorCategory.FUNDAMENTAL, 2.5),
    "F13": ("Balance-sheet Safety / Leverage", FactorCategory.FUNDAMENTAL, 2.0),
    "F14": ("Earnings / ROE Stability", FactorCategory.FUNDAMENTAL, 1.0),
    "F15": ("Distress Risk", FactorCategory.FUNDAMENTAL, 1.0),
    "F16": ("Risk-managed Cross-sectional Momentum", FactorCategory.MOMENTUM, 7.0),
    "F17": ("Volatility-scaled Momentum", FactorCategory.MOMENTUM, 2.0),
    "F18": ("Residual Momentum", FactorCategory.MOMENTUM, 5.0),
    "F19": ("Industry Momentum", FactorCategory.MOMENTUM, 3.0),
    "F20": ("52-week-high Ratio", FactorCategory.MOMENTUM, 2.0),
    "F21": ("Multi-horizon Trend", FactorCategory.MOMENTUM, 5.0),
    "F22": ("Short-term Reversal", FactorCategory.MOMENTUM, 3.0),
    "F23": ("Momentum Gap / Market-state Conditioning", FactorCategory.MOMENTUM, 3.0),
    "F24": ("Betting Against Beta", FactorCategory.RISK_ACTIVITY, 4.0),
    "F25": ("Idiosyncratic Volatility", FactorCategory.RISK_ACTIVITY, 2.0),
    "F26": ("MAX / Maximum Daily Return", FactorCategory.RISK_ACTIVITY, 1.0),
    "F27": ("Downside Semivolatility / Skewness", FactorCategory.RISK_ACTIVITY, 2.0),
    "F28": ("Kurtosis / Tail Risk", FactorCategory.RISK_ACTIVITY, 2.0),
    "F29": ("Amihud Illiquidity", FactorCategory.RISK_ACTIVITY, 0.0),
    "F30": ("Strategy Capacity / Turnover", FactorCategory.RISK_ACTIVITY, 0.0),
    "F31": ("Order-flow Imbalance", FactorCategory.RISK_ACTIVITY, 3.0),
    "F32": ("Market Impact / Kyle's Lambda", FactorCategory.RISK_ACTIVITY, 0.0),
    "F33": ("Short Interest / Days-to-cover", FactorCategory.RISK_ACTIVITY, 1.5),
    "F34": ("Securities-lending Fee Premium", FactorCategory.RISK_ACTIVITY, 1.5),
    "F35": ("Matched Call/Put IV Spread", FactorCategory.RISK_ACTIVITY, 1.0),
    "F36": ("Volatility Smirk / Options OI Shift", FactorCategory.RISK_ACTIVITY, 1.0),
    "F37": ("PIN", FactorCategory.RISK_ACTIVITY, 1.0),
    "F38": ("PEAD", FactorCategory.EVENTS, 4.0),
    "F39": ("Opportunistic vs Routine Insider Trades", FactorCategory.EVENTS, 3.0),
    "F40": ("Earnings-call Tone / Q&A Divergence / Guidance", FactorCategory.EVENTS, 3.0),
    "F41": ("VIX Level / Term Structure", FactorCategory.MACRO, 3.0),
    "F42": ("Credit Spreads / Excess Bond Premium", FactorCategory.MACRO, 2.0),
    "F43": ("Rate Uncertainty / USD Index", FactorCategory.MACRO, 2.0),
    "F44": ("Cross-sectional Dispersion", FactorCategory.MACRO, 4.0),
    "F45": ("Correlation Shocks / Macro Dominance", FactorCategory.MACRO, 4.0),
    "F46": ("Marginal Contribution to Risk", FactorCategory.CONTROL_GATE, 0.0),
    "F47": ("CVaR / Expected Shortfall / Drawdown", FactorCategory.CONTROL_GATE, 0.0),
    "F48": ("Point-in-time / Survivorship Integrity", FactorCategory.CONTROL_GATE, 0.0),
    "F49": ("Factor Crowding / Decay / Break-even Costs", FactorCategory.CONTROL_GATE, 0.0),
    "F50": ("DSR / PBO / Minimum Backtest Length", FactorCategory.CONTROL_GATE, 0.0),
}


def test_exact_50_unique_factor_ids_names_categories_and_weights() -> None:
    all_factors = DEFAULT_REGISTRY.all()
    ids = [f.factor_id for f in all_factors]
    assert len(ids) == 50
    assert len(set(ids)) == 50
    assert set(ids) == set(EXPECTED_SPEC.keys())

    for fid, (expected_name, expected_cat, expected_pct) in EXPECTED_SPEC.items():
        fdef = DEFAULT_REGISTRY.get(fid)
        assert fdef.factor_name == expected_name, f"{fid} name mismatch"
        assert fdef.category == expected_cat, f"{fid} category mismatch"
        assert abs((fdef.weight * 100.0) - expected_pct) < 1e-6, f"{fid} weight mismatch"
        assert fdef.identity_weight_approval == ApprovalStatus.APPROVED
        assert fdef.formula_approval == ApprovalStatus.PROPOSED_PENDING_REVIEW


def test_category_weights_sum_exactly() -> None:
    assert CATEGORY_WEIGHTS[FactorCategory.FUNDAMENTAL] == 0.25
    assert CATEGORY_WEIGHTS[FactorCategory.MOMENTUM] == 0.30
    assert CATEGORY_WEIGHTS[FactorCategory.RISK_ACTIVITY] == 0.20
    assert CATEGORY_WEIGHTS[FactorCategory.EVENTS] == 0.10
    assert CATEGORY_WEIGHTS[FactorCategory.MACRO] == 0.15
    assert CATEGORY_WEIGHTS[FactorCategory.CONTROL_GATE] == 0.00
    assert abs(sum(f.weight for f in DEFAULT_REGISTRY.scoring_factors()) - 1.0) < 1e-9


def test_all_nine_control_gates_reference_exact_approved_factor_ids() -> None:
    gates = evaluate_symbol_control_gates(
        symbol="INFY",
        pit_integrity_ok=True,
        universe_member_ok=True,
        beta=1.0,
        amihud_illiquidity=0.2,
    )
    gate_map = {g.gate_id: g.related_factor_ids for g in gates}
    assert gate_map == {
        "G_BETA_RISK": ("F01",),
        "G_AMIHUD_LIQUIDITY": ("F29",),
        "G_CAPACITY_TURNOVER": ("F30",),
        "G_MARKET_IMPACT": ("F32",),
        "G_MCR": ("F46",),
        "G_CVAR_DRAWDOWN": ("F47",),
        "G_PIT_SURVIVORSHIP": ("F48",),
        "G_CROWDING_DECAY": ("F49",),
        "G_DSR_PBO": ("F50",),
    }


def test_factor_35_exact_caveat_preserved() -> None:
    f35 = DEFAULT_REGISTRY.get("F35")
    assert f35.factor_name == "Matched Call/Put IV Spread"
    assert f35.caveat == "The matched call/put IV spread is not a put-call parity deviation."
