export interface TrackSummary {
  id: "positional" | "intraday";
  name: string;
  universe: string;
  horizons: string[];
  data_frequency: string;
  architecture_style: string;
  status: "scaffolded_not_implemented";
}

export interface HealthResponse {
  status: "ok";
  service: string;
  version: string;
  environment: string;
  phase: string;
  timestamp: string;
  live_trading_enabled: boolean;
  broker_adapter: string;
  tracks: TrackSummary[];
}
