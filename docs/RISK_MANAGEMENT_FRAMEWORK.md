# Risk Management Framework (`risk.py`)

## Position-Level Controls
- `STOP_LOSS` (`hard_veto` / `execution_instruction`)
- `VOLATILITY_STOP` (`hard_veto` / `execution_instruction`)
- `TRAILING_STOP` (`hard_veto` / `execution_instruction`)
- `MAX_POSITION_EXPOSURE` (`research_alert`)

## Portfolio-Level Controls
- `MAX_GROSS_EXPOSURE` (`hard_veto`)
- `SECTOR_CONCENTRATION` (`hard_veto`)
- `PORTFOLIO_CVAR_95` (`hard_veto`)
- `PORTFOLIO_MAX_DRAWDOWN` (`hard_veto`)
- `MAX_TURNOVER` (`research_alert`)

Hard risk vetoes always override positive predictions or strategy recommendations.
