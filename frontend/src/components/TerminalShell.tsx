import { useEffect, useRef, useState, type ReactNode } from "react";
import {
  Activity,
  BarChart3,
  BookOpen,
  Briefcase,
  ChevronDown,
  Database,
  FileText,
  Filter,
  FlaskConical,
  Globe,
  List,
  Radar,
  Settings,
  ShieldCheck,
  Sparkles,
  Wifi,
  WifiOff,
} from "lucide-react";
import { MarketStrip } from "./MarketStrip";
import type { NavSection, TerminalSummary, TrackMode } from "../types/terminal";

interface TerminalShellProps {
  activeSection: NavSection;
  onSelectSection: (section: NavSection) => void;
  selectedTrack: TrackMode;
  onSelectTrack: (track: TrackMode) => void;
  backendOnline: boolean;
  warningsCount: number;
  summary: TerminalSummary | null;
  summaryError: string | null;
  onSelectSymbol: (symbol: string) => void;
  children: ReactNode;
}

const RESEARCH_ITEMS: Array<{ id: NavSection; label: string; desc: string; icon: typeof ShieldCheck }> = [
  { id: "reviewer-enablement", label: "Reviewer Enablement (Practice)", desc: "Lessons, evidence guide & 5 isolated practice cases", icon: BookOpen },
  { id: "predictive-research", label: "Predictive Research (Phase 11.9)", desc: "Datasets, features, targets, walk-forward & blockers", icon: Activity },
  { id: "membership-review", label: "Membership Review & AI Check", desc: "1,125 Nifty 500 events · human + AI evidence", icon: ShieldCheck },
  { id: "factors", label: "Factor Laboratory", desc: "Positional F01–F50 & Intraday I01–I50", icon: FlaskConical },
  { id: "strategies", label: "Strategy Center", desc: "Track A & B strategy specs", icon: Radar },
  { id: "patterns", label: "Pattern Intelligence", desc: "Market regimes & detectors", icon: Sparkles },
  { id: "backtesting", label: "Backtesting", desc: "Research simulation workspace", icon: BarChart3 },
  { id: "datacenter", label: "Data Center", desc: "Catalog & archive status", icon: Database },
  { id: "governance", label: "Model Governance", desc: "Approval gates & audit log", icon: BookOpen },
  { id: "reports", label: "Reports & Experiments", desc: "Research artifacts & runs", icon: FileText },
];

export function TerminalShell({
  activeSection,
  onSelectSection,
  backendOnline,
  warningsCount,
  summary,
  summaryError,
  onSelectSymbol,
  children,
}: TerminalShellProps) {
  const [researchOpen, setResearchOpen] = useState(false);
  const dropRef = useRef<HTMLDivElement | null>(null);

  const isResearchActive = RESEARCH_ITEMS.some((i) => i.id === activeSection) ||
    activeSection === "positional" ||
    activeSection === "intraday" ||
    activeSection === "experiments";

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (dropRef.current && !dropRef.current.contains(e.target as Node)) {
        setResearchOpen(false);
      }
    };
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, []);

  return (
    <div className="term-app">
      {/* TOP NAVIGATION BAR */}
      <header className="term-topbar">
        <div className="term-brand" onClick={() => onSelectSection("charts")} role="button" tabIndex={0}>
          <div className="term-logo">TI</div>
          <div>
            <div className="term-brand-name">Trading Intelligence</div>
            <div className="term-brand-sub">Equity Research Terminal</div>
          </div>
        </div>

        <nav className="term-nav" aria-label="Primary Terminal Navigation">
          <button
            type="button"
            className={`term-nav-btn ${activeSection === "overview" || activeSection === "market" ? "active" : ""}`}
            onClick={() => onSelectSection("overview")}
          >
            <Globe size={14} /> Market Overview
          </button>
          <button
            type="button"
            className={`term-nav-btn ${activeSection === "charts" ? "active" : ""}`}
            onClick={() => onSelectSection("charts")}
          >
            <BarChart3 size={14} /> Charts
          </button>
          <button
            type="button"
            className={`term-nav-btn ${activeSection === "screener" ? "active" : ""}`}
            onClick={() => onSelectSection("screener")}
          >
            <Filter size={14} /> Stock Screener
          </button>
          <button
            type="button"
            className={`term-nav-btn ${activeSection === "watchlist" ? "active" : ""}`}
            onClick={() => onSelectSection("watchlist")}
          >
            <List size={14} /> Watchlist
          </button>

          <div className="term-dropdown-wrap" ref={dropRef}>
            <button
              type="button"
              className={`term-nav-btn ${isResearchActive ? "active" : ""}`}
              onClick={() => setResearchOpen((o) => !o)}
            >
              <FlaskConical size={14} /> Research Intelligence <ChevronDown size={13} />
            </button>
            {researchOpen && (
              <div className="term-dropdown">
                {RESEARCH_ITEMS.map((item) => {
                  const Icon = item.icon;
                  return (
                    <button
                      key={item.id}
                      type="button"
                      className={`term-dd-item ${activeSection === item.id ? "active" : ""}`}
                      onClick={() => {
                        onSelectSection(item.id);
                        setResearchOpen(false);
                      }}
                    >
                      <Icon size={14} className="dd-icon" />
                      <div>
                        <div className="dd-title">{item.label}</div>
                        <div className="dd-desc">{item.desc}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          <button
            type="button"
            className={`term-nav-btn ${activeSection === "paper" || activeSection === "portfolio" ? "active" : ""}`}
            onClick={() => onSelectSection("paper")}
          >
            <Briefcase size={14} /> Paper Portfolio
          </button>
        </nav>

        <div className="term-status-group">
          <span className="status-pill pill-amber" title="Research and paper trading only; no live broker connected">
            PAPER ONLY
          </span>
          <span className={`status-pill ${backendOnline ? "pill-green" : "pill-red"}`}>
            {backendOnline ? <Wifi size={11} /> : <WifiOff size={11} />}
            {backendOnline ? "API ONLINE" : "API OFFLINE"}
          </span>
          {warningsCount > 0 && (
            <span className="status-pill pill-slate" title="System research notices">
              <Activity size={11} /> {warningsCount}
            </span>
          )}
          <button
            type="button"
            className={`term-icon-btn ${activeSection === "settings" ? "active" : ""}`}
            onClick={() => onSelectSection("settings")}
            title="System Settings & Status"
          >
            <Settings size={15} />
          </button>
        </div>
      </header>

      {/* PERSISTENT MARKET SUMMARY STRIP */}
      <MarketStrip
        summary={summary}
        error={summaryError}
        onSelectSymbol={(sym) => {
          onSelectSymbol(sym);
          onSelectSection("charts");
        }}
      />

      {/* MAIN CONTENT */}
      <main className={activeSection === "charts" || activeSection === "watchlist" ? "term-main-full" : "term-main-padded"}>
        {children}
      </main>
    </div>
  );
}
