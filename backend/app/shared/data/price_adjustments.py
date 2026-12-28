"""Deterministic, point-in-time corporate-action price adjustment engine (Phase 11.8.4D).

Strict invariants:
- Raw NSE bhavcopy prices are NEVER mutated.
- Only VERIFIED corporate actions with explicit positive ratio terms are applied.
- Prevents double adjustment via applied_action_ids tracking.
- Enforces point-in-time visibility (available_at <= as_of_utc).
- Rejects ambiguous/incomplete action terms rather than inventing adjustment factors.
- Price-adjustment factors (splits/bonuses/consolidations) are explicitly distinct from
  total-return dividend reinvestment.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Iterable

from pydantic import BaseModel, Field

from app.shared.data.pit import ensure_utc_timestamp
from app.shared.security_master.corporate_actions import (
    CorporateActionRecord,
    CorporateActionReviewStatus,
    CorporateActionType,
)

_SUPPORTED_RATIO_TYPES = {
    CorporateActionType.SPLIT,
    CorporateActionType.CONSOLIDATION,
    CorporateActionType.BONUS,
}


class RawPriceBar(BaseModel):
    isin: str
    trade_date: date
    open: float
    high: float
    low: float
    close: float
    volume: float


class AdjustedPriceBar(BaseModel):
    isin: str
    trade_date: date
    raw_open: float
    raw_high: float
    raw_low: float
    raw_close: float
    raw_volume: float
    adjusted_open: float
    adjusted_high: float
    adjusted_low: float
    adjusted_close: float
    adjusted_volume: float
    cumulative_price_factor: float
    applied_action_ids: list[str] = Field(default_factory=list)
    methodology_version: str = "split_bonus_ratio_v1"


def compute_action_price_factor(action: CorporateActionRecord) -> float:
    """Return multiplicative price adjustment factor (<1 for splits/bonuses, >1 for consolidation)."""
    if action.review_status != CorporateActionReviewStatus.VERIFIED:
        raise ValueError(f"Unverified corporate action {action.action_id} cannot adjust prices.")
    if action.action_type not in _SUPPORTED_RATIO_TYPES:
        raise ValueError(f"Unsupported action_type for price-ratio adjustment: {action.action_type}")
    num = action.ratio_numerator
    den = action.ratio_denominator
    if num is None or den is None or num <= 0 or den <= 0:
        raise ValueError(f"Corporate action {action.action_id} is missing valid positive ratio terms.")

    if action.action_type == CorporateActionType.BONUS:
        # Bonus A:B (num new shares per den held) -> post-bonus shares = (den + num) / den
        return den / (den + num)
    # SPLIT / CONSOLIDATION: num new shares for den old shares -> price multiplier = den / num
    return den / num


def adjust_price_series(
    bars: Iterable[RawPriceBar],
    actions: Iterable[CorporateActionRecord],
    *,
    as_of: datetime,
) -> list[AdjustedPriceBar]:
    """Derive a separate PIT-safe adjusted price series without mutating input RawPriceBars."""
    as_of_utc = ensure_utc_timestamp(as_of).to_pydatetime()
    bar_list = sorted(bars, key=lambda b: b.trade_date)
    if not bar_list:
        return []

    target_isin = bar_list[0].isin.strip().upper()
    seen_ids: set[str] = set()
    eligible: list[CorporateActionRecord] = []

    for a in actions:
        if a.isin.strip().upper() != target_isin:
            continue
        if a.action_id in seen_ids:
            continue  # prevent double adjustment on duplicate action objects
        seen_ids.add(a.action_id)
        if a.review_status != CorporateActionReviewStatus.VERIFIED:
            continue
        if a.action_type not in _SUPPORTED_RATIO_TYPES:
            continue
        if a.available_at is None or ensure_utc_timestamp(a.available_at).to_pydatetime() > as_of_utc:
            continue
        eff = a.ex_date or a.effective_date
        if eff is None:
            continue
        eligible.append(a)

    eligible.sort(key=lambda a: (a.ex_date or a.effective_date, a.action_id))

    out: list[AdjustedPriceBar] = []
    for b in bar_list:
        factor = 1.0
        applied: list[str] = []
        for a in eligible:
            eff = a.ex_date or a.effective_date
            assert eff is not None
            # Adjust strictly prior trading dates relative to ex/effective date
            if b.trade_date < eff:
                factor *= compute_action_price_factor(a)
                applied.append(a.action_id)
        vol_factor = (1.0 / factor) if factor > 0 else 1.0
        out.append(
            AdjustedPriceBar(
                isin=b.isin,
                trade_date=b.trade_date,
                raw_open=b.open,
                raw_high=b.high,
                raw_low=b.low,
                raw_close=b.close,
                raw_volume=b.volume,
                adjusted_open=round(b.open * factor, 6),
                adjusted_high=round(b.high * factor, 6),
                adjusted_low=round(b.low * factor, 6),
                adjusted_close=round(b.close * factor, 6),
                adjusted_volume=round(b.volume * vol_factor, 4),
                cumulative_price_factor=round(factor, 10),
                applied_action_ids=applied,
            )
        )
    return out
