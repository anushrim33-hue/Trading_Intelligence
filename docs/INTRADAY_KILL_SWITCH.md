# Intraday Kill Switch (`risk/kill_switch.py`)

States:
- `ACTIVE` — new entries allowed
- `WARNING` — new entries allowed, alert logged
- `HALTED` — hard halt (e.g., max drawdown); blocks all new entries
- `MANUAL_RESET_REQUIRED` — hard halt (daily loss or consecutive losses); blocks all new entries

Transitions are recorded in an append-only `audit_log`. The kill-switch **never** auto-resumes; `manual_reset(operator, confirmation_note)` is required.
