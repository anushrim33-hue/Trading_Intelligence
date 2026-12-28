import { useEffect, useState } from "react";
import { AlertTriangle, Database, FlaskConical, Layers, Play, ShieldAlert } from "lucide-react";
import { buildApiUrl } from "../config/env";

type ResearchTab = "overview" | "datasets" | "features" | "validation" | "experiments" | "blockers";

function statusBadgeClass(status: string): string {
  if (status === "BLOCKED" || status === "CRITICAL" || status === "BLOCKER") return "badge badge-red";
  if (status.includes("LIMITED") || status.includes("LIMITATIONS") || status === "HIGH" || status === "OPEN") {
    return "badge badge-amber";
  }
  return "badge badge-blue";
}

export function PredictiveResearchPage() {
  const [tab, setTab] = useState<ResearchTab>("overview");
  const [readiness, setReadiness] = useState<any>(null);
  const [datasets, setDatasets] = useState<any>(null);
  const [features, setFeatures] = useState<any>(null);
  const [targets, setTargets] = useState<any>(null);
  const [wfMode, setWfMode] = useState<"expanding" | "rolling">("expanding");
  const [wfPlan, setWfPlan] = useState<any>(null);
  const [experiments, setExperiments] = useState<any>(null);
  const [buildResult, setBuildResult] = useState<any>(null);
  const [building, setBuilding] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      fetch(buildApiUrl("/research/readiness")).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`readiness HTTP ${r.status}`)))),
      fetch(buildApiUrl("/research/datasets")).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`datasets HTTP ${r.status}`)))),
      fetch(buildApiUrl("/research/features")).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`features HTTP ${r.status}`)))),
      fetch(buildApiUrl("/research/targets")).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`targets HTTP ${r.status}`)))),
      fetch(buildApiUrl("/research/experiments")).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`experiments HTTP ${r.status}`)))),
    ])
      .then(([rd, ds, ft, tg, ex]) => {
        setReadiness(rd);
        setDatasets(ds);
        setFeatures(ft);
        setTargets(tg);
        setExperiments(ex);
      })
      .catch((e) => setError(String(e)));
  }, []);

  useEffect(() => {
    fetch(buildApiUrl(`/research/validation/folds?mode=${wfMode}&train_days=756&val_days=126&test_days=126&purge_days=20`))
      .then((r) => (r.ok ? r.json() : null))
      .then(setWfPlan)
      .catch(() => setWfPlan(null));
  }, [wfMode]);

  const runExploratoryBuild = async () => {
    setBuilding(true);
    setError("");
    try {
      const resp = await fetch(buildApiUrl("/research/datasets/exploratory/build"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ max_symbols: 25, write_parquet: false }),
      });
      const data = await resp.json();
      if (!resp.ok) throw new Error(data.detail || `HTTP ${resp.status}`);
      setBuildResult(data);
    } catch (e) {
      setError(String(e));
    } finally {
      setBuilding(false);
    }
  };

  return (
    <div className="term-page">
      <div className="term-page-head">
        <div>
          <h1 className="page-title">Predictive Research Workspace (Phase 11.9)</h1>
          <p className="page-subtitle">
            Reproducible, point-in-time-aware dataset engineering, feature catalog, walk-forward validation &amp; blockers
          </p>
        </div>
        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
          <span className={statusBadgeClass(readiness?.track_a_exploratory_status || "LIMITATIONS")}>
            TRACK A EXPLORATORY: {readiness?.track_a_exploratory_status ?? "LOADING"}
          </span>
          <span className="badge badge-red">
            TRACK A ML: {readiness?.track_a_ml_training_status ?? "BLOCKED"}
          </span>
          <span className="badge badge-red">
            TRACK B INTRADAY: {readiness?.track_b_intraday_status ?? "BLOCKED"}
          </span>
        </div>
      </div>

      {error && <div className="banner-err">{error}</div>}

      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
        {(
          [
            ["overview", "Research Overview"],
            ["datasets", "Dataset Explorer"],
            ["features", "Feature & Target Explorer"],
            ["validation", "Validation Workspace"],
            ["experiments", "Experiment Registry"],
            ["blockers", "Research Blockers"],
          ] as Array<[ResearchTab, string]>
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            className={`btn btn-sm ${tab === id ? "btn-primary" : ""}`}
            onClick={() => setTab(id)}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "overview" && readiness && (
        <>
          <div className="grid-4">
            <div className="panel">
              <div className="kpi-label">Historical Sessions</div>
              <div className="kpi-value mono">{readiness.historical_sessions}</div>
              <div className="kpi-foot">Benchmark TRI: {readiness.benchmark_tri_sessions} sessions</div>
            </div>
            <div className="panel">
              <div className="kpi-label">Track A Features</div>
              <div className="kpi-value mono">{readiness.feature_count_track_a}</div>
              <div className="kpi-foot">Targets: {readiness.target_count_track_a} (20D horizon)</div>
            </div>
            <div className="panel">
              <div className="kpi-label">Track B Intraday</div>
              <div className="kpi-value mono text-red">BLOCKED</div>
              <div className="kpi-foot">Targets specified: {readiness.target_count_track_b} (no 1m/5m feed)</div>
            </div>
            <div className="panel">
              <div className="kpi-label">Open Blockers</div>
              <div className="kpi-value mono text-amber">{readiness.blockers?.length ?? 0}</div>
              <div className="kpi-foot">No auto-approvals · no fake training</div>
            </div>
          </div>
          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">Distinct Canonical Fingerprint Identities</h2>
              <span className="badge badge-blue">DETERMINISTIC SHA-256</span>
            </div>
            <div className="det-meta-rows" style={{ fontSize: 11.5 }}>
              <div className="meta-row" style={{ flexWrap: "wrap" }}>
                <span>Source Data Fingerprint (Phase 11.8 immutable)</span>
                <code className="mono">{readiness.source_data_fingerprint}</code>
              </div>
              <div className="meta-row" style={{ flexWrap: "wrap" }}>
                <span>Exploratory Research Dataset Fingerprint</span>
                <code className="mono">{readiness.research_dataset_fingerprint}</code>
              </div>
              <div className="meta-row" style={{ flexWrap: "wrap" }}>
                <span>Feature Configuration Fingerprint</span>
                <code className="mono">{readiness.feature_configuration_fingerprint}</code>
              </div>
              <div className="meta-row" style={{ flexWrap: "wrap" }}>
                <span>Target Configuration Fingerprint</span>
                <code className="mono">{readiness.target_configuration_fingerprint}</code>
              </div>
            </div>
          </div>
        </>
      )}

      {tab === "datasets" && datasets && (
        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">
              <Database size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
              Research Datasets ({datasets.total})
            </h2>
            <button type="button" className="btn btn-primary btn-sm" onClick={runExploratoryBuild} disabled={building}>
              <Play size={12} /> {building ? "Building Top 25…" : "Run Exploratory Sample Build (Top 25)"}
            </button>
          </div>
          {buildResult && (
            <div className="banner-warn" style={{ marginBottom: 12, flexDirection: "column", alignItems: "flex-start" }}>
              <div>
                <strong>Exploratory Build Complete ({buildResult.runtime_seconds}s):</strong>{" "}
                {buildResult.symbols_count} symbols · Input {buildResult.input_rows.toLocaleString("en-IN")} rows ·
                Eligible supervised {buildResult.eligible_supervised_rows.toLocaleString("en-IN")} rows ·
                Excluded {buildResult.exclusion_summary.excluded_observations.toLocaleString("en-IN")} rows ·
                Leakage checks: <strong>{buildResult.leakage_checks.passed ? "PASS" : "FAIL"}</strong>
              </div>
              <div className="mono" style={{ fontSize: 11 }}>
                Incomplete 20D horizon excluded: {buildResult.exclusion_summary.incomplete_20d_target_horizon} ·
                Insufficient 20D lookback: {buildResult.exclusion_summary.insufficient_20d_lookback}
              </div>
            </div>
          )}
          <div className="table-wrap">
            <table className="dense-table">
              <thead>
                <tr>
                  <th>Dataset</th>
                  <th>Track</th>
                  <th>Coverage</th>
                  <th>Obs / Securities</th>
                  <th>Features</th>
                  <th>Eligibility</th>
                  <th>Limitations</th>
                </tr>
              </thead>
              <tbody>
                {datasets.items.map((ds: any) => (
                  <tr key={ds.dataset_id}>
                    <td>
                      <div style={{ fontWeight: 600 }}>{ds.name}</div>
                      <div className="mono muted" style={{ fontSize: 10 }}>{ds.dataset_id}</div>
                    </td>
                    <td className="mono">{ds.track}</td>
                    <td className="mono">{ds.date_coverage}</td>
                    <td className="mono">{ds.observations.toLocaleString("en-IN")} / {ds.securities.toLocaleString("en-IN")}</td>
                    <td className="mono">{ds.feature_count}</td>
                    <td><span className={statusBadgeClass(ds.eligibility_status)}>{ds.eligibility_status}</span></td>
                    <td style={{ whiteSpace: "normal", maxWidth: 340, fontSize: 11 }} className="muted">
                      {(ds.limitations || []).join(" · ")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === "features" && features && targets && (
        <div className="grid-2">
          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">
                <FlaskConical size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
                Track A Daily Features ({features.track_a_count})
              </h2>
              <span className="mono muted" style={{ fontSize: 10.5 }}>{features.feature_set_version}</span>
            </div>
            <div className="table-wrap" style={{ maxHeight: 460, overflowY: "auto" }}>
              <table className="dense-table">
                <thead>
                  <tr><th>Feature</th><th>Group</th><th>Lookback</th><th>Definition</th></tr>
                </thead>
                <tbody>
                  {features.track_a.map((f: any) => (
                    <tr key={f.name}>
                      <td className="mono" style={{ fontWeight: 600 }}>{f.name}</td>
                      <td className="muted">{f.group}</td>
                      <td className="mono">{f.lookback_days}d</td>
                      <td className="mono" style={{ fontSize: 10.5 }}>{f.definition}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">
                <Layers size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
                Target Definitions ({targets.total})
              </h2>
              <span className="mono muted" style={{ fontSize: 10.5 }}>{targets.target_version}</span>
            </div>
            <div className="table-wrap">
              <table className="dense-table">
                <thead>
                  <tr><th>Target</th><th>Track</th><th>Horizon</th><th>Status</th></tr>
                </thead>
                <tbody>
                  {targets.items.map((t: any) => (
                    <tr key={t.name}>
                      <td className="mono" style={{ fontWeight: 600 }}>{t.name}</td>
                      <td className="mono">{t.track}</td>
                      <td className="mono">{t.horizon}</td>
                      <td><span className={statusBadgeClass(t.status)}>{t.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === "validation" && (
        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">Chronological Walk-Forward Validation (NO Random Splitting)</h2>
            <div style={{ display: "flex", gap: 6 }}>
              <button type="button" className={`btn btn-sm ${wfMode === "expanding" ? "btn-primary" : ""}`} onClick={() => setWfMode("expanding")}>
                Expanding
              </button>
              <button type="button" className={`btn btn-sm ${wfMode === "rolling" ? "btn-primary" : ""}`} onClick={() => setWfMode("rolling")}>
                Rolling
              </button>
            </div>
          </div>
          {wfPlan && (
            <>
              <div className="kpi-foot" style={{ marginBottom: 10 }}>
                Policy: <strong className="mono">{wfPlan.split_policy}</strong> · Purge gap: <strong>{wfPlan.purge_days} trading days</strong> · Folds: <strong>{wfPlan.fold_count}</strong> · Boundaries Verified:{" "}
                <strong className={wfPlan.all_boundaries_verified ? "text-green" : "text-red"}>
                  {wfPlan.all_boundaries_verified ? "YES" : "NO — BLOCKED"}
                </strong>
                <div className="mono" style={{ fontSize: 10.5, marginTop: 4 }}>
                  Validation Config Fingerprint: {wfPlan.validation_configuration_fingerprint}
                </div>
              </div>
              <div className="table-wrap">
                <table className="dense-table">
                  <thead>
                    <tr>
                      <th>Fold</th>
                      <th>Train Window</th>
                      <th>Max Train Target End</th>
                      <th>Purge</th>
                      <th>Val Window</th>
                      <th>Test Window</th>
                      <th>Boundary Check</th>
                    </tr>
                  </thead>
                  <tbody>
                    {wfPlan.folds.map((f: any) => (
                      <tr key={f.fold_id}>
                        <td className="mono" style={{ fontWeight: 600 }}>{f.fold_id}</td>
                        <td className="mono">{f.train_start} → {f.train_end} ({f.train_days}d)</td>
                        <td className="mono">{f.train_target_end_max}</td>
                        <td className="mono">{f.purge_days}d</td>
                        <td className="mono">{f.val_start} → {f.val_end} ({f.val_days}d)</td>
                        <td className="mono">{f.test_start} → {f.test_end} ({f.test_days}d)</td>
                        <td>
                          <span className={f.boundary_check_passed ? "badge badge-blue" : "badge badge-red"}>
                            {f.fold_status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      )}

      {tab === "experiments" && (
        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">Experiment Registry ({experiments?.total ?? 0})</h2>
            <span className="badge badge-blue">EXISTING WORKSPACE REPO</span>
          </div>
          {!experiments || experiments.items.length === 0 ? (
            <div className="empty-state">
              No experiments recorded yet. Predictive model training remains intentionally BLOCKED until Phase 11.8 human review and corporate-action blockers are resolved.
            </div>
          ) : (
            <div className="table-wrap">
              <table className="dense-table">
                <thead>
                  <tr><th>ID</th><th>Name</th><th>Track</th><th>Dataset</th><th>Status</th></tr>
                </thead>
                <tbody>
                  {experiments.items.map((ex: any) => (
                    <tr key={ex.experiment_id}>
                      <td className="mono">{ex.experiment_id}</td>
                      <td>{ex.name}</td>
                      <td className="mono">{ex.track}</td>
                      <td className="mono">{ex.dataset_version}</td>
                      <td><span className={statusBadgeClass(ex.status)}>{ex.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {tab === "blockers" && readiness && (
        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">
              <ShieldAlert size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
              Active Research Blockers (Live API Values)
            </h2>
          </div>
          <div className="table-wrap">
            <table className="dense-table">
              <thead>
                <tr><th>ID</th><th>Domain</th><th>Severity</th><th>Count</th><th>Description</th><th>Status</th></tr>
              </thead>
              <tbody>
                {readiness.blockers.map((b: any) => (
                  <tr key={b.id}>
                    <td className="mono">{b.id}</td>
                    <td>{b.domain}</td>
                    <td><span className={statusBadgeClass(b.severity)}>{b.severity}</span></td>
                    <td className="mono">{b.count}</td>
                    <td style={{ whiteSpace: "normal" }}>{b.description}</td>
                    <td><span className={statusBadgeClass(b.status)}>{b.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="banner-warn" style={{ marginTop: 12 }}>
            <AlertTriangle size={14} />
            <span>
              No blockers are hidden, no membership events are auto-approved, and Track B intraday remains BLOCKED until genuine historical 1m/5m market data is supplied.
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
