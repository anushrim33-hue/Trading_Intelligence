"""Centralized configurable risk limits for Track B intraday trading simulation."""

from __future__ import annotations

from pydantic import BaseModel, Field


class IntradayRiskConfig(BaseModel):
    """Versioned intraday risk limit configuration."""

    config_version: str = "1.0.0-phase7"
    max_risk_per_trade_pct: float = Field(default=0.005, gt=0.0, le=0.05)  # 0.5% capital
    max_daily_loss_pct: float = Field(default=0.02, gt=0.0, le=0.20)  # 2% capital
    warning_daily_loss_pct: float = Field(default=0.012, gt=0.0, le=0.20)
    max_consecutive_losses: int = Field(default=4, ge=1)
    max_portfolio_drawdown_pct: float = Field(default=0.05, gt=0.0, le=0.50)
    max_capital_per_instrument_pct: float = Field(default=0.15, gt=0.0, le=1.0)
    max_simultaneous_positions: int = Field(default=10, ge=1)
    max_gross_exposure_pct: float = Field(default=1.00, gt=0.0, le=1.0)
    max_net_exposure_pct: float = Field(default=1.00, gt=0.0, le=1.0)
    max_sector_exposure_pct: float = Field(default=0.35, gt=0.0, le=1.0)
    max_order_participation: float = Field(default=0.05, gt=0.0, le=0.50)
    min_dollar_volume: float = Field(default=1_000_000.0, ge=0.0)
    min_relative_volume: float = Field(default=0.5, ge=0.0)
    max_spread_bps: float = Field(default=25.0, gt=0.0)
    max_realized_vol: float = Field(default=0.04, gt=0.0)
    vol_spike_multiple: float = Field(default=2.5, gt=1.0)
    max_correlation: float = Field(default=0.85, gt=0.0, le=1.0)
    opening_restriction_minutes: int = Field(default=5, ge=0)
    force_exit_minutes_before_close: int = Field(default=10, ge=0)
