"""Tests for Phase 11.8.4C schema hardening & Phase 11.8.4D price adjustment engine (SYNTHETIC)."""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from app.shared.data.price_adjustments import RawPriceBar, adjust_price_series
from app.shared.security_master.corporate_actions import (
    CorporateActionRecord,
    CorporateActionRegistry,
    CorporateActionReviewStatus,
    CorporateActionType,
)

SHA = "d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e"


def test_circular_supersession_and_invalid_ratio_rejected():
    reg = CorporateActionRegistry()
    with pytest.raises(ValueError, match="Circular supersession"):
        reg.add(
            CorporateActionRecord(
                action_id="CA_SELF",
                isin="INE000A01001",
                action_type=CorporateActionType.SPLIT,
                source_doc_id="DOC",
                source_sha256=SHA,
                supersedes_action_id="CA_SELF",
            )
        )
    with pytest.raises(ValueError, match="ratio_numerator must be > 0"):
        reg.add(
            CorporateActionRecord(
                action_id="CA_BAD_RATIO",
                isin="INE000A01001",
                action_type=CorporateActionType.SPLIT,
                ratio_numerator=0,
                ratio_denominator=1,
                source_doc_id="DOC",
                source_sha256=SHA,
            )
        )


def test_split_bonus_sequential_pit_and_no_double_adjustment():
    bars = [
        RawPriceBar(isin="INE000A01001", trade_date=date(2024, 1, 10), open=100, high=102, low=98, close=100, volume=1000),
        RawPriceBar(isin="INE000A01001", trade_date=date(2024, 2, 10), open=50, high=52, low=49, close=50, volume=2000),
        RawPriceBar(isin="INE000A01001", trade_date=date(2024, 3, 10), open=25, high=26, low=24, close=25, volume=4000),
    ]
    split = CorporateActionRecord(
        action_id="SPLIT_2_1",
        isin="INE000A01001",
        action_type=CorporateActionType.SPLIT,
        announcement_date=date(2024, 1, 15),
        available_at=datetime(2024, 1, 15, 12, 0, tzinfo=timezone.utc),
        ex_date=date(2024, 2, 1),
        ratio_numerator=2,
        ratio_denominator=1,
        source_doc_id="DOC1",
        source_sha256=SHA,
        review_status=CorporateActionReviewStatus.VERIFIED,
        reviewer_identity="alice.human",
    )
    bonus = CorporateActionRecord(
        action_id="BONUS_1_1",
        isin="INE000A01001",
        action_type=CorporateActionType.BONUS,
        announcement_date=date(2024, 2, 15),
        available_at=datetime(2024, 2, 15, 12, 0, tzinfo=timezone.utc),
        ex_date=date(2024, 3, 1),
        ratio_numerator=1,
        ratio_denominator=1,
        source_doc_id="DOC2",
        source_sha256=SHA,
        review_status=CorporateActionReviewStatus.VERIFIED,
        reviewer_identity="alice.human",
    )
    unverified = split.model_copy(update={"action_id": "UNVER", "review_status": CorporateActionReviewStatus.PENDING_REVIEW})

    # As of 2024-02-05: only split known (bonus is in the future!)
    adj_early = adjust_price_series(bars, [split, split, bonus, unverified], as_of=datetime(2024, 2, 5, tzinfo=timezone.utc))
    assert adj_early[0].raw_close == 100  # raw immutable
    assert adj_early[0].adjusted_close == 50.0
    assert adj_early[0].adjusted_volume == 2000.0
    assert adj_early[0].applied_action_ids == ["SPLIT_2_1"]  # no double adjustment, no bonus leak

    # As of 2024-03-15: both split + bonus applied chronologically
    adj_late = adjust_price_series(bars, [split, bonus, unverified], as_of=datetime(2024, 3, 15, tzinfo=timezone.utc))
    assert adj_late[0].adjusted_close == 25.0
    assert adj_late[0].adjusted_volume == 4000.0
    assert adj_late[0].applied_action_ids == ["SPLIT_2_1", "BONUS_1_1"]
    assert adj_late[1].adjusted_close == 25.0
    assert adj_late[2].adjusted_close == 25.0
