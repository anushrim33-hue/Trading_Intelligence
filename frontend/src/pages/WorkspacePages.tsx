import { useEffect, useState } from "react";
import { AlertTriangle } from "lucide-react";
import { buildApiUrl } from "../config/env";
import {
  fetchBacktests,
  fetchDataCatalog,
  fetchExperiments,
  fetchGovernanceModels,
  fetchMarketOverview,
  fetchOverview,
  fetchPatterns,
  fetchReportsSummary,
  fetchSettings,
  fetchStrategies,
} from "../services/api";
import type {
  DashboardOverview,
  GovernedModel,
  PatternMetaItem,
  StrategySpecItem,
} from "../types/terminal";

const UNAVAILABLE = "DATA UNAVAILABLE / NOT CONNECTED";

export function OverviewPage() {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [dq, setDq] = useState<{
    bhavcopy_sessions: number;
    date_range: string;
    source_sha256_verified: string;
    membership_review: { total: number; pending: number; approved: number; missing_on_disk: number };
    corporate_actions: { observed_isins: number; not_yet_investigated: number; unresolved_isin_transitions: number; archived_primary_pdfs: number };
    eligibility: { exploratory_terminal: { status: string }; ml_training: { status: string; blockers: string[] } };
    dataset_fingerprint: string;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchOverview()
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load overview."));
    fetch(buildApiUrl("/remediation/data-quality-summary"))
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setDq(d))
      .catch(() => setDq(null));
  }, []);

  if (error) return <div className="banner-err">{error}</div>;
  if (!data) return <div className="empty-state">Loading dashboard overview...</div>;

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Overview Dashboard</h1>
          <p className="page-subtitle">
            Unified research workspace — Track A (Positional) &amp; Track B (Intraday) strictly isolated
          </p>
        </div>
        <span className="badge badge-blue">{data.environment.toUpperCase()}</span>
      </div>

      <div className="banner-warn">
        <AlertTriangle size={15} />
        <span>
          Market data feed is <strong>{data.market_overview.feed_status}</strong>. No live prices or synthetic predictions are fabricated.
        </span>
      </div>

      <div className="grid-4">
        <div className="panel">
          <div className="kpi-label">Registered Factors</div>
          <div className="kpi-value mono">
            {data.intelligence_overview.positional_factors_registered} + {data.intelligence_overview.intraday_factors_registered}
          </div>
          <div className="kpi-foot">Track A (F01–F50) · Track B (I01–I50)</div>
        </div>
        <div className="panel">
          <div className="kpi-label">Strategies &amp; Patterns</div>
          <div className="kpi-value mono">
            {data.intelligence_overview.positional_strategies_registered} / {data.intelligence_overview.pattern_detectors_registered}
          </div>
          <div className="kpi-foot">Positional strategies / Pattern detectors</div>
        </div>
        <div className="panel">
          <div className="kpi-label">Paper Portfolio Equity</div>
          <div className="kpi-value mono">₹{data.portfolio_overview.total_equity.toLocaleString("en-IN")}</div>
          <div className="kpi-foot">
            {data.portfolio_overview.accounts_count} accounts · {data.portfolio_overview.open_positions} open positions
          </div>
        </div>
        <div className="panel">
          <div className="kpi-label">Governed Models</div>
          <div className="kpi-value mono">
            {data.model_overview.approved_models} / {data.model_overview.registered_models}
          </div>
          <div className="kpi-foot">Approved / Total (auto-approval disabled)</div>
        </div>
      </div>

      {dq && (
        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">Historical Data Quality &amp; Research Eligibility (Phase 11.8.19)</h2>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              <span className="badge badge-amber">TERMINAL: {dq.eligibility.exploratory_terminal.status}</span>
              <span className="badge badge-red">ML TRAINING: {dq.eligibility.ml_training.status}</span>
            </div>
          </div>
          <div className="grid-4">
            <div>
              <div className="kpi-label">NSE Archive Coverage</div>
              <div className="kpi-value mono">{dq.bhavcopy_sessions}</div>
              <div className="kpi-foot">{dq.date_range}</div>
            </div>
            <div>
              <div className="kpi-label">Source SHA-256 Verified</div>
              <div className="kpi-value mono">{dq.source_sha256_verified}</div>
              <div className="kpi-foot">Missing on disk: {dq.membership_review.missing_on_disk}</div>
            </div>
            <div>
              <div className="kpi-label">Membership Review</div>
              <div className="kpi-value mono">{dq.membership_review.pending} pending</div>
              <div className="kpi-foot">Approved: {dq.membership_review.approved} / {dq.membership_review.total}</div>
            </div>
            <div>
              <div className="kpi-label">Corporate Actions</div>
              <div className="kpi-value mono">{dq.corporate_actions.unresolved_isin_transitions} pairs</div>
              <div className="kpi-foot">
                {dq.corporate_actions.not_yet_investigated} / {dq.corporate_actions.observed_isins} ISINs uninvestigated · {dq.corporate_actions.archived_primary_pdfs} PDF
              </div>
            </div>
          </div>
          <div className="kpi-foot mono" style={{ marginTop: 10 }}>
            Dataset Fingerprint: {dq.dataset_fingerprint}
          </div>
        </div>
      )}

      <div className="grid-2">
        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">Market Overview</h2>
            <span className="badge badge-red">{UNAVAILABLE}</span>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Benchmark</th>
                  <th>Level</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(data.market_overview.benchmarks).map(([k, v]) => (
                  <tr key={k}>
                    <td className="mono">{k}</td>
                    <td className="mono">{v ?? "—"}</td>
                    <td>
                      <span className="badge badge-amber">{UNAVAILABLE}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">System Notices &amp; Warnings</h2>
            <span className="badge badge-amber">{data.intelligence_overview.warnings.length}</span>
          </div>
          <ul style={{ margin: 0, paddingLeft: 18, color: "#cbd5e1", fontSize: 12.5, lineHeight: 1.7 }}>
            {data.intelligence_overview.warnings.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
          <div style={{ marginTop: 14, display: "flex", gap: 8, flexWrap: "wrap" }}>
            <span className="badge badge-green">Live Trading: {String(data.live_trading_enabled)}</span>
            <span className="badge badge-purple">Broker: {data.broker_adapter}</span>
            <span className="badge badge-blue">Datasets: {data.data_overview.datasets_cataloged}</span>
            <span className="badge badge-blue">Experiments: {data.workspace_counts.experiments}</span>
          </div>
        </div>
      </div>
    </>
  );
}

export function MarketIntelligencePage() {
  const [indices, setIndices] = useState<Array<{ symbol: string; value: number | null; status: string }>>([]);
  useEffect(() => {
    fetchMarketOverview().then((r) => setIndices(r.indices)).catch(() => {});
  }, []);
  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Market Intelligence</h1>
          <p className="page-subtitle">Benchmarks, breadth, volatility, and session status (Asia/Kolkata)</p>
        </div>
        <span className="badge badge-red">{UNAVAILABLE}</span>
      </div>
      <div className="panel">
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Index</th><th>Value</th><th>Status</th></tr>
            </thead>
            <tbody>
              {indices.map((idx) => (
                <tr key={idx.symbol}>
                  <td className="mono">{idx.symbol}</td>
                  <td>—</td>
                  <td><span className="badge badge-amber">{idx.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

export function StrategiesPage() {
  const [items, setItems] = useState<StrategySpecItem[]>([]);
  const [intraNote, setIntraNote] = useState("");
  useEffect(() => {
    fetchStrategies().then((r) => {
      setItems(r.positional);
      setIntraNote(r.intraday.note);
    }).catch(() => {});
  }, []);
  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Strategy Center</h1>
          <p className="page-subtitle">7 approved positional strategy specifications (paper/research only)</p>
        </div>
      </div>
      <div className="panel">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th><th>Strategy</th><th>Features</th><th>Holding</th><th>Rebalance</th><th>Allowed Regimes</th>
              </tr>
            </thead>
            <tbody>
              {items.map((s) => (
                <tr key={s.strategy_id}>
                  <td className="mono">{s.strategy_id}</td>
                  <td>{s.name}</td>
                  <td className="mono">{s.required_features.join(", ")}</td>
                  <td className="mono">{s.holding_period_days}d</td>
                  <td>{s.rebalance_frequency}</td>
                  <td>{s.allowed_regimes.join(", ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <div className="banner-warn">{intraNote || "Intraday strategies require real intraday data feed."}</div>
    </>
  );
}

export function PatternsPage() {
  const [patterns, setPatterns] = useState<PatternMetaItem[]>([]);
  const [regimes, setRegimes] = useState<string[]>([]);
  useEffect(() => {
    fetchPatterns().then((r) => {
      setPatterns(r.patterns);
      setRegimes(r.regimes);
    }).catch(() => {});
  }, []);
  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Pattern Intelligence</h1>
          <p className="page-subtitle">8 registered pattern detectors and market regime taxonomy</p>
        </div>
        <span className="badge badge-amber">Live detection: {UNAVAILABLE}</span>
      </div>
      <div className="panel">
        <div className="panel-header"><h2 className="panel-title">Supported Market Regimes</h2></div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          {regimes.map((r) => <span key={r} className="badge badge-purple">{r}</span>)}
        </div>
      </div>
      <div className="panel">
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>ID</th><th>Name</th><th>Method</th><th>Inputs</th><th>Limitations</th></tr>
            </thead>
            <tbody>
              {patterns.map((p) => (
                <tr key={p.pattern_id}>
                  <td className="mono">{p.pattern_id}</td>
                  <td>{p.name}</td>
                  <td className="mono">{p.detection_method}</td>
                  <td>{p.required_inputs.join(", ")}</td>
                  <td className="muted">{p.limitations}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

export function GovernancePage() {
  const [models, setModels] = useState<GovernedModel[]>([]);
  const [autoApproved, setAutoApproved] = useState(false);
  useEffect(() => {
    fetchGovernanceModels().then((r) => {
      setModels(r.models);
      setAutoApproved(r.auto_approval_enabled);
    }).catch(() => {});
  }, []);
  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Model Governance</h1>
          <p className="page-subtitle">Manual human approval strictly enforced — no automatic promotion</p>
        </div>
        <span className="badge badge-green">Auto-Approval: {String(autoApproved)}</span>
      </div>
      <div className="panel">
        {models.length === 0 ? (
          <div className="empty-state">No governed models registered in this session yet. Use POST /api/v1/governance/models.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Model ID</th><th>Track</th><th>Name</th><th>Dataset</th><th>State</th></tr>
              </thead>
              <tbody>
                {models.map((m) => (
                  <tr key={m.model_id}>
                    <td className="mono">{m.model_id}</td>
                    <td>{m.track}</td>
                    <td>{m.model_name}</td>
                    <td className="mono">{m.dataset_version}</td>
                    <td><span className="badge badge-blue">{m.state}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}

export function DataCenterPage() {
  const [status, setStatus] = useState(UNAVAILABLE);
  const [datasets, setDatasets] = useState<Array<Record<string, unknown>>>([]);
  const [layers, setLayers] = useState<Record<string, string>>({});
  useEffect(() => {
    fetchDataCatalog().then((r) => {
      setStatus(r.status);
      setDatasets(r.datasets);
      setLayers(r.storage_layers);
    }).catch(() => {});
  }, []);
  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Data Center</h1>
          <p className="page-subtitle">Point-in-time historical catalog, Parquet/DuckDB warehouse, and metadata DB</p>
        </div>
        <span className="badge badge-amber">{status}</span>
      </div>
      <div className="grid-2">
        {Object.entries(layers).map(([k, v]) => (
          <div className="panel" key={k}>
            <div className="kpi-label">{k.replace(/_/g, " ")}</div>
            <div style={{ marginTop: 6, fontSize: 13 }}>{v}</div>
          </div>
        ))}
      </div>
      <div className="panel">
        {datasets.length === 0 ? (
          <div className="empty-state">Catalog is empty ({UNAVAILABLE}). No market data has been ingested into the workspace DB.</div>
        ) : (
          <pre className="mono" style={{ margin: 0, fontSize: 11 }}>{JSON.stringify(datasets, null, 2)}</pre>
        )}
      </div>
    </>
  );
}

export function SimpleJsonWorkspacePage({
  title,
  subtitle,
  loader,
}: {
  title: string;
  subtitle: string;
  loader: () => Promise<Record<string, unknown>>;
}) {
  const [payload, setPayload] = useState<Record<string, unknown> | null>(null);
  useEffect(() => {
    loader().then(setPayload).catch(() => setPayload({ status: UNAVAILABLE }));
  }, [loader]);
  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">{title}</h1>
          <p className="page-subtitle">{subtitle}</p>
        </div>
      </div>
      <div className="panel">
        <pre className="mono" style={{ margin: 0, fontSize: 11.5, overflowX: "auto" }}>
          {payload ? JSON.stringify(payload, null, 2) : "Loading..."}
        </pre>
      </div>
    </>
  );
}

export const loadExperimentsJson = () => fetchExperiments();
export const loadBacktestsJson = () => fetchBacktests();
export const loadReportsJson = () => fetchReportsSummary();
export const loadSettingsJson = () => fetchSettings();
