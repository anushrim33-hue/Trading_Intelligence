import { useEffect, useState } from "react";
import { Filter, LineChart, Search } from "lucide-react";
import { fetchTerminalScreener, formatNumber, formatVolume } from "../services/terminalApi";
import type { ScreenerResponse, UniverseFilter } from "../types/terminal";

interface ScreenerPageProps {
  onOpenChart: (symbol: string) => void;
}

export function ScreenerPage({ onOpenChart }: ScreenerPageProps) {
  const [universe, setUniverse] = useState<UniverseFilter>("nifty500");
  const [search, setSearch] = useState("");
  const [industry, setIndustry] = useState("all");
  const [changeFilter, setChangeFilter] = useState<"all" | "gainers" | "losers">("all");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [minVolume, setMinVolume] = useState("");
  const [sort, setSort] = useState<"turnover" | "volume" | "change_pct" | "close" | "symbol">(
    "turnover"
  );
  const [data, setData] = useState<ScreenerResponse | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let active = true;
    const timer = window.setTimeout(() => {
      setLoading(true);
      fetchTerminalScreener({
        universe,
        search,
        industry,
        change_filter: changeFilter,
        min_price: minPrice,
        max_price: maxPrice,
        min_volume: minVolume,
        sort,
        order: sort === "symbol" ? "asc" : "desc",
        limit: 120,
      })
        .then((res) => {
          if (active) setData(res);
        })
        .catch(() => {
          if (active) setData(null);
        })
        .finally(() => {
          if (active) setLoading(false);
        });
    }, 180);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [universe, search, industry, changeFilter, minPrice, maxPrice, minVolume, sort]);

  return (
    <div className="term-page">
      <div className="term-page-head">
        <div>
          <h1 className="page-title">Stock Screener</h1>
          <p className="page-subtitle">
            Real NSE EQ daily bhavcopy screening · Latest archived session:{" "}
            <strong className="mono">{data?.trade_date ?? "—"}</strong> ·{" "}
            {data?.total ?? 0} matching symbols
          </p>
        </div>
        <span className="badge badge-blue">
          <Filter size={12} /> EOD ARCHIVE ONLY
        </span>
      </div>

      <div className="panel screener-filters">
        <div className="field">
          <label>Universe</label>
          <select
            className="select"
            value={universe}
            onChange={(e) => setUniverse(e.target.value as UniverseFilter)}
          >
            <option value="nifty500">Nifty 500 (Anchor {data?.anchor_snapshot_date ?? "2022-03-31"})</option>
            <option value="nifty50">Nifty 50 Top Wt (Anchor)</option>
            <option value="all">All NSE EQ</option>
          </select>
        </div>
        <div className="field">
          <label>Symbol / Name</label>
          <div style={{ position: "relative", display: "flex", alignItems: "center" }}>
            <Search size={12} style={{ position: "absolute", left: 8, color: "var(--text-dim)" }} />
            <input
              className="input"
              style={{ paddingLeft: 26, width: "100%" }}
              placeholder="e.g. RELIANCE"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>
        <div className="field">
          <label>Industry</label>
          <select
            className="select"
            value={industry}
            onChange={(e) => setIndustry(e.target.value)}
          >
            <option value="all">All Industries</option>
            {(data?.industries ?? []).map((ind) => (
              <option key={ind} value={ind}>
                {ind}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Move</label>
          <select
            className="select"
            value={changeFilter}
            onChange={(e) => setChangeFilter(e.target.value as "all" | "gainers" | "losers")}
          >
            <option value="all">All</option>
            <option value="gainers">Gainers Only</option>
            <option value="losers">Losers Only</option>
          </select>
        </div>
        <div className="field">
          <label>Min Price (₹)</label>
          <input
            className="input"
            type="number"
            placeholder="0"
            value={minPrice}
            onChange={(e) => setMinPrice(e.target.value)}
          />
        </div>
        <div className="field">
          <label>Max Price (₹)</label>
          <input
            className="input"
            type="number"
            placeholder="Any"
            value={maxPrice}
            onChange={(e) => setMaxPrice(e.target.value)}
          />
        </div>
        <div className="field">
          <label>Min Volume</label>
          <input
            className="input"
            type="number"
            placeholder="0"
            value={minVolume}
            onChange={(e) => setMinVolume(e.target.value)}
          />
        </div>
        <div className="field">
          <label>Sort By</label>
          <select
            className="select"
            value={sort}
            onChange={(e) =>
              setSort(e.target.value as "turnover" | "volume" | "change_pct" | "close" | "symbol")
            }
          >
            <option value="turnover">Turnover (Cr)</option>
            <option value="volume">Volume</option>
            <option value="change_pct">Daily % Chg</option>
            <option value="close">Close Price</option>
            <option value="symbol">Symbol</option>
          </select>
        </div>
      </div>

      <div className="panel" style={{ padding: 0, overflow: "hidden" }}>
        <div className="table-wrap">
          <table className="dense-table">
            <thead>
              <tr>
                <th>Symbol</th>
                <th>Company</th>
                <th>Industry</th>
                <th style={{ textAlign: "right" }}>Close (₹)</th>
                <th style={{ textAlign: "right" }}>Chg%</th>
                <th style={{ textAlign: "right" }}>Open</th>
                <th style={{ textAlign: "right" }}>High</th>
                <th style={{ textAlign: "right" }}>Low</th>
                <th style={{ textAlign: "right" }}>Volume</th>
                <th style={{ textAlign: "right" }}>Turnover (Cr)</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {(data?.items ?? []).map((row) => {
                const up = (row.change_pct ?? 0) >= 0;
                return (
                  <tr
                    key={row.symbol}
                    style={{ cursor: "pointer" }}
                    onClick={() => onOpenChart(row.symbol)}
                  >
                    <td className="mono" style={{ fontWeight: 600 }}>
                      {row.symbol}
                    </td>
                    <td className="muted" style={{ maxWidth: 220, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {row.security_name}
                    </td>
                    <td className="muted">{row.industry}</td>
                    <td className="mono" style={{ textAlign: "right" }}>
                      {formatNumber(row.close)}
                    </td>
                    <td
                      className={`mono ${up ? "text-green" : "text-red"}`}
                      style={{ textAlign: "right", fontWeight: 600 }}
                    >
                      {row.change_pct !== null
                        ? `${up ? "+" : ""}${row.change_pct.toFixed(2)}%`
                        : "—"}
                    </td>
                    <td className="mono muted" style={{ textAlign: "right" }}>
                      {formatNumber(row.open)}
                    </td>
                    <td className="mono muted" style={{ textAlign: "right" }}>
                      {formatNumber(row.high)}
                    </td>
                    <td className="mono muted" style={{ textAlign: "right" }}>
                      {formatNumber(row.low)}
                    </td>
                    <td className="mono" style={{ textAlign: "right" }}>
                      {formatVolume(row.volume)}
                    </td>
                    <td className="mono" style={{ textAlign: "right" }}>
                      {formatNumber(row.turnover_cr, 1)}
                    </td>
                    <td style={{ textAlign: "right" }}>
                      <button
                        type="button"
                        className="btn btn-sm"
                        onClick={(e) => {
                          e.stopPropagation();
                          onOpenChart(row.symbol);
                        }}
                      >
                        <LineChart size={12} /> Chart
                      </button>
                    </td>
                  </tr>
                );
              })}
              {!loading && (!data || data.items.length === 0) && (
                <tr>
                  <td colSpan={11} style={{ textAlign: "center", padding: 24, color: "var(--text-dim)" }}>
                    No symbols match the current filter criteria.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
