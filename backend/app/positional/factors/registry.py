"""Central registry of the approved 50 positional factors (Track A only).

All 50 factor IDs, names, categories, individual weights (in decimal summing to 1.0),
control gate designations, and the Factor 35 caveat match the signed-off specification.
Formula approval status (`formula_approval`) is tracked independently from
identity and weight approval (`identity_weight_approval`).
"""

from __future__ import annotations

from app.positional.factors.schemas import (
    ApprovalStatus,
    CATEGORY_WEIGHTS,
    CalculationStatus,
    FactorCategory,
    FactorDefinition,
    FactorDirection,
    MissingDataPolicy,
)


def _f(
    num: int,
    name: str,
    cat: FactorCategory,
    weight_pct: float,
    formula: str,
    datasets: tuple[str, ...],
    columns: tuple[str, ...],
    lookback: str,
    direction: FactorDirection,
    *,
    sector_relative: bool = False,
    specialist: bool = False,
    policy: MissingDataPolicy = MissingDataPolicy.PRESERVE_NAN,
    status: CalculationStatus = CalculationStatus.COMPUTED,
    gate_type: str | None = None,
    formula_approval: ApprovalStatus = ApprovalStatus.PROPOSED_PENDING_REVIEW,
    caveat: str | None = None,
) -> FactorDefinition:
    return FactorDefinition(
        factor_id=f"F{num:02d}",
        factor_number=num,
        factor_name=name,
        category=cat,
        weight=round(weight_pct / 100.0, 6),
        formula_summary=formula,
        required_datasets=datasets,
        required_columns=columns,
        lookback_period=lookback,
        direction=direction,
        sector_relative=sector_relative,
        missing_data_policy=policy,
        is_specialist=specialist,
        calculation_status=status,
        identity_weight_approval=ApprovalStatus.APPROVED,
        formula_approval=formula_approval,
        gate_type=gate_type,
        caveat=caveat,
    )


FACTOR_DEFINITIONS: tuple[FactorDefinition, ...] = (
    # --- Control Gate F01 (0% weight) ---
    _f(
        1, "Beta / Downside Beta", FactorCategory.CONTROL_GATE, 0.0,
        "cov(r_i, r_m) / var(r_m) and downside beta conditioned on r_m < 0",
        ("positional_daily", "benchmarks"), ("close",), "126d", FactorDirection.GATE,
        policy=MissingDataPolicy.FAIL_GATE, status=CalculationStatus.GATE_EVALUATED,
        gate_type="risk_gate",
    ),
    # --- Category F: Fundamental Value and Quality (F02–F15, sum = 25.0%) ---
    _f(2, "Size", FactorCategory.FUNDAMENTAL, 0.5, "-log(market_cap)",
       ("fundamentals",), ("market_cap",), "latest_pit", FactorDirection.LOWER_IS_BETTER),
    _f(3, "Value", FactorCategory.FUNDAMENTAL, 3.0, "book_value_per_share / close (composite value pending review)",
       ("positional_daily", "fundamentals"), ("close", "book_value_per_share"), "latest_pit",
       FactorDirection.HIGHER_IS_BETTER, sector_relative=True),
    _f(4, "Earnings / Cash-flow Yield", FactorCategory.FUNDAMENTAL, 2.0, "ttm_eps / close and ttm_fcf / market_cap",
       ("positional_daily", "fundamentals"), ("close", "ttm_eps", "ttm_fcf", "market_cap"), "TTM",
       FactorDirection.HIGHER_IS_BETTER, sector_relative=True),
    _f(5, "Investment / Asset Growth", FactorCategory.FUNDAMENTAL, 1.5, "(total_assets_t / total_assets_t_minus_1y) - 1",
       ("fundamentals",), ("total_assets", "total_assets_prev_yr"), "1Y",
       FactorDirection.LOWER_IS_BETTER, sector_relative=True),
    _f(6, "Net Payout / Equity Issuance", FactorCategory.FUNDAMENTAL, 1.0, "(dividends + buybacks - issuance) / market_cap",
       ("fundamentals",), ("net_payout", "market_cap"), "TTM",
       FactorDirection.HIGHER_IS_BETTER),
    _f(7, "Expected Growth", FactorCategory.FUNDAMENTAL, 1.0, "consensus or historical expected growth proxy (pending review)",
       ("fundamentals",), ("expected_growth",), "1Y",
       FactorDirection.HIGHER_IS_BETTER, sector_relative=True),
    _f(8, "Gross Profitability", FactorCategory.FUNDAMENTAL, 3.0, "ttm_gross_profit / total_assets",
       ("fundamentals",), ("ttm_gross_profit", "total_assets"), "TTM",
       FactorDirection.HIGHER_IS_BETTER, sector_relative=True),
    _f(9, "Operating Profitability / Quarterly ROE", FactorCategory.FUNDAMENTAL, 2.5, "ttm_operating_income / equity (or quarterly ROE)",
       ("fundamentals",), ("ttm_operating_income", "ttm_net_income", "avg_equity"), "TTM",
       FactorDirection.HIGHER_IS_BETTER, sector_relative=True),
    _f(10, "Asset Turnover / Gross Margin Change", FactorCategory.FUNDAMENTAL, 1.5, "delta(revenue / total_assets) and delta(gross_margin)",
       ("fundamentals",), ("ttm_revenue", "total_assets", "ttm_gross_profit"), "1Y",
       FactorDirection.HIGHER_IS_BETTER, sector_relative=True),
    _f(11, "Sloan Accruals / Earnings Quality", FactorCategory.FUNDAMENTAL, 2.5, "(ttm_net_income - ttm_cfo) / total_assets",
       ("fundamentals",), ("ttm_net_income", "ttm_cfo", "total_assets"), "TTM",
       FactorDirection.LOWER_IS_BETTER),
    _f(12, "Piotroski F-Score", FactorCategory.FUNDAMENTAL, 2.5, "Sum of 9 binary profitability, leverage, and efficiency signals",
       ("fundamentals",), ("ttm_net_income", "ttm_cfo", "total_assets", "total_debt", "ttm_gross_profit", "ttm_revenue"), "1Y",
       FactorDirection.HIGHER_IS_BETTER),
    _f(13, "Balance-sheet Safety / Leverage", FactorCategory.FUNDAMENTAL, 2.0, "total_debt / total_equity",
       ("fundamentals",), ("total_debt", "total_equity"), "latest_pit",
       FactorDirection.LOWER_IS_BETTER, sector_relative=True),
    _f(14, "Earnings / ROE Stability", FactorCategory.FUNDAMENTAL, 1.0, "std(quarterly_roe, 8Q–12Q)",
       ("fundamentals",), ("quarterly_roe",), "12Q",
       FactorDirection.LOWER_IS_BETTER),
    _f(15, "Distress Risk", FactorCategory.FUNDAMENTAL, 1.0, "Composite distress probability / Z-score proxy (pending review)",
       ("fundamentals", "positional_daily"), ("total_debt", "total_assets", "ttm_ebit", "market_cap"), "TTM",
       FactorDirection.LOWER_IS_BETTER),
    # --- Category M: Price Trend and Momentum (F16–F23, sum = 30.0%) ---
    _f(16, "Risk-managed Cross-sectional Momentum", FactorCategory.MOMENTUM, 7.0, "(close[t-21] / close[t-252] - 1) / realized_vol",
       ("positional_daily",), ("close",), "252d (skip 21d)", FactorDirection.HIGHER_IS_BETTER),
    _f(17, "Volatility-scaled Momentum", FactorCategory.MOMENTUM, 2.0, "intermediate_return / realized_vol_60d",
       ("positional_daily",), ("close",), "126d (skip 21d)", FactorDirection.HIGHER_IS_BETTER),
    _f(18, "Residual Momentum", FactorCategory.MOMENTUM, 5.0, "cumulative factor-model residual return (pending model review)",
       ("positional_daily", "benchmarks"), ("close",), "252d (skip 21d)", FactorDirection.HIGHER_IS_BETTER),
    _f(19, "Industry Momentum", FactorCategory.MOMENTUM, 3.0, "sector/industry aggregate 6m–12m return",
       ("positional_daily",), ("close", "sector"), "126d", FactorDirection.HIGHER_IS_BETTER),
    _f(20, "52-week-high Ratio", FactorCategory.MOMENTUM, 2.0, "close[t] / max(high[t-251..t])",
       ("positional_daily",), ("high", "close"), "252d", FactorDirection.HIGHER_IS_BETTER),
    _f(21, "Multi-horizon Trend", FactorCategory.MOMENTUM, 5.0, "Weighted composite of close/SMA(50,100,200) - 1",
       ("positional_daily",), ("close",), "200d", FactorDirection.HIGHER_IS_BETTER),
    _f(22, "Short-term Reversal", FactorCategory.MOMENTUM, 3.0, "(close[t] / close[t-21]) - 1",
       ("positional_daily",), ("close",), "21d", FactorDirection.LOWER_IS_BETTER),
    _f(23, "Momentum Gap / Market-state Conditioning", FactorCategory.MOMENTUM, 3.0, "Momentum conditioned on benchmark/VIX regime (pending review)",
       ("positional_daily", "benchmarks"), ("close",), "252d", FactorDirection.HIGHER_IS_BETTER),
    # --- Category L: Risk-adjusted Strength and Market Activity (F24–F37, sum = 20.0%) ---
    _f(24, "Betting Against Beta", FactorCategory.RISK_ACTIVITY, 4.0, "market_beta (126d); lower beta favored",
       ("positional_daily", "benchmarks"), ("close",), "126d", FactorDirection.LOWER_IS_BETTER),
    _f(25, "Idiosyncratic Volatility", FactorCategory.RISK_ACTIVITY, 2.0, "std(OLS residual vs benchmark) * sqrt(252)",
       ("positional_daily", "benchmarks"), ("close",), "60d", FactorDirection.LOWER_IS_BETTER),
    _f(26, "MAX / Maximum Daily Return", FactorCategory.RISK_ACTIVITY, 1.0, "max(daily_return over last 21 trading days)",
       ("positional_daily",), ("close",), "21d", FactorDirection.LOWER_IS_BETTER),
    _f(27, "Downside Semivolatility / Skewness", FactorCategory.RISK_ACTIVITY, 2.0, "downside_semivol_60d / realized skewness (pending review)",
       ("positional_daily",), ("close",), "60d", FactorDirection.LOWER_IS_BETTER),
    _f(28, "Kurtosis / Tail Risk", FactorCategory.RISK_ACTIVITY, 2.0, "excess kurtosis of daily returns (60d–252d)",
       ("positional_daily",), ("close",), "126d", FactorDirection.LOWER_IS_BETTER),
    _f(29, "Amihud Illiquidity", FactorCategory.RISK_ACTIVITY, 0.0, "mean(|r_t| / dollar_volume_t) * 1e6",
       ("positional_daily",), ("close", "volume"), "21d", FactorDirection.GATE,
       policy=MissingDataPolicy.FAIL_GATE, status=CalculationStatus.GATE_EVALUATED,
       gate_type="execution_gate"),
    _f(30, "Strategy Capacity / Turnover", FactorCategory.RISK_ACTIVITY, 0.0, "ADV capacity and portfolio turnover limit check",
       ("positional_daily",), ("close", "volume"), "21d", FactorDirection.GATE,
       policy=MissingDataPolicy.PRESERVE_NAN, status=CalculationStatus.DEFERRED_LATER_PHASE,
       gate_type="execution_gate"),
    _f(31, "Order-flow Imbalance", FactorCategory.RISK_ACTIVITY, 3.0, "(buy_vol - sell_vol) / (buy_vol + sell_vol)",
       ("specialist_order_flow",), ("buy_volume", "sell_volume"), "20d",
       FactorDirection.HIGHER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    _f(32, "Market Impact / Kyle's Lambda", FactorCategory.RISK_ACTIVITY, 0.0, "cov(delta_p, signed_order_flow) / var(signed_order_flow)",
       ("specialist_order_flow",), ("price_change", "signed_order_flow"), "20d", FactorDirection.GATE,
       specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE, gate_type="execution_gate"),
    _f(33, "Short Interest / Days-to-cover", FactorCategory.RISK_ACTIVITY, 1.5, "short_interest_shares / float_shares (or ADV)",
       ("specialist_short_interest",), ("short_interest_shares", "float_shares"), "latest_pit",
       FactorDirection.LOWER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    _f(34, "Securities-lending Fee Premium", FactorCategory.RISK_ACTIVITY, 1.5, "annualized_borrow_fee_bps",
       ("specialist_securities_lending",), ("borrow_fee_bps",), "latest_pit",
       FactorDirection.LOWER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    _f(35, "Matched Call/Put IV Spread", FactorCategory.RISK_ACTIVITY, 1.0, "matched_call_iv - matched_put_iv",
       ("specialist_options",), ("call_iv", "put_iv", "strike", "expiry"), "latest_pit",
       FactorDirection.HIGHER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE,
       caveat="The matched call/put IV spread is not a put-call parity deviation."),
    _f(36, "Volatility Smirk / Options OI Shift", FactorCategory.RISK_ACTIVITY, 1.0, "otm_put_iv - atm_call_iv and delta(put_oi / call_oi)",
       ("specialist_options",), ("put_oi", "call_oi", "call_iv", "put_iv"), "latest_pit",
       FactorDirection.LOWER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    _f(37, "PIN", FactorCategory.RISK_ACTIVITY, 1.0, "(alpha * mu) / (alpha * mu + eps_b + eps_s)",
       ("specialist_microstructure_pin",), ("alpha_arrival", "mu_informed", "eps_buy", "eps_sell"), "20d",
       FactorDirection.NEUTRAL, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    # --- Category E: Earnings and Information Events (F38–F40, sum = 10.0%) ---
    _f(38, "PEAD", FactorCategory.EVENTS, 4.0, "Standardized unexpected earnings / post-earnings drift (pending review)",
       ("fundamentals", "earnings_events"), ("actual_eps", "consensus_eps", "surprise_std"), "4Q",
       FactorDirection.HIGHER_IS_BETTER),
    _f(39, "Opportunistic vs Routine Insider Trades", FactorCategory.EVENTS, 3.0, "net_opportunistic_insider_buy_value / market_cap",
       ("specialist_insider_transactions",), ("transaction_type", "value", "market_cap"), "90d",
       FactorDirection.HIGHER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    _f(40, "Earnings-call Tone / Q&A Divergence / Guidance", FactorCategory.EVENTS, 3.0, "NLP sentiment score in [-1, 1] (pending model review)",
       ("specialist_earnings_nlp",), ("sentiment_score",), "latest_call",
       FactorDirection.HIGHER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    # --- Category G: Macro Regime and Market Opportunity (F41–F45, sum = 15.0%) ---
    _f(41, "VIX Level / Term Structure", FactorCategory.MACRO, 3.0, "india_vix_close and front/back term slope (pending review)",
       ("macro_vix",), ("series_name", "value"), "latest_pit", FactorDirection.LOWER_IS_BETTER),
    _f(42, "Credit Spreads / Excess Bond Premium", FactorCategory.MACRO, 2.0, "corporate_yield - sovereign_yield / excess bond premium",
       ("specialist_credit_spreads",), ("credit_spread_bps",), "latest_pit",
       FactorDirection.LOWER_IS_BETTER, specialist=True, policy=MissingDataPolicy.MARK_NOT_AVAILABLE,
       status=CalculationStatus.NOT_AVAILABLE),
    _f(43, "Rate Uncertainty / USD Index", FactorCategory.MACRO, 2.0, "rate volatility and DXY / USD-INR regime (pending review)",
       ("macro_vix",), ("series_name", "value"), "63d", FactorDirection.LOWER_IS_BETTER),
    _f(44, "Cross-sectional Dispersion", FactorCategory.MACRO, 4.0, "cross-sectional std of universe daily/21d returns",
       ("positional_daily",), ("symbol", "close"), "21d", FactorDirection.HIGHER_IS_BETTER),
    _f(45, "Correlation Shocks / Macro Dominance", FactorCategory.MACRO, 4.0, "average pairwise correlation / PC1 variance share (pending review)",
       ("positional_daily",), ("symbol", "close"), "63d", FactorDirection.LOWER_IS_BETTER),
    # --- Control & Validation Gates (F46–F50, 0% weight) ---
    _f(46, "Marginal Contribution to Risk", FactorCategory.CONTROL_GATE, 0.0,
       "Portfolio marginal contribution to risk (MCR) limit check",
       ("positional_daily",), ("close",), "252d", FactorDirection.GATE,
       policy=MissingDataPolicy.PRESERVE_NAN, status=CalculationStatus.DEFERRED_LATER_PHASE,
       gate_type="portfolio_control"),
    _f(47, "CVaR / Expected Shortfall / Drawdown", FactorCategory.CONTROL_GATE, 0.0,
       "Tail risk control on CVaR(95%), Expected Shortfall, and max drawdown",
       ("positional_daily",), ("close",), "252d", FactorDirection.GATE,
       policy=MissingDataPolicy.FAIL_GATE, status=CalculationStatus.GATE_EVALUATED,
       gate_type="portfolio_control"),
    _f(48, "Point-in-time / Survivorship Integrity", FactorCategory.CONTROL_GATE, 0.0,
       "Pass iff available_at <= as_of and universe membership verified for observation_date",
       ("positional_daily", "fundamentals", "universe_membership"),
       ("symbol", "available_at", "effective_from", "effective_to"),
       "snapshot", FactorDirection.GATE, policy=MissingDataPolicy.FAIL_GATE,
       status=CalculationStatus.GATE_EVALUATED, gate_type="data_gate"),
    _f(49, "Factor Crowding / Decay / Break-even Costs", FactorCategory.CONTROL_GATE, 0.0,
       "Deployment gate monitoring crowding, alpha decay, and break-even transaction costs",
       ("backtest_returns",), ("factor_returns", "turnover"), "rolling", FactorDirection.GATE,
       policy=MissingDataPolicy.PRESERVE_NAN, status=CalculationStatus.DEFERRED_LATER_PHASE,
       gate_type="deployment_gate"),
    _f(50, "DSR / PBO / Minimum Backtest Length", FactorCategory.CONTROL_GATE, 0.0,
       "Statistical validation gate: Deflated Sharpe Ratio, PBO, and MinBTL",
       ("backtest_returns",), ("strategy_returns", "num_trials"), "full_backtest", FactorDirection.GATE,
       policy=MissingDataPolicy.PRESERVE_NAN, status=CalculationStatus.DEFERRED_LATER_PHASE,
       gate_type="validation_gate"),
)


class FactorRegistry:
    """Immutable lookup registry for the approved 50 positional factors."""

    def __init__(self, definitions: tuple[FactorDefinition, ...] = FACTOR_DEFINITIONS) -> None:
        if len(definitions) != 50:
            raise ValueError(f"Expected exactly 50 factors, got {len(definitions)}.")
        self._by_id: dict[str, FactorDefinition] = {d.factor_id: d for d in definitions}
        if len(self._by_id) != 50:
            raise ValueError("Duplicate factor_id entries detected in registry.")
        self._validate_weights(definitions)

    @staticmethod
    def _validate_weights(definitions: tuple[FactorDefinition, ...]) -> None:
        for cat, expected in CATEGORY_WEIGHTS.items():
            actual = sum(d.weight for d in definitions if d.category == cat)
            if abs(actual - expected) > 1e-9:
                raise ValueError(
                    f"Category {cat.value} weight sum mismatch: expected {expected}, got {actual:.10f}"
                )

    def all(self) -> tuple[FactorDefinition, ...]:
        return tuple(self._by_id.values())

    def get(self, factor_id: str) -> FactorDefinition:
        key = factor_id.strip().upper()
        if key not in self._by_id:
            raise KeyError(f"Unknown factor_id '{factor_id}'.")
        return self._by_id[key]

    def by_category(self, category: FactorCategory) -> list[FactorDefinition]:
        return [d for d in self._by_id.values() if d.category == category]

    def scoring_factors(self) -> list[FactorDefinition]:
        """Return only positive-weight scoring factors (excludes all 0%-weight gates)."""
        return [
            d for d in self._by_id.values()
            if d.category != FactorCategory.CONTROL_GATE and d.weight > 0.0
        ]

    def specialist_factors(self) -> list[FactorDefinition]:
        return [d for d in self._by_id.values() if d.is_specialist]

    def gate_factors(self) -> list[FactorDefinition]:
        """Return all 9 zero-weight control/execution/validation gate factors."""
        return [
            d for d in self._by_id.values()
            if d.direction == FactorDirection.GATE or d.weight == 0.0
        ]


DEFAULT_REGISTRY = FactorRegistry()
