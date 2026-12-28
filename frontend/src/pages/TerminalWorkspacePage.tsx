import { useEffect, useState } from "react";
import { Search, ShieldAlert, TrendingDown, TrendingUp } from "lucide-react";
import { TradingChart } from "../components/TradingChart";
import {
  fetchTerminalHistory,
  fetchTerminalInstrument,
  fetchTerminalWatchlist,
  formatNumber,
  formatVolume,
} from "../services/terminalApi";
import type {
  HistoryResponse,
  InstrumentDetail,
  Timeframe,
  UniverseFilter,
  WatchlistItem,
} from "../types/terminal";

interface TerminalWorkspacePageProps {
  selectedSymbol: string;
  onSelectSymbol: (symbol: string) => void;
  focusMode?: "charts" | "watchlist";
}

export function TerminalWorkspacePage({
  selectedSymbol,
  onSelectSymbol,
  focusMode = "charts",
}: TerminalWorkspacePageProps) {
  const [universe, setUniverse] = useState<UniverseFilter>("nifty50");
  const [search, setSearch] = useState("");
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [wlTotal, setWlTotal] = useState(0);
  const [wlNote, setWlNote] = useState<string | null>(null);
  const [wlLoading, setWlLoading] = useState(false);

  const [timeframe, setTimeframe] = useState<Timeframe>("1Y");
  const [history, setHistory] = useState<HistoryResponse | null>(null);
  const [histLoading, setHistLoading] = useState(false);
  const [histError, setHistError] = useState<string | null>(null);

  const [detail, setDetail] = useState<InstrumentDetail | null>(null);

  // Load watchlist whenever universe/search changes
  useEffect(() => {
    let active = true;
    const timer = window.setTimeout(() => {
      setWlLoading(true);
      fetchTerminalWatchlist({
        universe,
        search,
        sort: universe === "all" ? "turnover" : "weight",
        order: "desc",
        limit: universe === "all" ? 150 : 500,
      })
        .then((res) => {
          if (!active) return;
          setWatchlist(res.items);
          setWlTotal(res.total);
          setWlNote(res.universe_note);
        })
        .catch(() => {
          if (!active) return;
          setWatchlist([]);
          setWlTotal(0);
        })
        .finally(() => {
          if (active) setWlLoading(false);
        });
    }, 150);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [universe, search]);

  // Load chart history when symbol or timeframe changes
  useEffect(() => {
    let active = true;
    setHistLoading(true);
    setHistError(null);
    fetchTerminalHistory(selectedSymbol, timeframe)
      .then((res) => {
        if (!active) return;
        setHistory(res);
      })
      .catch((err: unknown) => {
        if (!active) return;
        setHistory(null);
        setHistError(err instanceof Error ? err.message : "Failed to load chart history.");
      })
      .finally(() => {
        if (active) setHistLoading(false);
      });
    return () => {
      active = false;
    };
  }, [selectedSymbol, timeframe]);

  // Load instrument details
  useEffect(() => {
    let active = true;
    fetchTerminalInstrument(selectedSymbol)
      .then((res) => {
        if (active) setDetail(res);
      })
      .catch(() => {
        if (active) setDetail(null);
      });
    return () => {
      active = false;
    };
  }, [selectedSymbol]);

  const isUp = (detail?.change ?? 0) >= 0;
  const range52Pos =
    detail && detail.high_52w && detail.low_52w && detail.high_52w > detail.low_52w
      ? Math.max(
          0,
          Math.min(100, ((detail.close - detail.low_52w) / (detail.high_52w - detail.low_52w)) * 100)
        )
      : null;

  return (
    <div className={`terminal-grid ${focusMode === "watchlist" ? "watchlist-focus" : ""}`}>
      {/* LEFT: Watchlist */}
      <aside className="wl-panel" aria-label="Stock Watchlist">
        <div className="wl-header">
          <div className="wl-tabs">
            {(["nifty50", "nifty500", "all"] as UniverseFilter[]).map((u) => (
              <button
                key={u}
                type="button"
                className={`wl-tab ${universe === u ? "active" : ""}`}
                onClick={() => setUniverse(u)}
              >
                {u === "nifty50" ? "N50*" : u === "nifty500" ? "N500*" : "All EQ"}
              </button>
            ))}
          </div>
          <div className="wl-search">
            <Search size={13} />
            <input
              type="text"
              placeholder="Search symbol or company…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <div className="wl-meta">
            <span>{wlLoading ? "Loading…" : `${watchlist.length} / ${wlTotal} symbols`}</span>
            {wlNote && (
              <span title={wlNote} className="wl-anchor-tag">
                *Anchor {detail?.anchor_snapshot_date || "2022-03-31"}
              </span>
            )}
          </div>
        </div>

        <div className="wl-cols">
          <span>SYMBOL</span>
          <span className="r">LAST</span>
          <span className="r">CHG%</span>
        </div>

        <div className="wl-list">
          {watchlist.map((item) => {
            const up = (item.change_pct ?? 0) >= 0;
            const active = item.symbol === selectedSymbol;
            return (
              <button
                key={item.symbol}
                type="button"
                className={`wl-row ${active ? "active" : ""}`}
                onClick={() => onSelectSymbol(item.symbol)}
                title={`${item.security_name} · Vol ${formatVolume(item.volume)} · ₹${item.turnover_cr} Cr`}
              >
                <div className="wl-sym-col">
                  <span className="wl-sym">{item.symbol}</span>
                  <span className="wl-vol mono">V {formatVolume(item.volume)}</span>
                </div>
                <span className="wl-price mono">{formatNumber(item.close, 2)}</span>
                <span className={`wl-chg mono ${up ? "up" : "down"}`}>
                  {item.change_pct !== null
                    ? `${up ? "+" : ""}${item.change_pct.toFixed(2)}%`
                    : "—"}
                </span>
              </button>
            );
          })}
          {!wlLoading && watchlist.length === 0 && (
            <div className="wl-empty">No matching symbols in archived EQ dataset.</div>
          )}
        </div>
      </aside>

      {/* CENTER: Interactive TradingView Chart */}
      <section className="chart-panel" aria-label="Interactive Price Chart">
        <TradingChart
          symbol={selectedSymbol}
          history={history}
          loading={histLoading}
          error={histError}
          timeframe={timeframe}
          onTimeframeChange={setTimeframe}
        />
      </section>

      {/* RIGHT: Selected Instrument Details */}
      <aside className="detail-panel" aria-label="Instrument Details">
        {detail ? (
          <>
            <div className="det-head">
              <div className="det-sym-row">
                <span className="det-sym">{detail.symbol}</span>
                <span className="det-series">{detail.series}</span>
              </div>
              <div className="det-name">{detail.security_name}</div>
              <div className="det-industry">{detail.industry}</div>

              <div className="det-price-row">
                <span className="det-price mono">
                  {detail.series === "INDEX" ? "" : "₹"}
                  {formatNumber(detail.close, 2)}
                </span>
                <span className={`det-chg mono ${isUp ? "up" : "down"}`}>
                  {isUp ? <TrendingUp size={13} /> : <TrendingDown size={13} />}
                  {isUp ? "+" : ""}
                  {formatNumber(detail.change, 2)} ({isUp ? "+" : ""}
                  {formatNumber(detail.change_pct, 2)}%)
                </span>
              </div>
              <div className="det-date">As of {detail.trade_date} (EOD Archive)</div>
            </div>

            {detail.series !== "INDEX" && (
              <div className="det-section">
                <div className="det-sec-title">SESSION OHLC</div>
                <div className="det-kv-grid">
                  <div>
                    <span className="lbl">OPEN</span>
                    <span className="mono">{formatNumber(detail.open)}</span>
                  </div>
                  <div>
                    <span className="lbl">PREV CLOSE</span>
                    <span className="mono">{formatNumber(detail.prev_close)}</span>
                  </div>
                  <div>
                    <span className="lbl">HIGH</span>
                    <span className="mono up">{formatNumber(detail.high)}</span>
                  </div>
                  <div>
                    <span className="lbl">LOW</span>
                    <span className="mono down">{formatNumber(detail.low)}</span>
                  </div>
                  <div>
                    <span className="lbl">VOLUME</span>
                    <span className="mono">{formatVolume(detail.volume)}</span>
                  </div>
                  <div>
                    <span className="lbl">AVG VOL (20D)</span>
                    <span className="mono">{formatVolume(detail.avg_vol_20d)}</span>
                  </div>
                  <div>
                    <span className="lbl">TURNOVER</span>
                    <span className="mono">₹{formatNumber(detail.turnover_cr, 1)} Cr</span>
                  </div>
                  <div>
                    <span className="lbl">TRADES</span>
                    <span className="mono">{detail.trades?.toLocaleString("en-IN") || "—"}</span>
                  </div>
                </div>
              </div>
            )}

            {detail.high_52w !== null && detail.low_52w !== null && (
              <div className="det-section">
                <div className="det-sec-title">52-WEEK RANGE</div>
                <div className="range-labels mono">
                  <span>{formatNumber(detail.low_52w, 2)}</span>
                  <span>{formatNumber(detail.high_52w, 2)}</span>
                </div>
                <div className="range-track">
                  {range52Pos !== null && (
                    <div className="range-dot" style={{ left: `${range52Pos}%` }} />
                  )}
                </div>
              </div>
            )}

            <div className="det-section">
              <div className="det-sec-title">ARCHIVE RETURNS (UNADJ.)</div>
              <div className="det-returns">
                {(["1M", "3M", "1Y"] as const).map((k) => {
                  const v = detail.returns[k];
                  const pos = (v ?? 0) >= 0;
                  return (
                    <div key={k} className="ret-box">
                      <span className="lbl">{k}</span>
                      <span className={`mono ${v === null ? "" : pos ? "up" : "down"}`}>
                        {v !== null ? `${pos ? "+" : ""}${v.toFixed(2)}%` : "—"}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="det-section">
              <div className="det-sec-title">IDENTIFIER & PROVENANCE</div>
              <div className="det-meta-rows">
                {detail.isin && (
                  <div className="meta-row">
                    <span>ISIN</span>
                    <span className="mono">{detail.isin}</span>
                  </div>
                )}
                <div className="meta-row">
                  <span>History</span>
                  <span className="mono">{detail.total_sessions} sessions</span>
                </div>
                <div className="meta-row">
                  <span>Window</span>
                  <span className="mono">
                    {detail.first_date} → {detail.last_date}
                  </span>
                </div>
                {detail.weight_pct !== undefined && detail.weight_pct !== null && (
                  <div className="meta-row">
                    <span>Anchor Wt</span>
                    <span className="mono">{detail.weight_pct.toFixed(2)}%</span>
                  </div>
                )}
              </div>
            </div>

            <div className="det-disclaimer">
              <ShieldAlert size={13} />
              <span>
                Research &amp; historical EOD archive only. No live feed, no broker execution, no
                investment recommendations.
              </span>
            </div>
          </>
        ) : (
          <div className="wl-empty">Select an instrument to view details.</div>
        )}
      </aside>
    </div>
  );
}
