"""Phase 11.3.1 historical universe infrastructure tests (SYNTHETIC FIXTURES ONLY)."""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from app.shared.security_master.historical_universe import (
    HistoricalMembershipRecord,
    HistoricalUniverseRegistry,
    MembershipChangeType,
    MembershipVerificationStatus,
)


def _rec(
    isin: str,
    sym: str,
    eff_from: date,
    eff_to: date | None = None,
    *,
    avail_at: datetime | None = None,
    status: MembershipVerificationStatus = MembershipVerificationStatus.VERIFIED,
    change_type: MembershipChangeType = MembershipChangeType.RECONSTITUTION,
) -> HistoricalMembershipRecord:
    return HistoricalMembershipRecord(
        index_name="NIFTY 500",
        isin=isin,
        symbol_at_event=sym,
        effective_from=eff_from,
        effective_to=eff_to,
        available_at=avail_at or datetime(eff_from.year, eff_from.month, eff_from.day, 0, 0, tzinfo=timezone.utc),
        change_type=change_type,
        source_id="SYNTHETIC_TEST_FIXTURE",
        verification_status=status,
    )


def test_historical_lookup_additions_removals_and_pit_availability() -> None:
    # SYNTHETIC FIXTURE
    reg = HistoricalUniverseRegistry(
        [
            _rec("INE000A01001", "OLDCO", date(2025, 1, 1), date(2025, 6, 1), change_type=MembershipChangeType.INITIAL_SNAPSHOT),
            _rec("INE000A01002", "STAYCO", date(2025, 1, 1), None, change_type=MembershipChangeType.INITIAL_SNAPSHOT),
            _rec(
                "INE000A01003",
                "NEWCO",
                date(2025, 6, 1),
                None,
                avail_at=datetime(2025, 6, 2, 0, 0, tzinfo=timezone.utc),  # delayed PIT availability
                change_type=MembershipChangeType.ADDITION,
            ),
        ]
    )
    assert reg.get_members("NIFTY 500", date(2025, 3, 1)) == ["INE000A01001", "INE000A01002"]
    # On 2025-06-01 OLDCO is removed (exclusive bound), NEWCO not yet available_at
    assert reg.get_members("NIFTY 500", date(2025, 6, 1)) == ["INE000A01002"]
    # On 2025-06-02 NEWCO becomes visible
    assert reg.get_members("NIFTY 500", date(2025, 6, 2)) == ["INE000A01002", "INE000A01003"]
    assert reg.is_member("NIFTY 500", "INE000A01001", date(2025, 3, 1)) is True
    assert reg.is_member("NIFTY 500", "INE000A01001", date(2025, 6, 1)) is False


def test_rejects_duplicate_overlapping_and_inverted_intervals() -> None:
    r1 = _rec("INE000A01001", "AAA", date(2025, 1, 1), date(2025, 6, 1))
    with pytest.raises(ValueError, match="Duplicate"):
        HistoricalUniverseRegistry([r1, r1])

    with pytest.raises(ValueError, match="Overlapping"):
        HistoricalUniverseRegistry([r1, _rec("INE000A01001", "AAA", date(2025, 5, 1), date(2025, 9, 1))])

    with pytest.raises(ValueError, match="effective_to"):
        HistoricalUniverseRegistry([_rec("INE000A01001", "AAA", date(2025, 6, 1), date(2025, 5, 1))])


def test_unverified_membership_rejection_and_missing_evidence() -> None:
    empty_reg = HistoricalUniverseRegistry([])
    res = empty_reg.audit_survivorship_safety("NIFTY 500", date(2025, 1, 1), date(2025, 12, 31))
    assert res.is_survivorship_safe is False
    assert any("NO_MEMBERSHIP_EVIDENCE" in i for i in res.issues)

    reg = HistoricalUniverseRegistry(
        [_rec("INE000A01099", "UNV", date(2025, 1, 1), None, status=MembershipVerificationStatus.UNVERIFIED)]
    )
    with pytest.raises(ValueError, match="Unverified membership record rejected"):
        reg.get_members("NIFTY 500", date(2025, 2, 1), reject_unverified=True)


def test_survivorship_bias_detection_and_missing_price_not_delisting() -> None:
    # SYNTHETIC FIXTURE: single current-only snapshot backfilled into past
    reg = HistoricalUniverseRegistry(
        [
            _rec("INE000A01001", "A", date(2026, 12, 1), None, change_type=MembershipChangeType.INITIAL_SNAPSHOT),
            _rec("INE000A01002", "B", date(2026, 12, 1), None, change_type=MembershipChangeType.INITIAL_SNAPSHOT),
        ]
    )
    audit = reg.audit_survivorship_safety(
        "NIFTY 500",
        start_date=date(2026, 1, 1),  # precedes snapshot date
        end_date=date(2026, 12, 24),
        expected_count=500,
        observed_isins_by_date={date(2026, 12, 2): {"INE000A01001"}},  # INE000A01002 missing price
    )
    assert audit.is_survivorship_safe is False
    joined = " ".join(audit.issues)
    assert "UNSUPPORTED_HISTORICAL_DATE" in joined
    assert "CURRENT_ONLY_SNAPSHOT_RISK" in joined
    assert "INCOMPLETE_COVERAGE" in joined
    # Missing price reported neutrally — NEVER inferred as delisting
    assert audit.price_absent_not_inferred_delisting == {"2026-12-02": ["INE000A01002"]}
