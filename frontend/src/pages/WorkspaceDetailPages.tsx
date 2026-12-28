import { useEffect, useMemo, useState } from "react";
import {
  fetchBacktests,
  fetchExperiments,
  fetchGovernanceModels,
  fetchReportsSummary,
  fetchSettings,
} from "../services/api";
import type { GovernedModel } from "../types/terminal";

interface ExperimentRow {
  experiment_id: string;
  name: string;
  track: string;
  model_name: string;
  dataset_version: string;
  status: string;
  created_at: string;
}

interface BacktestRow {
  run_id: string;
  strategy_id: string;
  track: string;
  date_start: string | null;
  date_end: string | null;
  status: string;
  is_synthetic: boolean;
  created_at: string;
}

export function ExperimentsPage() {
  const [rows, setRows] = useState<ExperimentRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [trackFilter, setTrackFilter] = useState("ALL");

  useEffect(() => {
    fetchExperiments()
      .then((res) => setRows((res.experiments as unknown as ExperimentRow[]) ?? []))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load experiments."))
      .finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return rows.filter((r) => {
      if (trackFilter !== "ALL" && r.track !== trackFilter) return false;
      if (!q) return true;
      return (
        r.name.toLowerCase().includes(q) ||
        r.model_name.toLowerCase().includes(q) ||
        r.experiment_id.toLowerCase().includes(q)
      );
    });
  }, [rows, search, trackFilter]);

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Research Experiments</h1>
          <p className="page-subtitle">Tracked model and factor experiments across isolated tracks</p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <input className="input" placeholder="Search experiments..." value={search} onChange={(e) => setSearch(e.target.value)} />
          <select className="select" value={trackFilter} onChange={(e) => setTrackFilter(e.target.value)}>
            <option value="ALL">All Tracks</option>
            <option value="positional">Positional (Track A)</option>
            <option value="intraday">Intraday (Track B)</option>
          </select>
        </div>
      </div>
      {error && <div className="banner-err">{error}</div>}
      <div className="panel">
        {loading ? (
          <div className="empty-state">Loading experiments...</div>
        ) : filtered.length === 0 ? (
          <div className="empty-state">No research experiments recorded yet.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>ID</th><th>Name</th><th>Track</th><th>Model</th><th>Dataset</th><th>Status</th><th>Created</th></tr>
              </thead>
              <tbody>
                {filtered.map((r) => (
                  <tr key={r.experiment_id}>
                    <td className="mono">{r.experiment_id}</td>
                    <td>{r.name}</td>
                    <td><span className={`badge ${r.track === "positional" ? "badge-blue" : "badge-purple"}`}>{r.track}</span></td>
                    <td>{r.model_name}</td>
                    <td className="mono">{r.dataset_version}</td>
                    <td><span className="badge badge-green">{r.status}</span></td>
                    <td className="mono muted">{r.created_at.slice(0, 19).replace("T", " ")}</td>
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

export function BacktestingPage() {
  const [rows, setRows] = useState<BacktestRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [trackFilter, setTrackFilter] = useState("ALL");

  useEffect(() => {
    fetchBacktests()
      .then((res) => setRows((res.runs as unknown as BacktestRow[]) ?? []))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load backtest runs."))
      .finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(
    () => rows.filter((r) => trackFilter === "ALL" || r.track === trackFilter),
    [rows, trackFilter]
  );

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Backtesting Workspace</h1>
          <p className="page-subtitle">Recorded historical backtest runs — zero fabricated returns</p>
        </div>
        <select className="select" value={trackFilter} onChange={(e) => setTrackFilter(e.target.value)}>
          <option value="ALL">All Tracks</option>
          <option value="positional">Positional (Track A)</option>
          <option value="intraday">Intraday (Track B)</option>
        </select>
      </div>
      {error && <div className="banner-err">{error}</div>}
      <div className="panel">
        {loading ? (
          <div className="empty-state">Loading backtest runs...</div>
        ) : filtered.length === 0 ? (
          <div className="empty-state">No backtest runs recorded yet. Connect historical data to evaluate strategies.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Run ID</th><th>Strategy</th><th>Track</th><th>Window</th><th>Data Type</th><th>Status</th></tr>
              </thead>
              <tbody>
                {filtered.map((r) => (
                  <tr key={r.run_id}>
                    <td className="mono">{r.run_id}</td>
                    <td className="mono">{r.strategy_id}</td>
                    <td><span className={`badge ${r.track === "positional" ? "badge-blue" : "badge-purple"}`}>{r.track}</span></td>
                    <td className="mono">{r.date_start ?? "—"} → {r.date_end ?? "—"}</td>
                    <td><span className={`badge ${r.is_synthetic ? "badge-amber" : "badge-green"}`}>{r.is_synthetic ? "SYNTHETIC" : "REAL"}</span></td>
                    <td><span className="badge badge-amber">{r.status}</span></td>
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

export function GovernanceDetailPage() {
  const [models, setModels] = useState<GovernedModel[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [trackFilter, setTrackFilter] = useState("ALL");

  useEffect(() => {
    fetchGovernanceModels()
      .then((res) => setModels(res.models))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load governed models."))
      .finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(
    () => models.filter((m) => trackFilter === "ALL" || m.track === trackFilter),
    [models, trackFilter]
  );

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Model Governance</h1>
          <p className="page-subtitle">Database-persisted manifests · manual human approval only · no auto-promotion</p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <span className="badge badge-green">Auto-Approval: OFF</span>
          <select className="select" value={trackFilter} onChange={(e) => setTrackFilter(e.target.value)}>
            <option value="ALL">All Tracks</option>
            <option value="positional">Positional</option>
            <option value="intraday">Intraday</option>
          </select>
        </div>
      </div>
      {error && <div className="banner-err">{error}</div>}
      <div className="panel">
        {loading ? (
          <div className="empty-state">Loading governed models...</div>
        ) : filtered.length === 0 ? (
          <div className="empty-state">No governed models registered yet.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Model ID</th><th>Name</th><th>Track</th><th>Dataset</th><th>Feature Ver</th><th>State</th><th>Transitions</th></tr>
              </thead>
              <tbody>
                {filtered.map((m) => (
                  <tr key={m.model_id}>
                    <td className="mono">{m.model_id}</td>
                    <td>{m.model_name}</td>
                    <td><span className={`badge ${m.track === "positional" ? "badge-blue" : "badge-purple"}`}>{m.track}</span></td>
                    <td className="mono">{m.dataset_version}</td>
                    <td className="mono">{m.feature_version}</td>
                    <td>
                      <span className={`badge ${
                        m.state === "APPROVED_FOR_PAPER_TRADING"
                          ? "badge-green"
                          : m.state === "REJECTED"
                          ? "badge-red"
                          : "badge-amber"
                      }`}>
                        {m.state}
                      </span>
                    </td>
                    <td className="mono">{m.audit_history.length}</td>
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

export function ReportsPage() {
  const [report, setReport] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchReportsSummary()
      .then(setReport)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load summary report."));
  }, []);

  if (error) return <div className="banner-err">{error}</div>;
  if (!report) return <div className="empty-state">Loading workspace report...</div>;

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Reports</h1>
          <p className="page-subtitle">Workspace readiness &amp; governance summary</p>
        </div>
        <span className="badge badge-blue">{String(report.report_type ?? "SUMMARY")}</span>
      </div>
      <div className="grid-4">
        <div className="panel"><div className="kpi-label">Patterns Registered</div><div className="kpi-value mono">{String(report.patterns_registered ?? 0)}</div></div>
        <div className="panel"><div className="kpi-label">Paper Accounts</div><div className="kpi-value mono">{String(report.paper_accounts ?? 0)}</div></div>
        <div className="panel"><div className="kpi-label">Experiments</div><div className="kpi-value mono">{String(report.experiments_recorded ?? 0)}</div></div>
        <div className="panel"><div className="kpi-label">Governed Models</div><div className="kpi-value mono">{String(report.governed_models ?? 0)}</div></div>
      </div>
      <div className="banner-warn">{String(report.disclaimer ?? "Research and paper trading only.")}</div>
    </>
  );
}

export function SettingsPage() {
  const [invariants, setInvariants] = useState<Record<string, unknown>>({});
  const [prefs, setPrefs] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchSettings()
      .then((res) => {
        setInvariants(res.safety_invariants);
        setPrefs(res.preferences);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load settings."));
  }, []);

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Settings &amp; Safety Invariants</h1>
          <p className="page-subtitle">Read-only architectural safety controls and persisted preferences</p>
        </div>
      </div>
      {error && <div className="banner-err">{error}</div>}
      <div className="grid-2">
        <div className="panel">
          <div className="panel-header"><h2 className="panel-title">Safety Invariants</h2></div>
          <div className="table-wrap">
            <table>
              <tbody>
                {Object.entries(invariants).map(([k, v]) => (
                  <tr key={k}>
                    <td className="muted">{k}</td>
                    <td className="mono">{String(v)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div className="panel">
          <div className="panel-header"><h2 className="panel-title">User Preferences</h2></div>
          {Object.keys(prefs).length === 0 ? (
            <div className="empty-state">No custom preferences saved yet.</div>
          ) : (
            <div className="table-wrap">
              <table>
                <tbody>
                  {Object.entries(prefs).map(([k, v]) => (
                    <tr key={k}>
                      <td className="mono">{k}</td>
                      <td>{v}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </>
  );
}
