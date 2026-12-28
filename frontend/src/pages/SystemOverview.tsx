import { useCallback, useEffect, useState } from "react";
import { StatusCard } from "../components/StatusCard";
import { buildApiUrl } from "../config/env";
import { fetchHealth } from "../services/api";
import type { HealthResponse } from "../types/system";

type ConnectionState = "loading" | "connected" | "error";

export function SystemOverview() {
  const [state, setState] = useState<ConnectionState>("loading");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const checkHealth = useCallback(async (signal?: AbortSignal) => {
    setState("loading");
    setErrorMessage(null);
    try {
      const payload = await fetchHealth(signal);
      setHealth(payload);
      setState("connected");
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      setHealth(null);
      setState("error");
      setErrorMessage(
        err instanceof Error ? err.message : "Unable to reach backend API.",
      );
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void checkHealth(controller.signal);
    return () => controller.abort();
  }, [checkHealth]);

  return (
    <main className="page">
      <header className="hero">
        <div>
          <p className="eyebrow">Indian Equities Research Platform</p>
          <h1>Trading Intelligence System</h1>
          <p className="subtitle">
            Phase 0 foundation shell. No market data, model predictions, or
            trading strategies are active yet.
          </p>
        </div>
        <button
          type="button"
          className="btn"
          onClick={() => void checkHealth()}
          disabled={state === "loading"}
        >
          {state === "loading" ? "Checking…" : "Refresh Health"}
        </button>
      </header>

      <div className="grid">
        <StatusCard
          title="Backend Connectivity"
          badge={
            state === "connected"
              ? "Connected"
              : state === "loading"
                ? "Checking"
                : "Offline"
          }
          badgeTone={
            state === "connected"
              ? "ok"
              : state === "error"
                ? "warn"
                : "neutral"
          }
        >
          {state === "connected" && health ? (
            <dl className="kv-list">
              <div>
                <dt>Endpoint</dt>
                <dd className="mono">{buildApiUrl("/health")}</dd>
              </div>
              <div>
                <dt>Version</dt>
                <dd className="mono">{health.version}</dd>
              </div>
              <div>
                <dt>Environment</dt>
                <dd className="mono">{health.environment}</dd>
              </div>
              <div>
                <dt>Phase</dt>
                <dd>{health.phase}</dd>
              </div>
              <div>
                <dt>Live Trading</dt>
                <dd className="mono">
                  {health.live_trading_enabled ? "enabled" : "disabled"}
                </dd>
              </div>
              <div>
                <dt>Broker Adapter</dt>
                <dd className="mono">{health.broker_adapter}</dd>
              </div>
              <div>
                <dt>Last Checked (UTC)</dt>
                <dd className="mono">{health.timestamp}</dd>
              </div>
            </dl>
          ) : state === "error" ? (
            <p className="error-text">
              {errorMessage} — Ensure the FastAPI server is running on{" "}
              <code>127.0.0.1:8000</code>.
            </p>
          ) : (
            <p className="muted">Querying {buildApiUrl("/health")}…</p>
          )}
        </StatusCard>

        {health?.tracks.map((track) => (
          <StatusCard
            key={track.id}
            title={track.name}
            badge="Scaffolded"
            badgeTone="neutral"
          >
            <dl className="kv-list">
              <div>
                <dt>Universe</dt>
                <dd>{track.universe}</dd>
              </div>
              <div>
                <dt>Data Frequency</dt>
                <dd>{track.data_frequency}</dd>
              </div>
              <div>
                <dt>Prediction Horizons</dt>
                <dd>{track.horizons.join(", ")}</dd>
              </div>
              <div>
                <dt>Architecture</dt>
                <dd>{track.architecture_style}</dd>
              </div>
              <div>
                <dt>Isolation</dt>
                <dd>Separate labels, features, and engines</dd>
              </div>
            </dl>
          </StatusCard>
        ))}
      </div>
    </main>
  );
}
