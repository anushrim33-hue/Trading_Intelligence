import { buildApiUrl } from "../config/env";
import type { HealthResponse } from "../types/system";
import type {
  DashboardOverview,
  GovernedModel,
  IntradayFactorItem,
  PaperAccount,
  PaperFill,
  PaperOrder,
  PaperPortfolioSummary,
  PatternMetaItem,
  PositionalFactorItem,
  SnapshotPoint,
  StrategySpecItem,
} from "../types/terminal";

async function apiJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(buildApiUrl(path), {
    ...init,
    headers: {
      Accept: "application/json",
      ...(init?.body ? { "Content-Type": "application/json" } : {}),
      ...(init?.headers ?? {}),
    },
  });
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) {
    throw new Error(data?.detail || `HTTP ${response.status}`);
  }
  return data as T;
}

export const fetchHealth = (signal?: AbortSignal) =>
  apiJson<HealthResponse>("/health", { signal });

export const fetchOverview = () =>
  apiJson<DashboardOverview>("/dashboard/overview");

export const fetchMarketOverview = () =>
  apiJson<{
    feed_status: string;
    session_status: string;
    exchange_timezone: string;
    indices: Array<{ symbol: string; value: number | null; change_pct: number | null; status: string }>;
  }>("/market/overview");

export const fetchPositionalFactors = () =>
  apiJson<{
    track: string;
    total_factors: number;
    category_weights: Record<string, number>;
    factors: PositionalFactorItem[];
  }>("/factors/positional");

export const fetchIntradayFactors = () =>
  apiJson<{
    track: string;
    total_factors: number;
    category_weights: Record<string, number>;
    factors: IntradayFactorItem[];
  }>("/factors/intraday");

export const fetchStrategies = () =>
  apiJson<{
    positional: StrategySpecItem[];
    intraday: { status: string; supported_horizons: string[]; note: string };
  }>("/strategies");

export const fetchPatterns = () =>
  apiJson<{
    total_patterns: number;
    regimes: string[];
    patterns: PatternMetaItem[];
    live_detection_status: string;
  }>("/patterns");

export const fetchPaperAccounts = () =>
  apiJson<{ execution_mode: string; broker_connected: boolean; accounts: PaperAccount[] }>(
    "/paper-trading/accounts"
  );

export const createPaperAccount = (payload: {
  name: string;
  track: "positional" | "intraday";
  starting_capital: number;
}) =>
  apiJson<{ account: PaperAccount }>("/paper-trading/accounts", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const fetchPaperPortfolio = (accountId: string) =>
  apiJson<{ portfolio: PaperPortfolioSummary }>(`/paper-trading/accounts/${accountId}/portfolio`);

export const fetchPaperOrders = (accountId?: string) =>
  apiJson<{ orders: PaperOrder[] }>(
    accountId ? `/paper-trading/orders?account_id=${encodeURIComponent(accountId)}` : "/paper-trading/orders"
  );

export const submitPaperOrder = (payload: {
  account_id: string;
  symbol: string;
  side: "BUY" | "SELL";
  order_type: "MARKET" | "LIMIT";
  quantity: number;
  limit_price?: number;
  reference_price?: number;
  strategy_id?: string;
}) =>
  apiJson<{ order: PaperOrder }>("/paper-trading/orders", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const fillPaperOrder = (orderId: string, fill_quantity: number, fill_price: number) =>
  apiJson<{ fill: PaperFill }>(`/paper-trading/orders/${orderId}/fill`, {
    method: "POST",
    body: JSON.stringify({ fill_quantity, fill_price }),
  });

export const cancelPaperOrder = (orderId: string) =>
  apiJson<{ order: PaperOrder }>(`/paper-trading/orders/${orderId}/cancel`, {
    method: "POST",
  });

export const toggleKillSwitch = (accountId: string, target_state: "ACTIVE" | "HALTED", reason: string) =>
  apiJson<{ account: PaperAccount }>(`/paper-trading/accounts/${accountId}/kill-switch`, {
    method: "POST",
    body: JSON.stringify({ target_state, reason }),
  });

export const fetchPaperFills = (accountId?: string) =>
  apiJson<{ fills: PaperFill[] }>(
    accountId ? `/paper-trading/fills?account_id=${encodeURIComponent(accountId)}` : "/paper-trading/fills"
  );

export const fetchPaperSnapshots = (accountId: string) =>
  apiJson<{ snapshots: SnapshotPoint[] }>(`/paper-trading/accounts/${accountId}/snapshots`);

export const fetchGovernanceModels = () =>
  apiJson<{
    auto_approval_enabled: boolean;
    total_models: number;
    models: GovernedModel[];
    persisted_decisions: Array<{
      decision_id: string;
      model_id: string;
      from_state: string | null;
      to_state: string;
      approver: string;
      rationale: string;
      created_at: string;
    }>;
  }>("/governance/models");

export const registerGovernedModel = (payload: {
  model_id: string;
  track: "positional" | "intraday";
  model_name: string;
  dataset_version: string;
  feature_version: string;
  target_definition: string;
  training_period: string;
  validation_period: string;
}) =>
  apiJson<{ model: GovernedModel }>("/governance/models", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const fetchDataCatalog = () =>
  apiJson<{ status: string; total_datasets: number; datasets: Array<Record<string, unknown>>; storage_layers: Record<string, string> }>(
    "/data-center/catalog"
  );

export const fetchExperiments = () =>
  apiJson<{ experiments: Array<Record<string, unknown>> }>("/experiments");

export const fetchBacktests = () =>
  apiJson<{ runs: Array<Record<string, unknown>> }>("/backtests");

export const fetchSettings = () =>
  apiJson<{ safety_invariants: Record<string, unknown>; preferences: Record<string, string> }>("/settings");

export const fetchReportsSummary = () =>
  apiJson<Record<string, unknown>>("/reports/summary");
