"""Position sizing engine enforcing single-stock, sector, cash, and liquidity limits."""

from __future__ import annotations

import numpy as np

from app.positional.portfolio.schemas import PortfolioConstraints, SizingMethod


def _enforce_constraints(
    raw_weights: dict[str, float],
    constraints: PortfolioConstraints,
    *,
    sector_map: dict[str, str] | None = None,
    capital: float | None = None,
    adv_map: dict[str, float] | None = None,
) -> dict[str, float]:
    """Iteratively project weights inside single-stock, sector, cash, min-size, and ADV caps."""
    max_investable = min(constraints.max_gross_exposure, 1.0 - constraints.min_cash_reserve)
    weights = {s: max(0.0, float(w)) for s, w in raw_weights.items() if np.isfinite(w) and w > 0.0}
    if not weights:
        return {}

    total = sum(weights.values())
    if total > 0:
        weights = {s: (w / total) * max_investable for s, w in weights.items()}

    # Single-stock cap + ADV participation cap
    for sym in list(weights.keys()):
        cap = constraints.max_single_stock_weight
        if capital and adv_map and sym in adv_map and adv_map[sym] > 0:
            adv_cap_weight = (constraints.max_adv_participation * adv_map[sym]) / capital
            cap = min(cap, adv_cap_weight)
        if weights[sym] > cap:
            weights[sym] = cap

    # Sector cap projection
    if sector_map:
        by_sector: dict[str, list[str]] = {}
        for sym in weights:
            sec = sector_map.get(sym, "UNKNOWN").upper()
            by_sector.setdefault(sec, []).append(sym)
        for sec, syms in by_sector.items():
            sec_sum = sum(weights[s] for s in syms)
            if sec_sum > constraints.max_sector_weight and sec_sum > 0:
                scale = constraints.max_sector_weight / sec_sum
                for s in syms:
                    weights[s] *= scale

    # Drop positions below min_position_size
    weights = {s: round(w, 8) for s, w in weights.items() if w >= constraints.min_position_size}

    # Final gross cap safety
    gross = sum(weights.values())
    if gross > max_investable and gross > 0:
        scale = max_investable / gross
        weights = {s: round(w * scale, 8) for s, w in weights.items()}

    return weights


def compute_position_sizes(
    symbols: list[str],
    method: SizingMethod,
    constraints: PortfolioConstraints,
    *,
    volatilities: dict[str, float] | None = None,
    risk_budgets: dict[str, float] | None = None,
    optimizer_weights: dict[str, float] | None = None,
    sector_map: dict[str, str] | None = None,
    capital: float | None = None,
    adv_map: dict[str, float] | None = None,
) -> dict[str, float]:
    """Compute constrained target portfolio weights for the requested sizing method."""
    clean_syms = sorted({s.strip().upper() for s in symbols})
    if not clean_syms:
        return {}

    if method == SizingMethod.EQUAL_WEIGHT:
        raw = {s: 1.0 / len(clean_syms) for s in clean_syms}
    elif method == SizingMethod.INVERSE_VOLATILITY:
        vols = volatilities or {}
        raw = {
            s: (1.0 / vols[s])
            for s in clean_syms
            if s in vols and np.isfinite(vols[s]) and vols[s] > 0.0
        }
    elif method == SizingMethod.VOLATILITY_TARGETED:
        vols = volatilities or {}
        per_asset_vol = constraints.target_portfolio_vol / np.sqrt(max(1, len(clean_syms)))
        raw = {
            s: (per_asset_vol / vols[s])
            for s in clean_syms
            if s in vols and np.isfinite(vols[s]) and vols[s] > 0.0
        }
    elif method == SizingMethod.RISK_BUDGET:
        budgets = risk_budgets or {s: 1.0 / len(clean_syms) for s in clean_syms}
        vols = volatilities or {}
        raw = {
            s: (budgets.get(s, 0.0) / vols[s])
            for s in clean_syms
            if s in vols and np.isfinite(vols[s]) and vols[s] > 0.0 and budgets.get(s, 0.0) > 0.0
        }
    elif method == SizingMethod.CONSTRAINED_OPTIMIZER:
        raw = dict(optimizer_weights or {})
    else:
        raise ValueError(f"Unsupported sizing method: {method}")

    return _enforce_constraints(
        raw,
        constraints,
        sector_map=sector_map,
        capital=capital,
        adv_map=adv_map,
    )
