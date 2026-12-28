import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { fetchIntradayFactors, fetchPositionalFactors } from "../services/api";
import type { IntradayFactorItem, PositionalFactorItem, TrackMode } from "../types/terminal";

interface FactorLaboratoryProps {
  selectedTrack: TrackMode;
}

export function FactorLaboratory({ selectedTrack }: FactorLaboratoryProps) {
  const [posFactors, setPosFactors] = useState<PositionalFactorItem[]>([]);
  const [posWeights, setPosWeights] = useState<Record<string, number>>({});
  const [intraFactors, setIntraFactors] = useState<IntradayFactorItem[]>([]);
  const [intraWeights, setIntraWeights] = useState<Record<string, number>>({});
  const [search, setSearch] = useState("");
  const [catFilter, setCatFilter] = useState("ALL");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([fetchPositionalFactors(), fetchIntradayFactors()])
      .then(([pos, intra]) => {
        if (!active) return;
        setPosFactors(pos.factors);
        setPosWeights(pos.category_weights);
        setIntraFactors(intra.factors);
        setIntraWeights(intra.category_weights);
        setError(null);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load factor registries.");
      });
    return () => {
      active = false;
    };
  }, []);

  const isPositional = selectedTrack === "positional";
  const weightData = useMemo(() => {
    const map = isPositional ? posWeights : intraWeights;
    return Object.entries(map).map(([name, weight]) => ({ name, weight }));
  }, [isPositional, posWeights, intraWeights]);

  const categories = useMemo(() => {
    const list = isPositional
      ? Array.from(new Set(posFactors.map((f) => f.category)))
      : Array.from(new Set(intraFactors.map((f) => f.category)));
    return ["ALL", ...list];
  }, [isPositional, posFactors, intraFactors]);

  const filteredPos = useMemo(() => {
    const q = search.trim().toLowerCase();
    return posFactors.filter((f) => {
      if (catFilter !== "ALL" && f.category !== catFilter) return false;
      if (!q) return true;
      return (
        f.factor_id.toLowerCase().includes(q) ||
        f.factor_name.toLowerCase().includes(q) ||
        f.formula_summary.toLowerCase().includes(q)
      );
    });
  }, [posFactors, catFilter, search]);

  const filteredIntra = useMemo(() => {
    const q = search.trim().toLowerCase();
    return intraFactors.filter((f) => {
      if (catFilter !== "ALL" && f.category !== catFilter) return false;
      if (!q) return true;
      return (
        f.factor_id.toLowerCase().includes(q) ||
        f.name.toLowerCase().includes(q) ||
        f.formula.toLowerCase().includes(q)
      );
    });
  }, [intraFactors, catFilter, search]);

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Factor Laboratory</h1>
          <p className="page-subtitle">
            {isPositional
              ? "Track A — Approved 50-factor positional registry (F01–F50, read-only weights)"
              : "Track B — Independent 50-factor intraday registry (I01–I50, isolated from Track A)"}
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <input
            className="input"
            placeholder="Search ID, name, formula..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select className="select" value={catFilter} onChange={(e) => setCatFilter(e.target.value)}>
            {categories.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && <div className="banner-err">{error}</div>}

      <div className="panel">
        <div className="panel-header">
          <h2 className="panel-title">Category Weight Allocation (%)</h2>
          <span className="badge badge-blue">{isPositional ? "50 Factors · 25/30/20/10/15" : "50 Factors · Intraday"}</span>
        </div>
        <div style={{ width: "100%", height: 220 }}>
          <ResponsiveContainer>
            <BarChart data={weightData}>
              <CartesianGrid stroke="#1e2a45" strokeDasharray="3 3" />
              <XAxis dataKey="name" stroke="#93a1be" fontSize={11} />
              <YAxis stroke="#93a1be" fontSize={11} unit="%" />
              <Tooltip
                contentStyle={{ background: "#0d1322", border: "1px solid #2b3b60", borderRadius: 6 }}
              />
              <Bar dataKey="weight" fill={isPositional ? "#3b82f6" : "#8b5cf6"} radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="panel">
        <div className="panel-header">
          <h2 className="panel-title">
            {isPositional ? `Positional Factors (${filteredPos.length})` : `Intraday Factors (${filteredIntra.length})`}
          </h2>
          <span className="badge badge-amber">Live factor values: DATA UNAVAILABLE</span>
        </div>
        <div className="table-wrap">
          {isPositional ? (
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Category</th>
                  <th>Weight</th>
                  <th>Lookback</th>
                  <th>Direction</th>
                  <th>Status</th>
                  <th>Formula / Caveat</th>
                </tr>
              </thead>
              <tbody>
                {filteredPos.map((f) => (
                  <tr key={f.factor_id}>
                    <td className="mono">{f.factor_id}</td>
                    <td>
                      {f.factor_name}
                      {f.gate_type && <span className="badge badge-purple" style={{ marginLeft: 6 }}>{f.gate_type}</span>}
                    </td>
                    <td>{f.category}</td>
                    <td className="mono">{f.weight_pct.toFixed(2)}%</td>
                    <td className="mono">{f.lookback_period}</td>
                    <td>{f.direction}</td>
                    <td>
                      <span className={`badge ${f.is_specialist ? "badge-amber" : "badge-green"}`}>
                        {f.calculation_status}
                      </span>
                    </td>
                    <td>
                      <div className="muted">{f.formula_summary}</div>
                      {f.caveat && <div className="text-amber" style={{ marginTop: 3 }}>Caveat: {f.caveat}</div>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Category</th>
                  <th>Weight</th>
                  <th>Lookback</th>
                  <th>Direction</th>
                  <th>OHLCV</th>
                  <th>Formula</th>
                </tr>
              </thead>
              <tbody>
                {filteredIntra.map((f) => (
                  <tr key={f.factor_id}>
                    <td className="mono">{f.factor_id}</td>
                    <td>{f.name}</td>
                    <td>{f.category}</td>
                    <td className="mono">{f.weight_pct.toFixed(2)}%</td>
                    <td className="mono">{f.lookback_bars}</td>
                    <td>{f.direction}</td>
                    <td>
                      <span className={`badge ${f.ohlcv_sufficient ? "badge-green" : "badge-amber"}`}>
                        {f.ohlcv_sufficient ? "OHLCV" : "SPECIALIST"}
                      </span>
                    </td>
                    <td className="muted">{f.formula}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </>
  );
}
