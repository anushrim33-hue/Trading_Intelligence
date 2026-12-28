"""Control and validation gates for the positional 50-factor architecture.

Corrected approved factor ID mappings:
- F01: Beta / Downside Beta (risk gate)
- F29: Amihud Illiquidity (execution gate)
- F30: Strategy Capacity / Turnover (execution gate)
- F32: Market Impact / Kyle's Lambda (execution gate)
- F46: Marginal Contribution to Risk (portfolio control)
- F47: CVaR / Expected Shortfall / Drawdown (portfolio control)
- F48: Point-in-time / Survivorship Integrity (data gate)
- F49: Factor Crowding / Decay / Break-even Costs (deployment gate)
- F50: DSR / PBO / Minimum Backtest Length (validation gate)

Zero-weight factors never enter the composite score `S`.
A high composite factor score can NEVER override a failed hard gate.
"""

from __future__ import annotations

import numpy as np

from app.positional.factors.schemas import ControlGateResult, GateOutcome


def evaluate_symbol_control_gates(
    *,
    symbol: str,
    pit_integrity_ok: bool,
    universe_member_ok: bool,
    beta: float | None = None,
    downside_beta: float | None = None,
    amihud_illiquidity: float | None = None,
    cvar_95: float | None = None,
    max_drawdown: float | None = None,
    max_beta: float = 2.0,
    max_downside_beta: float = 2.2,
    max_amihud: float = 5.0,
    max_cvar_95: float = 0.08,
    max_drawdown_limit: float = 0.45,
) -> list[ControlGateResult]:
    """Evaluate all 9 approved control gates mapped to their exact factor IDs."""
    results: list[ControlGateResult] = []

    # 1. F01: Beta / Downside Beta (risk gate)
    if beta is None or not np.isfinite(beta):
        beta_outcome = GateOutcome.NOT_EVALUATED
        beta_reason = "Market beta not available."
    elif beta > max_beta or (
        downside_beta is not None
        and np.isfinite(downside_beta)
        and downside_beta > max_downside_beta
    ):
        beta_outcome = GateOutcome.FAIL
        beta_reason = f"Beta ({beta:.3f}) or downside beta ({downside_beta}) exceeded risk limit."
    else:
        beta_outcome = GateOutcome.PASS
        beta_reason = "Beta and downside beta within limits."
    results.append(
        ControlGateResult(
            gate_id="G_BETA_RISK",
            gate_name="Beta / Downside Beta",
            is_hard_gate=True,
            outcome=beta_outcome,
            value=beta if beta is not None and np.isfinite(beta) else None,
            threshold=f"beta <= {max_beta}, downside_beta <= {max_downside_beta}",
            reason=beta_reason,
            related_factor_ids=("F01",),
        )
    )

    # 2. F29: Amihud Illiquidity (execution gate)
    if amihud_illiquidity is None or not np.isfinite(amihud_illiquidity):
        liq_outcome = GateOutcome.NOT_EVALUATED
        liq_reason = "Amihud illiquidity not available."
    elif amihud_illiquidity > max_amihud:
        liq_outcome = GateOutcome.FAIL
        liq_reason = f"Amihud illiquidity ({amihud_illiquidity:.4f}) exceeds limit ({max_amihud})."
    else:
        liq_outcome = GateOutcome.PASS
        liq_reason = "Amihud illiquidity within liquid range."
    results.append(
        ControlGateResult(
            gate_id="G_AMIHUD_LIQUIDITY",
            gate_name="Amihud Illiquidity",
            is_hard_gate=True,
            outcome=liq_outcome,
            value=(
                amihud_illiquidity
                if amihud_illiquidity is not None and np.isfinite(amihud_illiquidity)
                else None
            ),
            threshold=f"amihud <= {max_amihud}",
            reason=liq_reason,
            related_factor_ids=("F29",),
        )
    )

    # 3. F30: Strategy Capacity / Turnover (execution gate — deferred)
    results.append(
        ControlGateResult(
            gate_id="G_CAPACITY_TURNOVER",
            gate_name="Strategy Capacity / Turnover",
            is_hard_gate=False,
            outcome=GateOutcome.DEFERRED,
            threshold="Evaluated in portfolio construction phase",
            reason="Deferred to Phase 3 portfolio construction.",
            related_factor_ids=("F30",),
        )
    )

    # 4. F32: Market Impact / Kyle's Lambda (execution gate — deferred)
    results.append(
        ControlGateResult(
            gate_id="G_MARKET_IMPACT",
            gate_name="Market Impact / Kyle's Lambda",
            is_hard_gate=False,
            outcome=GateOutcome.DEFERRED,
            threshold="Evaluated in execution/cost modeling phase",
            reason="Deferred to Phase 3 execution/cost modeling.",
            related_factor_ids=("F32",),
        )
    )

    # 5. F46: Marginal Contribution to Risk (portfolio control — deferred)
    results.append(
        ControlGateResult(
            gate_id="G_MCR",
            gate_name="Marginal Contribution to Risk",
            is_hard_gate=False,
            outcome=GateOutcome.DEFERRED,
            threshold="Evaluated in portfolio optimizer phase",
            reason="Deferred to Phase 3 portfolio optimizer.",
            related_factor_ids=("F46",),
        )
    )

    # 6. F47: CVaR / Expected Shortfall / Drawdown (portfolio control)
    if cvar_95 is None and max_drawdown is None:
        dd_outcome = GateOutcome.NOT_EVALUATED
        dd_reason = "CVaR and drawdown inputs not provided."
    elif (cvar_95 is not None and cvar_95 > max_cvar_95) or (
        max_drawdown is not None and max_drawdown > max_drawdown_limit
    ):
        dd_outcome = GateOutcome.FAIL
        dd_reason = f"CVaR ({cvar_95}) or max drawdown ({max_drawdown}) exceeded control limit."
    else:
        dd_outcome = GateOutcome.PASS
        dd_reason = "CVaR and drawdown within control limits."
    results.append(
        ControlGateResult(
            gate_id="G_CVAR_DRAWDOWN",
            gate_name="CVaR / Expected Shortfall / Drawdown",
            is_hard_gate=True,
            outcome=dd_outcome,
            value=cvar_95,
            threshold=f"cvar_95 <= {max_cvar_95}, max_drawdown <= {max_drawdown_limit}",
            reason=dd_reason,
            related_factor_ids=("F47",),
        )
    )

    # 7. F48: Point-in-time / Survivorship Integrity (data gate)
    pit_ok = pit_integrity_ok and universe_member_ok
    results.append(
        ControlGateResult(
            gate_id="G_PIT_SURVIVORSHIP",
            gate_name="Point-in-time / Survivorship Integrity",
            is_hard_gate=True,
            outcome=GateOutcome.PASS if pit_ok else GateOutcome.FAIL,
            threshold="pit_integrity_ok == True AND universe_member_ok == True",
            reason=(
                "PIT and historical universe checks passed."
                if pit_ok
                else f"Failed PIT/universe check for {symbol} (pit={pit_integrity_ok}, member={universe_member_ok})."
            ),
            related_factor_ids=("F48",),
        )
    )

    # 8. F49: Factor Crowding / Decay / Break-even Costs (deployment gate — deferred)
    results.append(
        ControlGateResult(
            gate_id="G_CROWDING_DECAY",
            gate_name="Factor Crowding / Decay / Break-even Costs",
            is_hard_gate=False,
            outcome=GateOutcome.DEFERRED,
            threshold="Evaluated in deployment monitoring phase",
            reason="Deferred to Phase 3 cross-factor monitoring.",
            related_factor_ids=("F49",),
        )
    )

    # 9. F50: DSR / PBO / Minimum Backtest Length (validation gate — deferred)
    results.append(
        ControlGateResult(
            gate_id="G_DSR_PBO",
            gate_name="DSR / PBO / Minimum Backtest Length",
            is_hard_gate=False,
            outcome=GateOutcome.DEFERRED,
            threshold="Evaluated in walk-forward validation phase",
            reason="Deferred to Phase 3 walk-forward validation.",
            related_factor_ids=("F50",),
        )
    )

    return results
