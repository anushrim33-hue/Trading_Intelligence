"""Independent 50-factor proposed intraday registry (Track B only)."""

from __future__ import annotations

from app.intraday.alpha.schemas import (
    INTRADAY_CATEGORY_WEIGHTS,
    IntradayCalcStatus,
    IntradayFactorCategory,
    IntradayFactorDirection,
    IntradayFactorSpec,
)


def _i(
    num: int,
    name: str,
    cat: IntradayFactorCategory,
    weight: float,
    formula: str,
    inputs: tuple[str, ...],
    lookback: str,
    direction: IntradayFactorDirection,
    *,
    ohlcv_sufficient: bool = True,
) -> IntradayFactorSpec:
    return IntradayFactorSpec(
        factor_id=f"I{num:02d}",
        factor_number=num,
        name=name,
        category=cat,
        weight=weight,
        formula=formula,
        required_inputs=inputs,
        lookback_bars=lookback,
        direction=direction,
        ohlcv_sufficient=ohlcv_sufficient,
        availability_status=(
            IntradayCalcStatus.COMPUTED
            if ohlcv_sufficient
            else IntradayCalcStatus.NOT_AVAILABLE
        ),
    )


# Category weights sum exactly: 0.25 + 0.20 + 0.15 + 0.15 + 0.10 + 0.10 + 0.05 = 1.00
INTRADAY_FACTOR_SPECS: tuple[IntradayFactorSpec, ...] = (
    # --- 1. Price Momentum & Trend (I01–I10, 25.0%) ---
    _i(1, "Short Momentum (5-bar)", IntradayFactorCategory.MOMENTUM, 0.025, "close/close[t-5]-1", ("close",), "5", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(2, "Medium Momentum (15-bar)", IntradayFactorCategory.MOMENTUM, 0.025, "close/close[t-15]-1", ("close",), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(3, "Long Momentum (30-bar)", IntradayFactorCategory.MOMENTUM, 0.025, "close/close[t-30]-1", ("close",), "30", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(4, "VWAP Deviation", IntradayFactorCategory.MOMENTUM, 0.025, "(close - session_vwap)/session_vwap", ("high", "low", "close", "volume"), "session", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(5, "VWAP Reclaim Signal", IntradayFactorCategory.MOMENTUM, 0.025, "1 if crossed above VWAP within last 3 bars", ("close", "vwap"), "3", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(6, "Opening Range Breakout", IntradayFactorCategory.MOMENTUM, 0.025, "(close - OR_high)/OR_range", ("high", "low", "close"), "opening_range", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(7, "Trend Persistence", IntradayFactorCategory.MOMENTUM, 0.025, "fraction of positive returns over last 10 bars", ("close",), "10", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(8, "Price Acceleration", IntradayFactorCategory.MOMENTUM, 0.025, "ret_5 - ret_10_prev", ("close",), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(9, "EMA Fast/Slow Spread", IntradayFactorCategory.MOMENTUM, 0.025, "(ema_9 - ema_21)/ema_21", ("close",), "21", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(10, "Intraday High Proximity", IntradayFactorCategory.MOMENTUM, 0.025, "close / session_high", ("high", "close"), "session", IntradayFactorDirection.HIGHER_IS_BETTER),
    # --- 2. Volume & Order-Flow Intelligence (I11–I20, 20.0%) ---
    _i(11, "Relative Volume (20-bar)", IntradayFactorCategory.VOLUME, 0.020, "volume / mean(volume, 20)", ("volume",), "20", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(12, "Volume Surprise (z-score)", IntradayFactorCategory.VOLUME, 0.020, "(volume - mean_20) / std_20", ("volume",), "20", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(13, "Volume Acceleration", IntradayFactorCategory.VOLUME, 0.020, "mean(vol_5)/mean(vol_15) - 1", ("volume",), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(14, "Volume-Price Confirmation", IntradayFactorCategory.VOLUME, 0.020, "sign(ret_1) * rel_volume", ("close", "volume"), "20", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(15, "On-Balance Volume Slope", IntradayFactorCategory.VOLUME, 0.020, "delta(OBV, 10) / sum(vol, 10)", ("close", "volume"), "10", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(16, "Dollar Volume Trend", IntradayFactorCategory.VOLUME, 0.020, "mean(dvol_5)/mean(dvol_20) - 1", ("close", "volume"), "20", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(17, "Aggressive Buy/Sell Imbalance", IntradayFactorCategory.VOLUME, 0.020, "(agg_buy - agg_sell)/(agg_buy + agg_sell)", ("tick_trade_flow",), "5", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=False),
    _i(18, "Trade Intensity", IntradayFactorCategory.VOLUME, 0.020, "trade_count / mean(trade_count, 20)", ("trade_count",), "20", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=False),
    _i(19, "Average Trade Size Shift", IntradayFactorCategory.VOLUME, 0.020, "(vol/trades) / mean_20(vol/trades)", ("volume", "trade_count"), "20", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=False),
    _i(20, "Cumulative Volume Delta", IntradayFactorCategory.VOLUME, 0.020, "cumsum(signed_trade_vol)", ("tick_trade_flow",), "session", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=False),
    # --- 3. Volatility & Risk (I21–I28, 15.0%) ---
    _i(21, "Realized Volatility (15-bar)", IntradayFactorCategory.VOLATILITY, 0.01875, "std(ret, 15)", ("close",), "15", IntradayFactorDirection.LOWER_IS_BETTER),
    _i(22, "ATR (14-bar) Normalized", IntradayFactorCategory.VOLATILITY, 0.01875, "ATR_14 / close", ("high", "low", "close"), "14", IntradayFactorDirection.LOWER_IS_BETTER),
    _i(23, "Range Expansion Ratio", IntradayFactorCategory.VOLATILITY, 0.01875, "(high-low) / mean(high-low, 15)", ("high", "low"), "15", IntradayFactorDirection.NEUTRAL),
    _i(24, "Downside Volatility (15-bar)", IntradayFactorCategory.VOLATILITY, 0.01875, "std(ret<0, 15)", ("close",), "15", IntradayFactorDirection.LOWER_IS_BETTER),
    _i(25, "Garman-Klass Volatility", IntradayFactorCategory.VOLATILITY, 0.01875, "sqrt(0.5*ln(H/L)^2 - (2ln2-1)*ln(C/O)^2)", ("open", "high", "low", "close"), "10", IntradayFactorDirection.LOWER_IS_BETTER),
    _i(26, "Intraday Drawdown from High", IntradayFactorCategory.VOLATILITY, 0.01875, "(close - session_high)/session_high", ("high", "close"), "session", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(27, "Tail Shock Ratio", IntradayFactorCategory.VOLATILITY, 0.01875, "max(|ret|, 15) / std(ret, 15)", ("close",), "15", IntradayFactorDirection.LOWER_IS_BETTER),
    _i(28, "Volatility Ratio (5/20)", IntradayFactorCategory.VOLATILITY, 0.01875, "std(ret, 5) / std(ret, 20)", ("close",), "20", IntradayFactorDirection.LOWER_IS_BETTER),
    # --- 4. Market Microstructure (I29–I36, 15.0%) ---
    _i(29, "Bid-Ask Spread (bps)", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "(ask-bid)/mid * 1e4", ("l1_quotes",), "1", IntradayFactorDirection.LOWER_IS_BETTER, ohlcv_sufficient=False),
    _i(30, "Order-Book Imbalance L1", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "(bid_qty - ask_qty)/(bid_qty + ask_qty)", ("l1_quotes",), "1", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=False),
    _i(31, "Order-Book Depth Imbalance L5", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "sum5(bid_qty-ask_qty)/sum5(bid+ask)", ("l2_order_book",), "1", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=False),
    _i(32, "Microprice Skew", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "(microprice - mid)/mid", ("l1_quotes",), "1", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=False),
    _i(33, "Intraday Kyle's Lambda", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "cov(dp, q)/var(q)", ("tick_trade_flow",), "20", IntradayFactorDirection.LOWER_IS_BETTER, ohlcv_sufficient=False),
    _i(34, "Roll Effective Spread Proxy", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "2*sqrt(max(0, -cov(dp_t, dp_{t-1})))/close", ("close",), "20", IntradayFactorDirection.LOWER_IS_BETTER, ohlcv_sufficient=True),
    _i(35, "Close Location Value (CLV)", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "((close-low)-(high-close))/(high-low)", ("high", "low", "close"), "1", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=True),
    _i(36, "Body-to-Range Efficiency", IntradayFactorCategory.MICROSTRUCTURE, 0.01875, "|close-open| / (high-low)", ("open", "high", "low", "close"), "5", IntradayFactorDirection.HIGHER_IS_BETTER, ohlcv_sufficient=True),
    # --- 5. Relative Strength & Sector Intelligence (I37–I42, 10.0%) ---
    _i(37, "RS vs Nifty (5-bar)", IntradayFactorCategory.RELATIVE_STRENGTH, 0.016667, "stock_ret_5 - index_ret_5", ("close", "index_close"), "5", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(38, "RS vs Nifty (15-bar)", IntradayFactorCategory.RELATIVE_STRENGTH, 0.016667, "stock_ret_15 - index_ret_15", ("close", "index_close"), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(39, "Sector Momentum (15-bar)", IntradayFactorCategory.RELATIVE_STRENGTH, 0.016667, "mean(sector_ret_15)", ("close", "sector"), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(40, "Stock vs Sector RS (15-bar)", IntradayFactorCategory.RELATIVE_STRENGTH, 0.016667, "stock_ret_15 - sector_ret_15", ("close", "sector"), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(41, "Intraday Market Breadth", IntradayFactorCategory.RELATIVE_STRENGTH, 0.016666, "fraction of liquid universe > VWAP", ("close", "vwap"), "session", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(42, "Cross-Sectional Return Rank", IntradayFactorCategory.RELATIVE_STRENGTH, 0.016666, "pct_rank(ret_15 across universe)", ("close",), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    # --- 6. Time-of-Day & Session Patterns (I43–I46, 10.0%) ---
    _i(43, "Intraday Seasonal Volume Ratio", IntradayFactorCategory.TIME_OF_DAY, 0.025, "vol / hist_same_minute_avg_vol", ("volume", "bar_start"), "multi_day", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(44, "Time-of-Day Volatility Ratio", IntradayFactorCategory.TIME_OF_DAY, 0.025, "range / hist_same_minute_avg_range", ("high", "low", "bar_start"), "multi_day", IntradayFactorDirection.NEUTRAL),
    _i(45, "Minutes Since Open Fraction", IntradayFactorCategory.TIME_OF_DAY, 0.025, "minutes_from_0915 / 375", ("bar_start",), "1", IntradayFactorDirection.NEUTRAL),
    _i(46, "Opening vs Midday Regime Flag", IntradayFactorCategory.TIME_OF_DAY, 0.025, "session phase bucket score", ("bar_start",), "1", IntradayFactorDirection.NEUTRAL),
    # --- 7. Market Regime Intelligence (I47–I50, 5.0%) ---
    _i(47, "Intraday Trend/Range Efficiency", IntradayFactorCategory.REGIME, 0.0125, "|close - close[t-15]| / sum(|delta_close|, 15)", ("close",), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
    _i(48, "Universe Cross-Sectional Dispersion", IntradayFactorCategory.REGIME, 0.0125, "std(universe ret_15)", ("close",), "15", IntradayFactorDirection.NEUTRAL),
    _i(49, "Intraday Volatility Regime", IntradayFactorCategory.REGIME, 0.0125, "pct_rank(index_vol_15, session)", ("index_close",), "session", IntradayFactorDirection.LOWER_IS_BETTER),
    _i(50, "Intraday Index Direction Alignment", IntradayFactorCategory.REGIME, 0.0125, "sign(stock_ret_15) * sign(index_ret_15)", ("close", "index_close"), "15", IntradayFactorDirection.HIGHER_IS_BETTER),
)


class IntradayFactorRegistry:
    """Immutable registry for the 50 candidate intraday factors."""

    def __init__(self, specs: tuple[IntradayFactorSpec, ...] = INTRADAY_FACTOR_SPECS) -> None:
        if len(specs) != 50:
            raise ValueError(f"Expected 50 intraday factors, got {len(specs)}.")
        self._by_id = {s.factor_id: s for s in specs}
        if len(self._by_id) != 50:
            raise ValueError("Duplicate intraday factor_id detected.")
        for cat, expected in INTRADAY_CATEGORY_WEIGHTS.items():
            actual = sum(s.weight for s in specs if s.category == cat)
            if abs(actual - expected) > 1e-6:
                raise ValueError(f"Category {cat.value} weight mismatch: {actual} != {expected}")

    def all(self) -> tuple[IntradayFactorSpec, ...]:
        return tuple(self._by_id.values())

    def get(self, factor_id: str) -> IntradayFactorSpec:
        return self._by_id[factor_id.strip().upper()]

    def by_category(self, category: IntradayFactorCategory) -> list[IntradayFactorSpec]:
        return [s for s in self._by_id.values() if s.category == category]

    def ohlcv_sufficient_factors(self) -> list[IntradayFactorSpec]:
        return [s for s in self._by_id.values() if s.ohlcv_sufficient]

    def specialist_unavailable_factors(self) -> list[IntradayFactorSpec]:
        return [s for s in self._by_id.values() if not s.ohlcv_sufficient]


DEFAULT_INTRADAY_REGISTRY = IntradayFactorRegistry()
