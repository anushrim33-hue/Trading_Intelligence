"""Intraday data-quality, liquidity, coverage, volatility, session, and PIT gates."""

from __future__ import annotations

from app.intraday.alpha.schemas import IntradayGateResult


def evaluate_intraday_gates(
    *,
    data_quality_ok: bool,
    pit_integrity_ok: bool,
    session_eligible: bool,
    coverage_pct: float,
    min_coverage_pct: float = 50.0,
    dollar_volume: float | None = None,
    min_dollar_volume: float = 1_000_000.0,
    realized_vol: float | None = None,
    max_realized_vol: float = 0.05,
) -> list[IntradayGateResult]:
    """Evaluate all 6 intraday risk and data gates."""
    liq_ok = dollar_volume is not None and dollar_volume >= min_dollar_volume
    vol_ok = realized_vol is not None and realized_vol <= max_realized_vol
    cov_ok = coverage_pct >= min_coverage_pct

    return [
        IntradayGateResult(gate_id="IG_DATA_QUALITY", gate_name="Data Quality Gate", passed=data_quality_ok, reason="OK" if data_quality_ok else "Failed intraday validation."),
        IntradayGateResult(gate_id="IG_PIT_INTEGRITY", gate_name="PIT Integrity Gate", passed=pit_integrity_ok, reason="OK" if pit_integrity_ok else "Incomplete/future bar detected."),
        IntradayGateResult(gate_id="IG_SESSION", gate_name="Session Eligibility Gate", passed=session_eligible, reason="OK" if session_eligible else "Outside NSE trading session."),
        IntradayGateResult(gate_id="IG_COVERAGE", gate_name="Factor Coverage Gate", passed=cov_ok, value=coverage_pct, reason="OK" if cov_ok else f"Coverage {coverage_pct:.1f}% < {min_coverage_pct:.1f}%."),
        IntradayGateResult(gate_id="IG_LIQUIDITY", gate_name="Liquidity Gate", passed=liq_ok, value=dollar_volume, reason="OK" if liq_ok else "Below minimum intraday dollar volume."),
        IntradayGateResult(gate_id="IG_VOLATILITY", gate_name="Volatility Risk Gate", passed=vol_ok, value=realized_vol, reason="OK" if vol_ok else "Intraday volatility exceeds threshold."),
    ]
