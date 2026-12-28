import { useEffect, useState } from "react";
import { buildApiUrl } from "../config/env";

interface ReviewEventItem {
  event_id: string;
  year: number;
  event_type: string;
  symbol: string;
  isin: string;
  effective_date: string;
  source_document: string;
  sha256: string;
  evidence_status: string;
  review_status: string;
  priority: string;
  is_revoked: boolean;
}

interface ReviewStats {
  total_events: number;
  by_review_status: Record<string, number>;
  persisted_event_states_count: number;
}

interface ReviewHistoryEntry {
  id: string;
  decision: string;
  reviewer_user_id: string;
  reviewer_reason: string;
  decision_version: number;
  created_at: string;
}

interface AIRecommendationItem {
  recommendation_id: string;
  evaluator_mode: string;
  recommendation: string;
  confidence: number;
  checks: Record<string, boolean>;
  explanation: string;
  corporate_action_note: string | null;
  evaluated_at_utc: string;
}

interface DiskEvidenceCheck {
  event_id: string;
  source_document: string;
  resolved_file_name: string | null;
  relative_path: string | null;
  file_size_bytes: number | null;
  expected_sha256: string;
  disk_sha256: string | null;
  sha256_verified: boolean;
  match_method: string | null;
  evidence_on_disk: boolean;
  status: string;
}

export function MembershipReviewPage() {
  const [stats, setStats] = useState<ReviewStats | null>(null);
  const [events, setEvents] = useState<ReviewEventItem[]>([]);
  const [yearFilter, setYearFilter] = useState<string>("");
  const [search, setSearch] = useState<string>("");
  const [offset, setOffset] = useState<number>(0);
  const [selected, setSelected] = useState<ReviewEventItem | null>(null);
  const [history, setHistory] = useState<ReviewHistoryEntry[]>([]);
  const [aiHistory, setAiHistory] = useState<AIRecommendationItem[]>([]);
  const [diskCheck, setDiskCheck] = useState<DiskEvidenceCheck | null>(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiError, setAiError] = useState("");
  const [reason, setReason] = useState("");
  const [evidenceConfirmed, setEvidenceConfirmed] = useState(false);
  const [authToken, setAuthToken] = useState("");
  const [message, setMessage] = useState<string>("");
  const pageSize = 50;

  const loadData = () => {
    const params = new URLSearchParams();
    params.set("limit", String(pageSize));
    params.set("offset", String(offset));
    if (yearFilter.trim()) params.set("year", yearFilter.trim());
    if (search.trim()) params.set("search", search.trim());

    fetch(buildApiUrl("/membership-review/stats"))
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(setStats)
      .catch((e) => setMessage(`Stats unavailable: ${String(e)}`));

    fetch(buildApiUrl(`/membership-review/events?${params.toString()}`))
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(setEvents)
      .catch((e) => setMessage(`Queue unavailable: ${String(e)}`));
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [yearFilter, search, offset]);

  useEffect(() => {
    if (!selected) {
      setHistory([]);
      setAiHistory([]);
      setDiskCheck(null);
      setAiError("");
      return;
    }
    fetch(buildApiUrl(`/membership-review/events/${encodeURIComponent(selected.event_id)}/history`))
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d) => setHistory(d.decisions ?? []))
      .catch(() => setHistory([]));

    fetch(buildApiUrl(`/ai-review/events/${encodeURIComponent(selected.event_id)}`))
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d) => setAiHistory(d.recommendations ?? []))
      .catch(() => setAiHistory([]));

    fetch(buildApiUrl(`/remediation/events/${encodeURIComponent(selected.event_id)}/evidence-check`))
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d) => setDiskCheck(d))
      .catch(() => setDiskCheck(null));
  }, [selected]);

  const runAiCheck = async () => {
    if (!selected) return;
    setAiLoading(true);
    setAiError("");
    try {
      const resp = await fetch(
        buildApiUrl(`/ai-review/events/${encodeURIComponent(selected.event_id)}/evaluate`),
        { method: "POST" },
      );
      const data = await resp.json();
      if (!resp.ok) {
        setAiError(`AI check failed (${resp.status}): ${data.detail ?? "error"}`);
        return;
      }
      setAiHistory((prev) => [...prev, data]);
    } catch (e) {
      setAiError(`Network error: ${String(e)}`);
    } finally {
      setAiLoading(false);
    }
  };

  const submitDecision = async (
    action: "APPROVE" | "REJECT" | "REQUEST_MORE_EVIDENCE" | "MARK_CONFLICTED" | "REQUEST_CORRECTION",
  ) => {
    if (!selected) return;
    if (!authToken.trim()) {
      setMessage("Authenticated Bearer JWT token required to submit a human review decision.");
      return;
    }
    if (reason.trim().length < 3) {
      setMessage("Please enter a meaningful reviewer reason (minimum 3 characters).");
      return;
    }
    setMessage("");
    try {
      const resp = await fetch(
        buildApiUrl(`/membership-review/events/${encodeURIComponent(selected.event_id)}/decision`),
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${authToken.trim()}`,
          },
          body: JSON.stringify({
            action,
            reason: reason.trim(),
            evidence_inspected: evidenceConfirmed,
          }),
        },
      );
      const data = await resp.json();
      if (!resp.ok) {
        setMessage(`Error (${resp.status}): ${data.detail ?? "Decision rejected"}`);
        return;
      }
      setMessage(`Recorded ${data.decision} for ${data.event_id} (version ${data.decision_version}).`);
      setReason("");
      setEvidenceConfirmed(false);
      loadData();
    } catch (e) {
      setMessage(`Network error: ${String(e)}`);
    }
  };

  return (
    <div style={{ padding: "1rem", color: "#e5e7eb" }}>
      <h2 style={{ marginBottom: "0.5rem" }}>Historical Nifty 500 Membership Review</h2>
      <p style={{ fontSize: "0.85rem", color: "#9ca3af", marginBottom: "1rem" }}>
        AUTOMATED VALIDATION is strictly separate from HUMAN REVIEW DECISION. No events are auto-approved.
      </p>

      {stats && (
        <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap", marginBottom: "1rem" }}>
          <div>Total Events: <strong>{stats.total_events}</strong></div>
          <div>Pending: <strong>{stats.by_review_status.PENDING_REVIEW ?? 0}</strong></div>
          <div>Approved: <strong>{stats.by_review_status.APPROVED ?? 0}</strong></div>
          <div>Rejected: <strong>{stats.by_review_status.REJECTED ?? 0}</strong></div>
          <div>Conflicted: <strong>{stats.by_review_status.CONFLICTED ?? 0}</strong></div>
          <div>DB States: <strong>{stats.persisted_event_states_count}</strong></div>
        </div>
      )}

      <div style={{ display: "flex", gap: "0.75rem", marginBottom: "1rem", alignItems: "center", flexWrap: "wrap" }}>
        <label>
          Year:{" "}
          <input
            value={yearFilter}
            onChange={(e) => { setYearFilter(e.target.value); setOffset(0); }}
            placeholder="2024"
            style={{ padding: "0.25rem 0.5rem", width: "80px" }}
          />
        </label>
        <label>
          Search:{" "}
          <input
            value={search}
            onChange={(e) => { setSearch(e.target.value); setOffset(0); }}
            placeholder="Symbol / ISIN / ID"
            style={{ padding: "0.25rem 0.5rem", width: "170px" }}
          />
        </label>
        <label>
          Reviewer JWT:{" "}
          <input
            type="password"
            value={authToken}
            onChange={(e) => setAuthToken(e.target.value)}
            placeholder="Bearer token"
            style={{ padding: "0.25rem 0.5rem", width: "200px" }}
          />
        </label>
        <button onClick={() => setOffset(Math.max(0, offset - pageSize))} disabled={offset === 0}>Prev</button>
        <span>Offset {offset}</span>
        <button onClick={() => setOffset(offset + pageSize)} disabled={events.length < pageSize}>Next</button>
      </div>

      {message && (
        <div style={{ padding: "0.5rem", marginBottom: "1rem", border: "1px solid #4b5563" }}>
          {message}
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
        <div style={{ maxHeight: "460px", overflowY: "auto", border: "1px solid #374151", padding: "0.5rem" }}>
          {events.map((ev) => (
            <div
              key={ev.event_id}
              onClick={() => setSelected(ev)}
              style={{
                padding: "0.4rem",
                cursor: "pointer",
                borderBottom: "1px solid #1f2937",
                background: selected?.event_id === ev.event_id ? "#1f2937" : "transparent",
              }}
            >
              <strong>{ev.symbol}</strong> ({ev.event_type}) — {ev.effective_date} [{ev.review_status}]
              <span style={{ marginLeft: "0.5rem", fontSize: "0.75rem", color: ev.sha256 ? "#34d399" : "#f87171" }}>
                {ev.sha256 ? "SHA256" : "NO-HASH"}
              </span>
            </div>
          ))}
        </div>

        <div style={{ border: "1px solid #374151", padding: "0.75rem" }}>
          {selected ? (
            <>
              <h3>{selected.event_id}</h3>
              <p>Symbol: <strong>{selected.symbol}</strong> | ISIN: <strong>{selected.isin}</strong></p>
              <p>Type: {selected.event_type} | Effective: {selected.effective_date}</p>
              <p>Source: <code>{selected.source_document || "N/A"}</code></p>
              <p style={{ wordBreak: "break-all", fontSize: "0.8rem" }}>
                SHA-256: <code>{selected.sha256 || "MISSING"}</code>
              </p>
              {diskCheck && (
                <div
                  style={{
                    margin: "0.45rem 0 0.65rem",
                    padding: "0.45rem 0.6rem",
                    fontSize: "0.78rem",
                    borderRadius: "4px",
                    border: `1px solid ${diskCheck.sha256_verified ? "rgba(38,166,154,0.45)" : "rgba(245,158,11,0.45)"}`,
                    background: diskCheck.sha256_verified ? "rgba(38,166,154,0.08)" : "rgba(245,158,11,0.08)",
                  }}
                >
                  <div>
                    <strong>Disk Evidence Check:</strong>{" "}
                    <span className={diskCheck.sha256_verified ? "text-green" : "text-amber"}>
                      {diskCheck.status}
                    </span>
                    {diskCheck.match_method ? ` (${diskCheck.match_method})` : ""}
                  </div>
                  {diskCheck.relative_path && (
                    <div style={{ wordBreak: "break-all", marginTop: "0.2rem" }}>
                      File: <code>{diskCheck.relative_path}</code>{" "}
                      {diskCheck.file_size_bytes ? `(${diskCheck.file_size_bytes.toLocaleString("en-IN")} bytes)` : ""}
                    </div>
                  )}
                </div>
              )}
              <p>Automated Evidence: {selected.evidence_status} | Priority: {selected.priority}</p>
              <p>Human Review Status: <strong>{selected.review_status}</strong></p>
              <textarea
                rows={3}
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                placeholder="Explicit reviewer rationale (required)"
                style={{ width: "100%", marginTop: "0.5rem", padding: "0.4rem" }}
              />
              <label style={{ display: "block", margin: "0.5rem 0" }}>
                <input
                  type="checkbox"
                  checked={evidenceConfirmed}
                  onChange={(e) => setEvidenceConfirmed(e.target.checked)}
                />{" "}
                I have inspected the primary official evidence for this event.
              </label>
              <div style={{ display: "flex", gap: "0.4rem", flexWrap: "wrap", marginBottom: "0.75rem" }}>
                <button onClick={() => submitDecision("APPROVE")}>Approve</button>
                <button onClick={() => submitDecision("REJECT")}>Reject</button>
                <button onClick={() => submitDecision("REQUEST_MORE_EVIDENCE")}>Request Evidence</button>
                <button onClick={() => submitDecision("MARK_CONFLICTED")}>Mark Conflicted</button>
                <button onClick={() => submitDecision("REQUEST_CORRECTION")}>Request Correction</button>
              </div>
              <div style={{ borderTop: "1px solid #374151", paddingTop: "0.5rem" }}>
                <strong>Inline Review History ({history.length})</strong>
                {history.length === 0 ? (
                  <p style={{ fontSize: "0.85rem", color: "#9ca3af" }}>No human decisions recorded yet.</p>
                ) : (
                  history.map((h) => (
                    <div key={h.id} style={{ fontSize: "0.8rem", marginTop: "0.3rem" }}>
                      v{h.decision_version}: <strong>{h.decision}</strong> by {h.reviewer_user_id} — {h.reviewer_reason}
                    </div>
                  ))
                )}
              </div>

              <div style={{ borderTop: "1px solid #4b5563", marginTop: "0.75rem", paddingTop: "0.5rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong>AI Evidence Check (RULE_BASED_BASELINE — NOT a Human Decision)</strong>
                  <button onClick={runAiCheck} disabled={aiLoading}>
                    {aiLoading ? "Evaluating..." : "Run Rule-Based Check"}
                  </button>
                </div>
                {aiError && <p style={{ fontSize: "0.8rem", color: "#f87171" }}>{aiError}</p>}
                {aiHistory.length === 0 ? (
                  <p style={{ fontSize: "0.8rem", color: "#9ca3af" }}>
                    No automated evaluation recorded yet (NOT_EVALUATED).
                  </p>
                ) : (
                  aiHistory.map((a) => (
                    <div key={a.recommendation_id} style={{ fontSize: "0.8rem", marginTop: "0.35rem", padding: "0.35rem", border: "1px solid #374151" }}>
                      <div>
                        <strong>{a.recommendation}</strong> ({Math.round(a.confidence * 100)}%) — <code>{a.evaluator_mode}</code> — {a.evaluated_at_utc}
                      </div>
                      <div>{a.explanation}</div>
                      {a.corporate_action_note && <div style={{ color: "#fbbf24" }}>{a.corporate_action_note}</div>}
                    </div>
                  ))
                )}
              </div>
            </>
          ) : (
            <p style={{ color: "#9ca3af" }}>Select an event from the queue to inspect and record a decision.</p>
          )}
        </div>
      </div>
    </div>
  );
}
