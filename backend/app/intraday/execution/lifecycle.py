"""Deterministic intraday entry, hold, add, reduce, exit, and forced-close lifecycle."""

from __future__ import annotations

from app.intraday.execution.schemas import IntradayAction, IntradayLifecycleDecision


def decide_intraday_action(
    *,
    symbol: str,
    has_position: bool,
    kill_switch_allows_entry: bool,
    force_end_of_session_exit: bool,
    risk_veto: bool,
    current_price: float,
    entry_price: float | None = None,
    peak_price: float | None = None,
    stop_loss_price: float | None = None,
    break_even_stop_active: bool = False,
    target_price: float | None = None,
    trailing_stop_pct: float = 0.015,
    bars_held: int = 0,
    max_hold_bars: int = 12,
    alpha_score: float | None = None,
    entry_threshold: float = 0.5,
    exit_threshold: float = -0.2,
    volatility_shock: bool = False,
    liquidity_deteriorated: bool = False,
) -> IntradayLifecycleDecision:
    """Evaluate hard controls first, then deterministic entry/exit lifecycle rules."""
    sym = symbol.strip().upper()

    if has_position:
        if force_end_of_session_exit:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="END_OF_SESSION_FORCE_EXIT", hard_risk_override=True, reason="Forced close before session end.")
        if risk_veto:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="HARD_RISK_VETO", hard_risk_override=True, reason="Hard risk control triggered exit.")
        if volatility_shock:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="VOLATILITY_SHOCK_EXIT", hard_risk_override=True, reason="Sudden volatility shock exit.")
        if liquidity_deteriorated:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="LIQUIDITY_DETERIORATION_EXIT", hard_risk_override=True, reason="Liquidity deteriorated below floor.")
        if stop_loss_price is not None and current_price <= stop_loss_price:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="STOP_LOSS", hard_risk_override=True, reason="Price breached stop-loss.")
        if break_even_stop_active and entry_price is not None and current_price <= entry_price:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="BREAK_EVEN_STOP", hard_risk_override=True, reason="Price returned to break-even stop.")
        if peak_price is not None and peak_price > 0 and (current_price / peak_price - 1.0) <= -trailing_stop_pct:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="TRAILING_STOP", hard_risk_override=True, reason="Price breached trailing stop.")
        if target_price is not None and current_price >= target_price:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="TARGET_HIT", reason="Profit target reached.")
        if bars_held >= max_hold_bars:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="TIME_EXIT", reason="Maximum holding horizon elapsed.")
        if alpha_score is not None and alpha_score <= exit_threshold:
            return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.EXIT, trigger_rule="SIGNAL_DETERIORATION", reason="Alpha dropped below exit threshold.")
        return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.HOLD, trigger_rule="HOLD_WITHIN_RULES", reason="Position remains within risk and signal rules.")

    # No existing long position: check all hard entry blockers first
    if force_end_of_session_exit:
        return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.SKIP, trigger_rule="SESSION_CLOSING", hard_risk_override=True, reason="New entries blocked near session close.")
    if not kill_switch_allows_entry:
        return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.SKIP, trigger_rule="KILL_SWITCH_HALT", hard_risk_override=True, reason="Kill-switch blocks new entries.")
    if risk_veto or volatility_shock or liquidity_deteriorated:
        return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.SKIP, trigger_rule="HARD_RISK_VETO", hard_risk_override=True, reason="Risk control blocks entry.")
    if alpha_score is None or alpha_score < entry_threshold:
        return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.SKIP, trigger_rule="BELOW_ENTRY_THRESHOLD", reason="Alpha score below entry threshold.")

    return IntradayLifecycleDecision(symbol=sym, action=IntradayAction.ENTER, trigger_rule="ENTRY_APPROVED", reason="Alpha and all risk checks passed.")
