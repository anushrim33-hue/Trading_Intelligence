"""Capital protection kill-switch with manual reset and append-only audit log."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.intraday.risk.config import IntradayRiskConfig
from app.intraday.risk.schemas import KillSwitchState, RiskAuditEvent


class IntradayKillSwitch:
    """Hard-halt kill-switch that NEVER auto-resumes after triggering."""

    def __init__(self, config: IntradayRiskConfig | None = None) -> None:
        self.config = config or IntradayRiskConfig()
        self.state: KillSwitchState = KillSwitchState.ACTIVE
        self.audit_log: list[RiskAuditEvent] = []
        self.halt_reason: str | None = None

    def _record(self, event_type: str, before: KillSwitchState, after: KillSwitchState, trigger: str, details: dict) -> None:
        self.audit_log.append(
            RiskAuditEvent(
                event_id=uuid.uuid4().hex[:12],
                timestamp=datetime.now(timezone.utc),
                event_type=event_type,
                state_before=before.value,
                state_after=after.value,
                trigger=trigger,
                details=details,
            )
        )

    def can_open_new_entry(self) -> bool:
        return self.state in (KillSwitchState.ACTIVE, KillSwitchState.WARNING)

    def evaluate(
        self,
        *,
        daily_loss_pct: float,
        consecutive_losses: int,
        drawdown_pct: float,
    ) -> KillSwitchState:
        """Evaluate capital-protection limits. Never auto-resets from HALTED/MANUAL_RESET_REQUIRED."""
        if self.state in (KillSwitchState.HALTED, KillSwitchState.MANUAL_RESET_REQUIRED):
            return self.state

        before = self.state
        if daily_loss_pct >= self.config.max_daily_loss_pct:
            self.state = KillSwitchState.MANUAL_RESET_REQUIRED
            self.halt_reason = f"MAX_DAILY_LOSS:{daily_loss_pct:.4f}"
            self._record("KILL_SWITCH_HALT", before, self.state, self.halt_reason, {"daily_loss_pct": daily_loss_pct})
        elif consecutive_losses >= self.config.max_consecutive_losses:
            self.state = KillSwitchState.MANUAL_RESET_REQUIRED
            self.halt_reason = f"MAX_CONSECUTIVE_LOSSES:{consecutive_losses}"
            self._record("KILL_SWITCH_HALT", before, self.state, self.halt_reason, {"consecutive_losses": consecutive_losses})
        elif drawdown_pct >= self.config.max_portfolio_drawdown_pct:
            self.state = KillSwitchState.HALTED
            self.halt_reason = f"MAX_DRAWDOWN:{drawdown_pct:.4f}"
            self._record("KILL_SWITCH_HALT", before, self.state, self.halt_reason, {"drawdown_pct": drawdown_pct})
        elif daily_loss_pct >= self.config.warning_daily_loss_pct:
            self.state = KillSwitchState.WARNING
            if before != self.state:
                self._record("KILL_SWITCH_WARNING", before, self.state, "DAILY_LOSS_WARNING", {"daily_loss_pct": daily_loss_pct})
        return self.state

    def manual_reset(self, *, operator: str, confirmation_note: str) -> None:
        """Explicitly reset kill-switch to ACTIVE (never automatic)."""
        if not operator.strip() or not confirmation_note.strip():
            raise ValueError("Manual reset requires non-empty operator and confirmation_note.")
        before = self.state
        self.state = KillSwitchState.ACTIVE
        self.halt_reason = None
        self._record(
            "MANUAL_RESET",
            before,
            self.state,
            f"operator={operator}",
            {"confirmation_note": confirmation_note},
        )
