"""Phase 11.2 security master and identity reconciliation tests."""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from app.shared.security_master.identity import (
    IdentityMappingRecord,
    SecurityIdentityRegistry,
    build_identity_history,
    classify_missing_observations,
    detect_identifier_anomalies,
)


def test_ticker_change_same_isin_and_historical_lookup() -> None:
    df = pd.DataFrame(
        [
            {"TradDt": "2026-12-07", "ISIN": "INE288A01013", "TckrSymb": "MAHSCOOTER", "FinInstrmNm": "MAHARASHTRA SCOOTERS LTD"},
            {"TradDt": "2026-12-08", "ISIN": "INE288A01013", "TckrSymb": "BAJAJNIV", "FinInstrmNm": "BAJAJ NIVESH LIMITED"},
        ]
    )
    reg = build_identity_history(df)
    assert reg.lookup_symbol_by_isin("INE288A01013", date(2026, 12, 7)) == "MAHSCOOTER"
    assert reg.lookup_symbol_by_isin("INE288A01013", date(2026, 12, 8)) == "BAJAJNIV"
    assert reg.lookup_isin_by_symbol("MAHSCOOTER", date(2026, 12, 7)) == "INE288A01013"
    assert reg.lookup_isin_by_symbol("MAHSCOOTER", date(2026, 12, 8)) is None
    assert all(r.resolution_status == "CONFIRMED_TICKER_CHANGE_SAME_ISIN" for r in reg.records)


def test_isin_change_same_ticker_never_merged() -> None:
    df = pd.DataFrame(
        [
            {"TradDt": "2026-12-22", "ISIN": "INE323A01026", "TckrSymb": "BOSCHLTD", "FinInstrmNm": "BOSCH LIMITED"},
            {"TradDt": "2026-12-23", "ISIN": "INE323A01034", "TckrSymb": "BOSCHLTD", "FinInstrmNm": "BOSCH LIMITED"},
        ]
    )
    anomalies = detect_identifier_anomalies(df)
    assert anomalies["multi_isin_symbols"] == {"BOSCHLTD": ["INE323A01026", "INE323A01034"]}

    reg = build_identity_history(df)
    assert len(reg.records) == 2
    assert {r.isin for r in reg.records} == {"INE323A01026", "INE323A01034"}
    assert all(r.resolution_status == "UNRESOLVED_ISIN_CHANGE" for r in reg.records)
    assert reg.lookup_isin_by_symbol("BOSCHLTD", date(2026, 12, 22)) == "INE323A01026"
    assert reg.lookup_isin_by_symbol("BOSCHLTD", date(2026, 12, 23)) == "INE323A01034"


def test_rejects_duplicate_and_overlapping_validity_periods() -> None:
    r1 = IdentityMappingRecord(
        isin="INE000A01001", symbol="AAA", effective_from=date(2026, 12, 1), effective_to=date(2026, 12, 10)
    )
    with pytest.raises(ValueError, match="Duplicate"):
        SecurityIdentityRegistry([r1, r1])

    overlap_isin = IdentityMappingRecord(
        isin="INE000A01001", symbol="BBB", effective_from=date(2026, 12, 5), effective_to=date(2026, 12, 15)
    )
    with pytest.raises(ValueError, match="Overlapping validity period for ISIN"):
        SecurityIdentityRegistry([r1, overlap_isin])

    overlap_sym = IdentityMappingRecord(
        isin="INE000A01002", symbol="AAA", effective_from=date(2026, 12, 8), effective_to=date(2026, 12, 15)
    )
    with pytest.raises(ValueError, match="Overlapping validity period for symbol"):
        SecurityIdentityRegistry([r1, overlap_sym])

    # Inverted interval rejected
    with pytest.raises(ValueError, match="effective_to"):
        SecurityIdentityRegistry(
            [
                IdentityMappingRecord(
                    isin="INE000A01003", symbol="CCC", effective_from=date(2026, 12, 10), effective_to=date(2026, 12, 5)
                )
            ]
        )


def test_classify_missing_observations_distinguishes_patterns() -> None:
    dates = [date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 3)]
    df = pd.DataFrame(
        [
            {"TradDt": "2026-12-01", "ISIN": "FULL"},
            {"TradDt": "2026-12-02", "ISIN": "FULL"},
            {"TradDt": "2026-12-03", "ISIN": "FULL"},
            {"TradDt": "2026-12-02", "ISIN": "LATE"},
            {"TradDt": "2026-12-03", "ISIN": "LATE"},
            {"TradDt": "2026-12-01", "ISIN": "GONE"},
            {"TradDt": "2026-12-02", "ISIN": "GONE"},
            {"TradDt": "2026-12-01", "ISIN": "GAP"},
            {"TradDt": "2026-12-03", "ISIN": "GAP"},
        ]
    )
    out = classify_missing_observations(df, dates).set_index("isin")["classification"].to_dict()
    assert "FULL" not in out
    assert out["LATE"] == "FIRST_APPEARED_AFTER_START"
    assert out["GONE"] == "ABSENT_AT_WINDOW_END"
    assert out["GAP"] == "INTERMITTENT_GAP"
