"""Category L — Risk-adjusted Strength and Market Activity (Factors F24–F37, 20% weight).

Includes explicit NOT_AVAILABLE handling for specialist microstructure/options/short-interest
factors (F31–F37). Factor F35 retains its mandatory caveat:
"the matched call/put IV spread is not a put-call parity deviation."
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.base import (
    build_output_frame,
    make_not_available_result,
    prepare_pit_daily_prices,
)
from app.positional.factors.schemas import CalculationStatus, FactorResult
from app.shared.data.pit import filter_as_of


def _bench_returns(
    benchmark_df: pd.DataFrame | None,
    observation_date: str | pd.Timestamp,
    benchmark_name: str,
) -> pd.Series:
    if benchmark_df is None or benchmark_df.empty:
        return pd.Series(dtype="float64")
    bdf = benchmark_df.copy()
    if "index_name" in bdf.columns:
        bdf = bdf.loc[bdf["index_name"].astype(str).str.upper() == benchmark_name.upper()]
    if "symbol" not in bdf.columns:
        bdf["symbol"] = benchmark_name
    pit_bench = prepare_pit_daily_prices(bdf, as_of=observation_date)
    if len(pit_bench) < 2:
        return pd.Series(dtype="float64")
    s = pit_bench.set_index("timestamp")["close"].astype("float64").pct_change().dropna()
    return s


def _specialist_passthrough(
    factor_id: str,
    df: pd.DataFrame | None,
    required_cols: set[str],
    calc_fn,
    observation_date: str | pd.Timestamp,
    symbols: list[str],
    missing_reason: str,
) -> FactorResult:
    if df is None or df.empty or not required_cols.issubset(df.columns):
        return make_not_available_result(
            factor_id, missing_reason, symbols=symbols, observation_date=str(observation_date)
        )
    pit_df = filter_as_of(df, as_of=observation_date) if "available_at" in df.columns else df.copy()
    if pit_df.empty:
        return make_not_available_result(
            factor_id,
            f"{missing_reason} (no rows with available_at <= observation_date).",
            symbols=symbols,
            observation_date=str(observation_date),
        )
    rows = calc_fn(pit_df)
    return FactorResult(
        factor_id=factor_id,
        status=CalculationStatus.COMPUTED,
        data=build_output_frame(rows, observation_date),
    )


def compute_risk_activity_factors(
    prices_df: pd.DataFrame,
    observation_date: str | pd.Timestamp,
    *,
    benchmark_df: pd.DataFrame | None = None,
    benchmark_name: str = "NIFTY_500_TRI",
    order_flow_df: pd.DataFrame | None = None,
    short_interest_df: pd.DataFrame | None = None,
    securities_lending_df: pd.DataFrame | None = None,
    options_df: pd.DataFrame | None = None,
    pin_df: pd.DataFrame | None = None,
) -> dict[str, FactorResult]:
    """Compute Factors F24–F37 strictly point-in-time."""
    pit_prices = prepare_pit_daily_prices(prices_df, as_of=observation_date)
    if pit_prices.empty:
        return {
            f"F{num:02d}": make_not_available_result(
                f"F{num:02d}",
                "No point-in-time daily price data available.",
                observation_date=str(observation_date),
            )
            for num in range(24, 38)
        }

    symbols = sorted(pit_prices["symbol"].unique().tolist())
    bench_rets = _bench_returns(benchmark_df, observation_date, benchmark_name)

    f24_rows, f25_rows, f26_rows, f27_rows, f28_rows, f29_rows, f30_rows = [], [], [], [], [], [], []
    for sym, grp in pit_prices.groupby("symbol", sort=True):
        rets = grp.set_index("timestamp")["close"].astype("float64").pct_change().dropna()
        # F24 Sharpe 63d
        if len(rets) >= 63 and rets.tail(63).std(ddof=1) > 0:
            r63 = rets.tail(63)
            f24_rows.append({"symbol": sym, "value": float((r63.mean() / r63.std(ddof=1)) * np.sqrt(252))})
        else:
            f24_rows.append({"symbol": sym, "value": np.nan})

        # F25 Realized Vol 60d
        if len(rets) >= 60:
            f25_rows.append({"symbol": sym, "value": float(rets.tail(60).std(ddof=1) * np.sqrt(252))})
        else:
            f25_rows.append({"symbol": sym, "value": np.nan})

        # F26 Idiosyncratic Vol (60d), F27 Beta (126d), F28 Downside Beta (126d)
        if not bench_rets.empty:
            aligned = pd.concat([rets.rename("r_i"), bench_rets.rename("r_m")], axis=1).dropna()
            if len(aligned) >= 60 and aligned["r_m"].tail(60).var(ddof=1) > 0:
                a60 = aligned.tail(60)
                beta60 = a60["r_i"].cov(a60["r_m"]) / a60["r_m"].var(ddof=1)
                resid = a60["r_i"] - beta60 * a60["r_m"]
                f26_rows.append({"symbol": sym, "value": float(resid.std(ddof=1) * np.sqrt(252))})
            else:
                f26_rows.append({"symbol": sym, "value": np.nan})

            if len(aligned) >= 126 and aligned["r_m"].tail(126).var(ddof=1) > 0:
                a126 = aligned.tail(126)
                f27_rows.append({"symbol": sym, "value": float(a126["r_i"].cov(a126["r_m"]) / a126["r_m"].var(ddof=1))})
                down = a126.loc[a126["r_m"] < 0]
                if len(down) >= 10 and down["r_m"].var(ddof=1) > 0:
                    f28_rows.append({"symbol": sym, "value": float(down["r_i"].cov(down["r_m"]) / down["r_m"].var(ddof=1))})
                else:
                    f28_rows.append({"symbol": sym, "value": np.nan})
            else:
                f27_rows.append({"symbol": sym, "value": np.nan})
                f28_rows.append({"symbol": sym, "value": np.nan})
        else:
            f26_rows.append({"symbol": sym, "value": np.nan})
            f27_rows.append({"symbol": sym, "value": np.nan})
            f28_rows.append({"symbol": sym, "value": np.nan})

        # F29 Amihud Illiquidity (21d)
        if "volume" in grp.columns and len(grp) >= 22:
            g22 = grp.tail(22).copy()
            g22["ret"] = g22["close"].pct_change().abs()
            g22["dvol"] = g22["close"] * g22["volume"]
            valid = g22.dropna(subset=["ret", "dvol"])
            valid = valid.loc[valid["dvol"] > 0]
            if len(valid) >= 15:
                f29_rows.append({"symbol": sym, "value": float((valid["ret"] / valid["dvol"]).mean() * 1e6)})
            else:
                f29_rows.append({"symbol": sym, "value": np.nan})
        else:
            f29_rows.append({"symbol": sym, "value": np.nan})

        # F30 Volume Trend Ratio (20d / 60d)
        if "volume" in grp.columns and len(grp) >= 60:
            v20 = grp["volume"].tail(20).mean()
            v60 = grp["volume"].tail(60).mean()
            f30_rows.append({"symbol": sym, "value": float(v20 / v60) if v60 > 0 else np.nan})
        else:
            f30_rows.append({"symbol": sym, "value": np.nan})

    def _status(rows: list[dict[str, object]]) -> CalculationStatus:
        return (
            CalculationStatus.COMPUTED
            if any(pd.notna(r["value"]) for r in rows)
            else CalculationStatus.INSUFFICIENT_HISTORY
        )

    results: dict[str, FactorResult] = {
        "F24": FactorResult(factor_id="F24", status=_status(f24_rows), data=build_output_frame(f24_rows, observation_date)),
        "F25": FactorResult(factor_id="F25", status=_status(f25_rows), data=build_output_frame(f25_rows, observation_date)),
        "F26": FactorResult(
            factor_id="F26",
            status=CalculationStatus.NOT_AVAILABLE if bench_rets.empty else _status(f26_rows),
            data=build_output_frame(f26_rows, observation_date),
            reason="Benchmark data required for idiosyncratic volatility." if bench_rets.empty else None,
        ),
        "F27": FactorResult(
            factor_id="F27",
            status=CalculationStatus.NOT_AVAILABLE if bench_rets.empty else _status(f27_rows),
            data=build_output_frame(f27_rows, observation_date),
            reason="Benchmark data required for market beta." if bench_rets.empty else None,
        ),
        "F28": FactorResult(
            factor_id="F28",
            status=CalculationStatus.NOT_AVAILABLE if bench_rets.empty else _status(f28_rows),
            data=build_output_frame(f28_rows, observation_date),
            reason="Benchmark data required for downside beta." if bench_rets.empty else None,
        ),
        "F29": FactorResult(factor_id="F29", status=_status(f29_rows), data=build_output_frame(f29_rows, observation_date)),
        "F30": FactorResult(factor_id="F30", status=_status(f30_rows), data=build_output_frame(f30_rows, observation_date)),
    }

    # --- Specialist Factors F31–F37 (explicit NOT_AVAILABLE when inputs absent) ---
    results["F31"] = _specialist_passthrough(
        "F31", order_flow_df, {"symbol", "buy_volume", "sell_volume"},
        lambda d: [
            {
                "symbol": s,
                "value": float((g["buy_volume"].sum() - g["sell_volume"].sum()) / (g["buy_volume"].sum() + g["sell_volume"].sum()))
                if (g["buy_volume"].sum() + g["sell_volume"].sum()) > 0 else np.nan,
            }
            for s, g in d.groupby("symbol")
        ],
        observation_date, symbols,
        "Specialist dataset 'specialist_order_flow' (buy_volume, sell_volume) not available.",
    )
    results["F32"] = _specialist_passthrough(
        "F32", order_flow_df, {"symbol", "price_change", "signed_order_flow"},
        lambda d: [
            {
                "symbol": s,
                "value": float(g["price_change"].cov(g["signed_order_flow"]) / g["signed_order_flow"].var(ddof=1))
                if len(g) >= 2 and g["signed_order_flow"].var(ddof=1) > 0 else np.nan,
            }
            for s, g in d.groupby("symbol")
        ],
        observation_date, symbols,
        "Specialist dataset 'specialist_order_flow' (price_change, signed_order_flow) not available for Kyle's lambda.",
    )
    results["F33"] = _specialist_passthrough(
        "F33", short_interest_df, {"symbol", "short_interest_shares", "float_shares"},
        lambda d: [
            {
                "symbol": s,
                "value": float(g["short_interest_shares"].iloc[-1] / g["float_shares"].iloc[-1])
                if g["float_shares"].iloc[-1] > 0 else np.nan,
            }
            for s, g in d.groupby("symbol")
        ],
        observation_date, symbols,
        "Specialist dataset 'specialist_short_interest' not available.",
    )
    results["F34"] = _specialist_passthrough(
        "F34", securities_lending_df, {"symbol", "borrow_fee_bps"},
        lambda d: [{"symbol": s, "value": float(g["borrow_fee_bps"].iloc[-1])} for s, g in d.groupby("symbol")],
        observation_date, symbols,
        "Specialist dataset 'specialist_securities_lending' not available.",
    )
    results["F35"] = _specialist_passthrough(
        "F35", options_df, {"symbol", "call_iv", "put_iv"},
        lambda d: [
            {"symbol": s, "value": float(g["call_iv"].iloc[-1] - g["put_iv"].iloc[-1])}
            for s, g in d.groupby("symbol")
        ],
        observation_date, symbols,
        "Specialist dataset 'specialist_options' (call_iv, put_iv) not available. "
        "Caveat: the matched call/put IV spread is not a put-call parity deviation.",
    )
    results["F36"] = _specialist_passthrough(
        "F36", options_df, {"symbol", "put_oi", "call_oi"},
        lambda d: [
            {
                "symbol": s,
                "value": float(g["put_oi"].sum() / g["call_oi"].sum())
                if g["call_oi"].sum() > 0 else np.nan,
            }
            for s, g in d.groupby("symbol")
        ],
        observation_date, symbols,
        "Specialist dataset 'specialist_options' (put_oi, call_oi) not available.",
    )
    results["F37"] = _specialist_passthrough(
        "F37", pin_df, {"symbol", "alpha_arrival", "mu_informed", "eps_buy", "eps_sell"},
        lambda d: [
            {
                "symbol": s,
                "value": float(
                    (g["alpha_arrival"].iloc[-1] * g["mu_informed"].iloc[-1])
                    / (
                        g["alpha_arrival"].iloc[-1] * g["mu_informed"].iloc[-1]
                        + g["eps_buy"].iloc[-1]
                        + g["eps_sell"].iloc[-1]
                    )
                )
                if (
                    g["alpha_arrival"].iloc[-1] * g["mu_informed"].iloc[-1]
                    + g["eps_buy"].iloc[-1]
                    + g["eps_sell"].iloc[-1]
                ) > 0
                else np.nan,
            }
            for s, g in d.groupby("symbol")
        ],
        observation_date, symbols,
        "Specialist dataset 'specialist_microstructure_pin' not available for PIN.",
    )

    return results
