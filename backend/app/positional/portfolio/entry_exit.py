"""Deterministic entry, hold, add, reduce, exit, and emergency risk exit engine.

Strict rule: a positive prediction alone NEVER triggers an ENTER decision.
Execution timing is strictly `next_session_close` (no same-close execution).
"""

from __future__ import annotations

from app.positional.portfolio.schemas import DecisionAction, TradeDecision


def decide_position_action(
    *,
    symbol: str,
    decision_timestamp: str,
    strategy_id: str,
    current_weight: float,
    target_weight: float,
    prediction_score: float | None,
    ev_net: float | None,
    hard_risk_veto: bool,
    liquidity_ok: bool,
    entry_threshold: float = 0.0,
    exit_threshold: float = -0.25,
    rebalance_band: float = 0.01,
    was_recently_exited: bool = False,
    reentry_cooldown_ok: bool = True,
    reference_price: float | None = None,
    estimated_cost: float | None = None,
) -> TradeDecision:
    """Produce a single auditable lifecycle decision for one symbol."""
    sym = symbol.strip().upper()
    thresholds = {
        "entry_threshold": entry_threshold,
        "exit_threshold": exit_threshold,
        "rebalance_band": rebalance_band,
    }

    # 1. Emergency / hard risk veto always overrides positive predictions
    if hard_risk_veto:
        action = DecisionAction.EXIT if current_weight > 0.0 else DecisionAction.SKIP
        return TradeDecision(
            symbol=sym,
            decision_timestamp=decision_timestamp,
            action=action,
            strategy_id=strategy_id,
            reference_price=reference_price,
            triggering_rule="HARD_RISK_VETO",
            thresholds=thresholds,
            supporting_prediction=prediction_score,
            supporting_ev_net=ev_net,
            risk_checks_passed=False,
            explanation_codes=["RISK_VETO_OVERRIDE"],
            target_weight=0.0,
            estimated_cost=estimated_cost,
        )

    # 2. Existing position lifecycle
    if current_weight > 0.0:
        if prediction_score is not None and prediction_score <= exit_threshold:
            return TradeDecision(
                symbol=sym,
                decision_timestamp=decision_timestamp,
                action=DecisionAction.EXIT,
                strategy_id=strategy_id,
                reference_price=reference_price,
                triggering_rule="EXIT_THRESHOLD_BREACH",
                thresholds=thresholds,
                supporting_prediction=prediction_score,
                supporting_ev_net=ev_net,
                risk_checks_passed=True,
                explanation_codes=["SIGNAL_EXIT"],
                target_weight=0.0,
                estimated_cost=estimated_cost,
            )
        delta = target_weight - current_weight
        if target_weight == 0.0:
            action, rule, code = DecisionAction.EXIT, "TARGET_ZERO_EXIT", "REBALANCE_EXIT"
        elif delta > rebalance_band and liquidity_ok and (ev_net is None or ev_net > 0):
            action, rule, code = DecisionAction.ADD, "TARGET_ABOVE_BAND", "REBALANCE_ADD"
        elif delta < -rebalance_band:
            action, rule, code = DecisionAction.REDUCE, "TARGET_BELOW_BAND", "REBALANCE_REDUCE"
        else:
            action, rule, code = DecisionAction.HOLD, "WITHIN_HOLD_BAND", "HOLD_EXISTING"
        return TradeDecision(
            symbol=sym,
            decision_timestamp=decision_timestamp,
            action=action,
            strategy_id=strategy_id,
            reference_price=reference_price,
            triggering_rule=rule,
            thresholds=thresholds,
            supporting_prediction=prediction_score,
            supporting_ev_net=ev_net,
            risk_checks_passed=True,
            explanation_codes=[code],
            target_weight=current_weight if action == DecisionAction.HOLD else target_weight,
            estimated_cost=estimated_cost,
        )

    # 3. New entry / re-entry: positive prediction ALONE is insufficient (require EV_net > 0 & liquidity)
    codes: list[str] = []
    if not liquidity_ok:
        codes.append("LIQUIDITY_FAILED")
    if was_recently_exited and not reentry_cooldown_ok:
        codes.append("REENTRY_COOLDOWN_ACTIVE")
    if prediction_score is None or prediction_score < entry_threshold:
        codes.append("BELOW_ENTRY_THRESHOLD")
    if ev_net is None or ev_net <= 0.0:
        codes.append("NON_POSITIVE_OR_MISSING_EV_NET")
    if target_weight <= 0.0:
        codes.append("ZERO_TARGET_WEIGHT")

    if codes:
        return TradeDecision(
            symbol=sym,
            decision_timestamp=decision_timestamp,
            action=DecisionAction.SKIP,
            strategy_id=strategy_id,
            reference_price=reference_price,
            triggering_rule="ENTRY_REQUIREMENTS_NOT_MET",
            thresholds=thresholds,
            supporting_prediction=prediction_score,
            supporting_ev_net=ev_net,
            risk_checks_passed=liquidity_ok,
            explanation_codes=codes,
            target_weight=0.0,
            estimated_cost=estimated_cost,
        )

    return TradeDecision(
        symbol=sym,
        decision_timestamp=decision_timestamp,
        action=DecisionAction.ENTER,
        strategy_id=strategy_id,
        reference_price=reference_price,
        triggering_rule="REENTRY_ELIGIBLE" if was_recently_exited else "INITIAL_ENTRY_ELIGIBLE",
        thresholds=thresholds,
        supporting_prediction=prediction_score,
        supporting_ev_net=ev_net,
        risk_checks_passed=True,
        explanation_codes=["ENTRY_APPROVED_NET_EV_POSITIVE"],
        target_weight=target_weight,
        estimated_cost=estimated_cost,
    )
