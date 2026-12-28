"""Stock selection engine with eligibility filtering, sector caps, and deduplication."""

from __future__ import annotations

from app.positional.portfolio.schemas import StockCandidate


def select_stock_candidates(
    candidates: list[StockCandidate],
    *,
    min_coverage_pct: float = 60.0,
    min_expected_return: float | None = None,
    min_probability: float | None = None,
    max_candidates: int = 25,
    max_per_sector: int = 6,
) -> tuple[list[StockCandidate], list[StockCandidate]]:
    """Filter, rank, deduplicate across strategies, and split into (selected, rejected)."""
    # Resolve duplicate symbols across strategies by keeping highest factor_score/expected_excess_return
    best_by_symbol: dict[str, StockCandidate] = {}
    for cand in candidates:
        sym = cand.symbol.strip().upper()
        reasons = list(cand.rejection_reasons)
        if not cand.hard_gate_passed and "HARD_RISK_GATE_FAILED" not in reasons:
            reasons.append("HARD_RISK_GATE_FAILED")
        if not cand.liquidity_ok and "LIQUIDITY_SCREEN_FAILED" not in reasons:
            reasons.append("LIQUIDITY_SCREEN_FAILED")
        if cand.coverage_pct < min_coverage_pct and "BELOW_MIN_COVERAGE" not in reasons:
            reasons.append("BELOW_MIN_COVERAGE")
        if (
            min_expected_return is not None
            and (cand.expected_excess_return is None or cand.expected_excess_return < min_expected_return)
            and "BELOW_MIN_EXPECTED_RETURN" not in reasons
        ):
            reasons.append("BELOW_MIN_EXPECTED_RETURN")
        if (
            min_probability is not None
            and (cand.outperform_probability is None or cand.outperform_probability < min_probability)
            and "BELOW_MIN_PROBABILITY" not in reasons
        ):
            reasons.append("BELOW_MIN_PROBABILITY")

        updated = cand.model_copy(
            update={
                "symbol": sym,
                "eligible": len(reasons) == 0,
                "rejection_reasons": reasons,
                "source_strategies": sorted(set([*cand.source_strategies, cand.strategy_id])),
            }
        )

        if sym not in best_by_symbol:
            best_by_symbol[sym] = updated
        else:
            existing = best_by_symbol[sym]
            merged_strats = sorted(set([*existing.source_strategies, *updated.source_strategies]))
            existing_key = (
                existing.eligible,
                existing.expected_excess_return if existing.expected_excess_return is not None else float("-inf"),
                existing.factor_score if existing.factor_score is not None else float("-inf"),
            )
            new_key = (
                updated.eligible,
                updated.expected_excess_return if updated.expected_excess_return is not None else float("-inf"),
                updated.factor_score if updated.factor_score is not None else float("-inf"),
            )
            winner = updated if new_key > existing_key else existing
            best_by_symbol[sym] = winner.model_copy(update={"source_strategies": merged_strats})

    eligible_pool = [c for c in best_by_symbol.values() if c.eligible]
    rejected_pool = [c for c in best_by_symbol.values() if not c.eligible]

    eligible_pool.sort(
        key=lambda c: (
            c.expected_excess_return if c.expected_excess_return is not None else float("-inf"),
            c.factor_score if c.factor_score is not None else float("-inf"),
            c.symbol,
        ),
        reverse=True,
    )

    selected: list[StockCandidate] = []
    sector_counts: dict[str, int] = {}

    for rank_idx, cand in enumerate(eligible_pool, start=1):
        sec = cand.sector.upper()
        if len(selected) >= max_candidates:
            rejected_pool.append(
                cand.model_copy(
                    update={
                        "eligible": False,
                        "rank": rank_idx,
                        "rejection_reasons": [*cand.rejection_reasons, "MAX_CANDIDATES_REACHED"],
                    }
                )
            )
            continue
        if sector_counts.get(sec, 0) >= max_per_sector:
            rejected_pool.append(
                cand.model_copy(
                    update={
                        "eligible": False,
                        "rank": rank_idx,
                        "rejection_reasons": [*cand.rejection_reasons, "SECTOR_CAP_REACHED"],
                    }
                )
            )
            continue
        sector_counts[sec] = sector_counts.get(sec, 0) + 1
        selected.append(cand.model_copy(update={"rank": rank_idx}))

    return selected, rejected_pool
