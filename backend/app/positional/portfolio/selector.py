"""Strategy eligibility and suitability selection engine."""

from __future__ import annotations

from app.positional.portfolio.schemas import (
    MarketRegime,
    StrategyEligibilityResult,
    StrategySpec,
)
from app.positional.portfolio.strategies import DEFAULT_STRATEGY_REGISTRY, StrategyRegistry


class StrategySelectionEngine:
    """Evaluates strategies against regime, coverage, liquidity, risk, and costs."""

    def __init__(self, registry: StrategyRegistry = DEFAULT_STRATEGY_REGISTRY) -> None:
        self.registry = registry

    def evaluate_all(
        self,
        *,
        market_regime: MarketRegime,
        avg_expected_excess_return: float | None,
        prediction_confidence: float,
        factor_coverage_pct: float,
        liquidity_ok: bool,
        risk_ok: bool,
        estimated_round_trip_cost: float,
        disabled_ids: set[str] | None = None,
    ) -> list[StrategyEligibilityResult]:
        disabled = disabled_ids or set()
        results: list[StrategyEligibilityResult] = []

        for spec in self.registry.all():
            results.append(
                self._evaluate_one(
                    spec,
                    market_regime=market_regime,
                    avg_expected_excess_return=avg_expected_excess_return,
                    prediction_confidence=prediction_confidence,
                    factor_coverage_pct=factor_coverage_pct,
                    liquidity_ok=liquidity_ok,
                    risk_ok=risk_ok,
                    estimated_round_trip_cost=estimated_round_trip_cost,
                    is_enabled=spec.enabled and spec.strategy_id not in disabled,
                )
            )
        return results

    @staticmethod
    def _evaluate_one(
        spec: StrategySpec,
        *,
        market_regime: MarketRegime,
        avg_expected_excess_return: float | None,
        prediction_confidence: float,
        factor_coverage_pct: float,
        liquidity_ok: bool,
        risk_ok: bool,
        estimated_round_trip_cost: float,
        is_enabled: bool,
    ) -> StrategyEligibilityResult:
        reasons: list[str] = []
        if not is_enabled:
            reasons.append("STRATEGY_DISABLED")
        if market_regime not in spec.allowed_regimes:
            reasons.append(f"REGIME_INCOMPATIBLE:{market_regime.value}")
        if factor_coverage_pct < spec.min_coverage_pct:
            reasons.append(f"LOW_FACTOR_COVERAGE:{factor_coverage_pct:.1f}<{spec.min_coverage_pct:.1f}")
        if not liquidity_ok:
            reasons.append("LIQUIDITY_GATE_FAILED")
        if not risk_ok:
            reasons.append("RISK_GATE_FAILED")
        if (
            avg_expected_excess_return is not None
            and avg_expected_excess_return <= estimated_round_trip_cost
        ):
            reasons.append("EXPECTED_RETURN_BELOW_ESTIMATED_COST")

        eligible = len(reasons) == 0
        # Deterministic bounded suitability score in [0, 1]
        regime_bonus = 0.40 if market_regime in spec.allowed_regimes else 0.0
        cov_score = 0.25 * min(1.0, max(0.0, factor_coverage_pct / 100.0))
        conf_score = 0.25 * min(1.0, max(0.0, prediction_confidence))
        cost_bonus = 0.10 if (avg_expected_excess_return or 0.0) > estimated_round_trip_cost else 0.0
        suitability = round(min(1.0, regime_bonus + cov_score + conf_score + cost_bonus), 4)

        return StrategyEligibilityResult(
            strategy_id=spec.strategy_id,
            enabled=is_enabled,
            eligible=eligible,
            suitability_score=suitability if is_enabled else 0.0,
            explanation=(
                f"{spec.name} eligible in {market_regime.value}."
                if eligible
                else f"{spec.name} rejected: {', '.join(reasons)}."
            ),
            rejection_reasons=reasons,
        )
