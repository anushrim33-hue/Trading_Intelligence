import { useEffect, useState } from "react";
import { TerminalShell } from "./components/TerminalShell";
import { FactorLaboratory } from "./pages/FactorLaboratory";
import { MembershipReviewPage } from "./pages/MembershipReviewPage";
import { PaperTradingPage } from "./pages/PaperTradingPage";
import { PredictiveResearchPage } from "./pages/PredictiveResearchPage";
import { ReviewerEnablementPage } from "./pages/ReviewerEnablementPage";
import { ScreenerPage } from "./pages/ScreenerPage";
import { TerminalWorkspacePage } from "./pages/TerminalWorkspacePage";
import {
  DataCenterPage,
  MarketIntelligencePage,
  OverviewPage,
  PatternsPage,
  StrategiesPage,
} from "./pages/WorkspacePages";
import {
  BacktestingPage,
  ExperimentsPage,
  GovernanceDetailPage,
  ReportsPage,
  SettingsPage,
} from "./pages/WorkspaceDetailPages";
import { fetchHealth, fetchOverview } from "./services/api";
import { fetchTerminalSummary } from "./services/terminalApi";
import type { NavSection, TerminalSummary, TrackMode } from "./types/terminal";

export function App() {
  const [activeSection, setActiveSection] = useState<NavSection>("charts");
  const [selectedTrack, setSelectedTrack] = useState<TrackMode>("positional");
  const [selectedSymbol, setSelectedSymbol] = useState<string>("RELIANCE");
  const [backendOnline, setBackendOnline] = useState(false);
  const [warningsCount, setWarningsCount] = useState(0);
  const [summary, setSummary] = useState<TerminalSummary | null>(null);
  const [summaryError, setSummaryError] = useState<string | null>(null);

  useEffect(() => {
    fetchHealth()
      .then(() => {
        setBackendOnline(true);
        return fetchOverview();
      })
      .then((overview) => {
        setWarningsCount(overview.intelligence_overview.warnings.length);
      })
      .catch(() => {
        setBackendOnline(false);
        setWarningsCount(0);
      });

    fetchTerminalSummary()
      .then((res) => {
        setSummary(res);
        setSummaryError(null);
      })
      .catch((err: unknown) => {
        setSummary(null);
        setSummaryError(err instanceof Error ? err.message : "Failed to load market summary.");
      });
  }, []);

  const openSymbolChart = (sym: string) => {
    setSelectedSymbol(sym.toUpperCase());
    setActiveSection("charts");
  };

  const renderPage = () => {
    switch (activeSection) {
      case "charts":
        return (
          <TerminalWorkspacePage
            selectedSymbol={selectedSymbol}
            onSelectSymbol={setSelectedSymbol}
            focusMode="charts"
          />
        );
      case "watchlist":
        return (
          <TerminalWorkspacePage
            selectedSymbol={selectedSymbol}
            onSelectSymbol={setSelectedSymbol}
            focusMode="watchlist"
          />
        );
      case "screener":
        return <ScreenerPage onOpenChart={openSymbolChart} />;
      case "overview":
        return <OverviewPage />;
      case "market":
        return <MarketIntelligencePage />;
      case "positional":
        return <FactorLaboratory selectedTrack="positional" />;
      case "intraday":
        return <FactorLaboratory selectedTrack="intraday" />;
      case "factors":
        return <FactorLaboratory selectedTrack={selectedTrack} />;
      case "strategies":
        return <StrategiesPage />;
      case "patterns":
        return <PatternsPage />;
      case "portfolio":
      case "paper":
        return <PaperTradingPage selectedTrack={selectedTrack} />;
      case "backtesting":
        return <BacktestingPage />;
      case "governance":
        return <GovernanceDetailPage />;
      case "membership-review":
        return <MembershipReviewPage />;
      case "reviewer-enablement":
        return <ReviewerEnablementPage />;
      case "predictive-research":
        return <PredictiveResearchPage />;
      case "datacenter":
        return <DataCenterPage />;
      case "experiments":
        return <ExperimentsPage />;
      case "reports":
        return <ReportsPage />;
      case "settings":
        return <SettingsPage />;
      default:
        return (
          <TerminalWorkspacePage
            selectedSymbol={selectedSymbol}
            onSelectSymbol={setSelectedSymbol}
          />
        );
    }
  };

  return (
    <TerminalShell
      activeSection={activeSection}
      onSelectSection={setActiveSection}
      selectedTrack={selectedTrack}
      onSelectTrack={setSelectedTrack}
      backendOnline={backendOnline}
      warningsCount={warningsCount}
      summary={summary}
      summaryError={summaryError}
      onSelectSymbol={setSelectedSymbol}
    >
      {renderPage()}
    </TerminalShell>
  );
}

export default App;
