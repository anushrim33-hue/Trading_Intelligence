export type NavSection =
  | "charts"
  | "overview"
  | "market"
  | "screener"
  | "watchlist"
  | "positional"
  | "intraday"
  | "factors"
  | "strategies"
  | "patterns"
  | "portfolio"
  | "paper"
  | "backtesting"
  | "governance"
  | "membership-review"
  | "reviewer-enablement"
  | "predictive-research"
  | "datacenter"
  | "experiments"
  | "reports"
  | "settings";

export type Timeframe = "1D" | "1W" | "1M" | "3M" | "6M" | "1Y" | "5Y" | "ALL";

export type UniverseFilter = "nifty50" | "nifty500" | "all";

export interface TerminalIndexQuote {
  name: string;
  symbol?: string;
  status: string;
  value: number | null;
  prev_value?: number | null;
  change: number | null;
  change_pct: number | null;
  date?: string | null;
  ntr?: number | null;
  note?: string;
  source?: string;
}

export interface TerminalSummary {
  data_mode: string;
  live_feed_connected: boolean;
  last_data_date: string;
  date_range_start: string;
  date_range_end: string;
  total_sessions: number;
  total_symbols: number;
  total_eq_rows: number;
  anchor_snapshot_date: string | null;
  indices: {
    nifty50: TerminalIndexQuote;
    nifty500_tri: TerminalIndexQuote;
    nifty_bank: TerminalIndexQuote;
  };
  breadth: {
    date: string;
    advancers: number;
    decliners: number;
    unchanged: number;
    evaluated: number;
    ad_ratio: number | null;
    total_volume: number;
    total_turnover_cr: number;
  };
}

export interface WatchlistItem {
  symbol: string;
  security_name: string;
  isin: string;
  series: string;
  industry: string;
  weight_pct: number | null;
  in_anchor_nifty500: boolean;
  in_anchor_nifty50_top_wt: boolean;
  trade_date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  prev_close: number;
  change: number;
  change_pct: number | null;
  volume: number;
  turnover_cr: number;
  trades: number;
}

export interface WatchlistResponse {
  trade_date: string;
  universe: UniverseFilter;
  anchor_snapshot_date: string | null;
  universe_note: string | null;
  total: number;
  limit: number;
  offset: number;
  items: WatchlistItem[];
}

export interface ScreenerResponse {
  trade_date: string;
  anchor_snapshot_date: string | null;
  industries: string[];
  total: number;
  limit: number;
  offset: number;
  items: WatchlistItem[];
}

export interface HistoryBar {
  time: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number | null;
  prev_close?: number | null;
  volume: number | null;
  turnover_cr?: number | null;
  sma20: number | null;
  sma50: number | null;
  sma200: number | null;
  ema20: number | null;
  rsi14: number | null;
  macd: number | null;
  macd_signal: number | null;
  macd_hist: number | null;
  bb_upper: number | null;
  bb_middle: number | null;
  bb_lower: number | null;
}

export interface HistoryResponse {
  symbol: string;
  isin?: string;
  series?: string;
  series_type: "EQUITY_OHLCV" | "INDEX_CLOSE_ONLY";
  timeframe: Timeframe;
  granularity: string;
  granularity_note: string | null;
  source: string;
  price_adjustment?: string;
  total_history_bars: number;
  returned_bars: number;
  first_date?: string;
  last_date?: string;
  indicator_availability: Record<string, boolean>;
  bars: HistoryBar[];
}

export interface InstrumentDetail {
  symbol: string;
  security_name: string;
  isin: string | null;
  series: string;
  industry: string;
  weight_pct?: number | null;
  in_anchor_nifty500?: boolean;
  in_anchor_nifty50_top_wt?: boolean;
  anchor_snapshot_date?: string | null;
  trade_date: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number;
  prev_close: number;
  change: number;
  change_pct: number | null;
  volume: number | null;
  turnover_cr: number | null;
  trades?: number;
  high_52w: number | null;
  low_52w: number | null;
  avg_vol_20d: number | null;
  total_sessions: number;
  first_date: string;
  last_date: string;
  returns: {
    "1M": number | null;
    "3M": number | null;
    "1Y": number | null;
  };
  price_adjustment: string;
  source: string;
}

export type TrackMode = "positional" | "intraday";

export interface DashboardOverview {
  generated_at: string;
  environment: string;
  live_trading_enabled: boolean;
  broker_adapter: string;
  market_overview: {
    feed_status: string;
    benchmarks: Record<string, number | null>;
    breadth: string;
    positional_regime: string;
    intraday_regime: string;
  };
  intelligence_overview: {
    positional_factors_registered: number;
    intraday_factors_registered: number;
    positional_strategies_registered: number;
    pattern_detectors_registered: number;
    top_candidates_status: string;
    warnings: string[];
  };
  portfolio_overview: {
    accounts_count: number;
    total_equity: number;
    cash_balance: number;
    invested_market_value: number;
    realized_pnl: number;
    unrealized_pnl: number;
    open_positions: number;
    execution_mode: string;
  };
  model_overview: {
    registered_models: number;
    approved_models: number;
    rejected_models: number;
    pending_research_models: number;
    auto_approval_enabled: boolean;
  };
  data_overview: {
    datasets_cataloged: number;
    status: string;
  };
  workspace_counts: {
    experiments: number;
    backtests: number;
    audit_events: number;
  };
}

export interface PositionalFactorItem {
  factor_id: string;
  factor_number: number;
  factor_name: string;
  category: string;
  weight: number;
  weight_pct: number;
  formula_summary: string;
  lookback_period: string;
  direction: string;
  is_specialist: boolean;
  calculation_status: string;
  identity_weight_approval: string;
  formula_approval: string;
  gate_type: string | null;
  caveat: string | null;
}

export interface IntradayFactorItem {
  factor_id: string;
  factor_number: number;
  name: string;
  category: string;
  weight: number;
  weight_pct: number;
  formula: string;
  lookback_bars: string;
  direction: string;
  ohlcv_sufficient: boolean;
  availability_status: string;
}

export interface StrategySpecItem {
  strategy_id: string;
  name: string;
  track: string;
  required_features: string[];
  allowed_regimes: string[];
  holding_period_days: number;
  rebalance_frequency: string;
  entry_threshold: number;
  exit_threshold: number;
  explanation_code: string;
  execution_mode: string;
}

export interface PatternMetaItem {
  pattern_id: string;
  name: string;
  applicable_tracks: string[];
  required_inputs: string[];
  detection_method: string;
  limitations: string;
}

export interface PaperAccount {
  account_id: string;
  name: string;
  track: TrackMode;
  currency: string;
  starting_capital: number;
  cash_balance: number;
  realized_pnl: number;
  total_costs: number;
  max_position_weight: number;
  max_order_notional: number;
  max_gross_exposure: number;
  kill_switch_state: string;
  created_at: string;
  updated_at: string;
}

export interface PaperOrder {
  order_id: string;
  account_id: string;
  symbol: string;
  side: "BUY" | "SELL";
  order_type: "MARKET" | "LIMIT";
  quantity: number;
  filled_quantity: number;
  remaining_quantity: number;
  limit_price: number | null;
  avg_fill_price: number | null;
  status: string;
  rejection_reason: string | null;
  strategy_id: string | null;
  created_at: string;
}

export interface PaperFill {
  fill_id: string;
  order_id: string;
  symbol: string;
  side: string;
  quantity: number;
  fill_price: number;
  gross_value: number;
  total_cost: number;
  realized_pnl: number;
  executed_at: string;
}

export interface PaperPosition {
  account_id: string;
  symbol: string;
  quantity: number;
  avg_entry_price: number;
  last_mark_price: number | null;
  market_value: number | null;
  unrealized_pnl: number | null;
  realized_pnl: number;
}

export interface PaperPortfolioSummary {
  account_id: string;
  track: string;
  starting_capital: number;
  cash_balance: number;
  invested_cost_basis: number;
  market_value: number;
  equity: number;
  realized_pnl: number;
  unrealized_pnl: number;
  total_costs: number;
  drawdown_pct: number;
  gross_exposure_pct: number;
  open_positions_count: number;
  pricing_status: string;
  kill_switch_state: string;
  positions: PaperPosition[];
}

export interface SnapshotPoint {
  snapshot_id: string;
  equity: number;
  cash_balance: number;
  market_value: number;
  recorded_at: string;
}

export interface GovernedModel {
  model_id: string;
  track: string;
  model_name: string;
  dataset_version: string;
  feature_version: string;
  target_definition: string;
  state: string;
  audit_history: Array<{
    event_id: string;
    from_state: string | null;
    to_state: string;
    approver: string;
    rationale: string;
    timestamp: string;
  }>;
}
