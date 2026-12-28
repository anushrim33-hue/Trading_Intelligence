import { buildApiUrl } from "../config/env";
import type {
  HistoryResponse,
  InstrumentDetail,
  ScreenerResponse,
  TerminalSummary,
  Timeframe,
  UniverseFilter,
  WatchlistResponse,
} from "../types/terminal";

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(buildApiUrl(path), {
    headers: { Accept: "application/json" },
  });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      if (body && typeof body.detail === "string") {
        detail = body.detail;
      }
    } catch {
      // ignore non-json error bodies
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export function fetchTerminalSummary(): Promise<TerminalSummary> {
  return getJson<TerminalSummary>("/terminal/summary");
}

export function fetchTerminalWatchlist(params: {
  universe: UniverseFilter;
  search?: string;
  sort?: "turnover" | "volume" | "change_pct" | "symbol" | "weight";
  order?: "asc" | "desc";
  limit?: number;
  offset?: number;
}): Promise<WatchlistResponse> {
  const qs = new URLSearchParams();
  qs.set("universe", params.universe);
  if (params.search?.trim()) qs.set("search", params.search.trim());
  if (params.sort) qs.set("sort", params.sort);
  if (params.order) qs.set("order", params.order);
  qs.set("limit", String(params.limit ?? 150));
  qs.set("offset", String(params.offset ?? 0));
  return getJson<WatchlistResponse>(`/terminal/watchlist?${qs.toString()}`);
}

export function fetchTerminalScreener(params: {
  universe: UniverseFilter;
  search?: string;
  industry?: string;
  change_filter?: "all" | "gainers" | "losers";
  min_price?: string;
  max_price?: string;
  min_volume?: string;
  sort?: "turnover" | "volume" | "change_pct" | "close" | "symbol";
  order?: "asc" | "desc";
  limit?: number;
  offset?: number;
}): Promise<ScreenerResponse> {
  const qs = new URLSearchParams();
  qs.set("universe", params.universe);
  if (params.search?.trim()) qs.set("search", params.search.trim());
  if (params.industry && params.industry !== "all") qs.set("industry", params.industry);
  if (params.change_filter) qs.set("change_filter", params.change_filter);
  if (params.min_price?.trim()) qs.set("min_price", params.min_price.trim());
  if (params.max_price?.trim()) qs.set("max_price", params.max_price.trim());
  if (params.min_volume?.trim()) qs.set("min_volume", params.min_volume.trim());
  if (params.sort) qs.set("sort", params.sort);
  if (params.order) qs.set("order", params.order);
  qs.set("limit", String(params.limit ?? 100));
  qs.set("offset", String(params.offset ?? 0));
  return getJson<ScreenerResponse>(`/terminal/screener?${qs.toString()}`);
}

export function fetchTerminalHistory(
  symbol: string,
  timeframe: Timeframe
): Promise<HistoryResponse> {
  return getJson<HistoryResponse>(
    `/terminal/history/${encodeURIComponent(symbol.toUpperCase())}?timeframe=${timeframe}`
  );
}

export function fetchTerminalInstrument(symbol: string): Promise<InstrumentDetail> {
  return getJson<InstrumentDetail>(
    `/terminal/instrument/${encodeURIComponent(symbol.toUpperCase())}`
  );
}

export function formatNumber(val: number | null | undefined, digits = 2): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "—";
  return val.toLocaleString("en-IN", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function formatVolume(val: number | null | undefined): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "—";
  if (val >= 1e7) return `${(val / 1e7).toFixed(2)}Cr`;
  if (val >= 1e5) return `${(val / 1e5).toFixed(2)}L`;
  if (val >= 1e3) return `${(val / 1e3).toFixed(1)}K`;
  return String(Math.round(val));
}
