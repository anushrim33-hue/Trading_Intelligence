"""Registry of 7 independent positional strategies (Track A research/paper only)."""

from __future__ import annotations

from app.positional.portfolio.schemas import (
    MarketRegime,
    RebalanceFrequency,
    StrategySpec,
)

STRATEGY_SPECS: tuple[StrategySpec, ...] = (
    StrategySpec(
        strategy_id="STRAT_CS_MOM",
        name="Cross-sectional Momentum",
        required_features=("F16", "F17", "F20", "F21"),
        allowed_regimes=(MarketRegime.BULL_LOW_VOL, MarketRegime.BULL_HIGH_VOL),
        holding_period_days=20,
        rebalance_frequency=RebalanceFrequency.MONTHLY,
        entry_threshold=0.5,
        exit_threshold=-0.2,
        explanation_code="MOM_CS_RANK",
    ),
    StrategySpec(
        strategy_id="STRAT_QUALITY_VALUE",
        name="Quality + Value",
        required_features=("F03", "F04", "F08", "F09", "F11", "F12", "F13"),
        allowed_regimes=(
            MarketRegime.BULL_LOW_VOL,
            MarketRegime.SIDEWAYS,
            MarketRegime.BEAR_HIGH_VOL,
        ),
        holding_period_days=60,
        rebalance_frequency=RebalanceFrequency.MONTHLY,
        entry_threshold=0.4,
        exit_threshold=-0.3,
        explanation_code="QUAL_VAL_BLEND",
    ),
    StrategySpec(
        strategy_id="STRAT_RESIDUAL_MOM",
        name="Residual Momentum",
        required_features=("F18", "F25"),
        allowed_regimes=(
            MarketRegime.BULL_LOW_VOL,
            MarketRegime.BULL_HIGH_VOL,
            MarketRegime.SIDEWAYS,
        ),
        holding_period_days=20,
        rebalance_frequency=RebalanceFrequency.MONTHLY,
        entry_threshold=0.4,
        exit_threshold=-0.25,
        explanation_code="RESID_MOM",
    ),
    StrategySpec(
        strategy_id="STRAT_SECTOR_ROTATION",
        name="Sector Rotation",
        required_features=("F19", "F44", "F45"),
        allowed_regimes=(MarketRegime.BULL_LOW_VOL, MarketRegime.SIDEWAYS),
        holding_period_days=20,
        rebalance_frequency=RebalanceFrequency.MONTHLY,
        entry_threshold=0.3,
        exit_threshold=-0.2,
        explanation_code="SEC_ROTATION",
    ),
    StrategySpec(
        strategy_id="STRAT_VOL_ADJ_MOM",
        name="Volatility-adjusted Momentum",
        required_features=("F16", "F17", "F24", "F25"),
        allowed_regimes=(MarketRegime.BULL_LOW_VOL, MarketRegime.SIDEWAYS),
        holding_period_days=20,
        rebalance_frequency=RebalanceFrequency.MONTHLY,
        entry_threshold=0.4,
        exit_threshold=-0.2,
        explanation_code="VOL_ADJ_MOM",
    ),
    StrategySpec(
        strategy_id="STRAT_MEAN_REVERSION",
        name="Mean Reversion",
        required_features=("F22", "F25"),
        allowed_regimes=(MarketRegime.SIDEWAYS, MarketRegime.BULL_HIGH_VOL),
        holding_period_days=10,
        rebalance_frequency=RebalanceFrequency.WEEKLY,
        entry_threshold=0.6,
        exit_threshold=0.0,
        explanation_code="ST_MEAN_REV",
    ),
    StrategySpec(
        strategy_id="STRAT_REGIME_ADAPTIVE",
        name="Market-regime Adaptive Strategy",
        required_features=("F16", "F08", "F03", "F41", "F44", "F45"),
        allowed_regimes=(
            MarketRegime.BULL_LOW_VOL,
            MarketRegime.BULL_HIGH_VOL,
            MarketRegime.SIDEWAYS,
            MarketRegime.BEAR_HIGH_VOL,
        ),
        holding_period_days=20,
        rebalance_frequency=RebalanceFrequency.MONTHLY,
        entry_threshold=0.35,
        exit_threshold=-0.25,
        explanation_code="REGIME_ADAPTIVE",
    ),
)


class StrategyRegistry:
    """Immutable lookup registry for pluggable positional strategies."""

    def __init__(self, specs: tuple[StrategySpec, ...] = STRATEGY_SPECS) -> None:
        self._by_id: dict[str, StrategySpec] = {s.strategy_id: s for s in specs}

    def all(self) -> tuple[StrategySpec, ...]:
        return tuple(self._by_id.values())

    def get(self, strategy_id: str) -> StrategySpec:
        if strategy_id not in self._by_id:
            raise KeyError(f"Unknown strategy_id '{strategy_id}'.")
        return self._by_id[strategy_id]

    def enabled(self) -> list[StrategySpec]:
        return [s for s in self._by_id.values() if s.enabled]


DEFAULT_STRATEGY_REGISTRY = StrategyRegistry()
