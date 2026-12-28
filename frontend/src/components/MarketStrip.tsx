import type { TerminalSummary } from "../types/terminal";
import { formatNumber } from "../services/terminalApi";

interface MarketStripProps {
  summary: TerminalSummary | null;
  error: string | null;
  onSelectSymbol: (symbol: string) => void;
}

export function MarketStrip({ summary, error, onSelectSymbol }: MarketStripProps) {
  if (error) {
    return (
      <div className="market-strip">
        <span className="strip-muted">Market archive unavailable: {error}</span>
      </div>
    );
  }
  if (!summary) {
    return (
      <div className="market-strip">
        <span className="strip-muted">Loading archived market summary…</span>
      </div>
    );
  }

  const n500 = summary.indices.nifty500_tri;
  const n500Up = (n500.change ?? 0) >= 0;
  const b = summary.breadth;
  const totalBreadth = Math.max(b.advancers + b.decliners + b.unchanged, 1);
  const advPct = (b.advancers / totalBreadth) * 100;
  const decPct = (b.decliners / totalBreadth) * 100;

  return (
    <div className="market-strip" role="region" aria-label="Market Summary Strip">
      <div className="strip-cell" title={summary.indices.nifty50.note || "No local archive"}>
        <span className="strip-label">NIFTY 50</span>
        <span className="strip-val strip-unavail">N/A</span>
        <span className="strip-tag">NO ARCHIVE</span>
      </div>

      <button
        type="button"
        className="strip-cell strip-cell-btn"
        onClick={() => onSelectSymbol("NIFTY500_TRI")}
        title="Click to plot official Nifty 500 Total Returns Index"
      >
        <span className="strip-label">NIFTY 500 TRI</span>
        <span className="strip-val mono">{formatNumber(n500.value, 2)}</span>
        {n500.change !== null && n500.change_pct !== null ? (
          <span className={`strip-chg mono ${n500Up ? "up" : "down"}`}>
            {n500Up ? "+" : ""}
            {formatNumber(n500.change, 2)} ({n500Up ? "+" : ""}
            {formatNumber(n500.change_pct, 2)}%)
          </span>
        ) : (
          <span className="strip-tag">N/A</span>
        )}
      </button>

      <div className="strip-cell" title={summary.indices.nifty_bank.note || "No local archive"}>
        <span className="strip-label">NIFTY BANK</span>
        <span className="strip-val strip-unavail">N/A</span>
        <span className="strip-tag">NO ARCHIVE</span>
      </div>

      <div className="strip-divider" />

      <div className="strip-cell">
        <span className="strip-label">BREADTH (EQ)</span>
        <span className="strip-val mono">{b.ad_ratio !== null ? `${b.ad_ratio.toFixed(2)}x` : "—"}</span>
        <div className="breadth-bar" aria-label={`Advancers ${b.advancers}, Decliners ${b.decliners}`}>
          <div className="breadth-adv" style={{ width: `${advPct}%` }} />
          <div className="breadth-dec" style={{ width: `${decPct}%` }} />
        </div>
      </div>

      <div className="strip-cell">
        <span className="strip-label">ADV / DEC</span>
        <span className="strip-val mono up">{b.advancers}</span>
        <span className="strip-sep">/</span>
        <span className="strip-val mono down">{b.decliners}</span>
        <span className="strip-tag">{b.unchanged} unch</span>
      </div>

      <div className="strip-cell">
        <span className="strip-label">TURNOVER</span>
        <span className="strip-val mono">₹{formatNumber(b.total_turnover_cr, 0)} Cr</span>
      </div>

      <div className="strip-spacer" />

      <div className="strip-cell strip-right">
        <span className="strip-label">LAST DATA</span>
        <span className="strip-val mono">{summary.last_data_date}</span>
        <span className="strip-badge-eod">EOD ARCHIVE · {summary.total_sessions} SESSIONS</span>
      </div>
    </div>
  );
}
