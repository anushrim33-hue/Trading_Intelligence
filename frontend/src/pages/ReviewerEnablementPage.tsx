import { useEffect, useState } from "react";
import { BookOpen, CheckCircle2, ClipboardCheck, GraduationCap, History, ShieldAlert } from "lucide-react";
import { buildApiUrl } from "../config/env";

type EnablementTab = "lessons" | "guide" | "cases" | "simulator" | "history";
type PracticeCls = "SUPPORTED" | "CONTRADICTED" | "INSUFFICIENT_EVIDENCE" | "CONFLICTING_EVIDENCE";

export function ReviewerEnablementPage() {
  const [tab, setTab] = useState<EnablementTab>("lessons");
  const [lessons, setLessons] = useState<any[]>([]);
  const [guide, setGuide] = useState<any[]>([]);
  const [cases, setCases] = useState<any[]>([]);
  const [history, setHistory] = useState<any[]>([]);
  const [selectedCaseId, setSelectedCaseId] = useState<string>("");
  const [selectedCls, setSelectedCls] = useState<PracticeCls>("SUPPORTED");
  const [rationale, setRationale] = useState("");
  const [checkedDocs, setCheckedDocs] = useState<string[]>([]);
  const [authToken, setAuthToken] = useState("");
  const [feedback, setFeedback] = useState<any>(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadHistory = (tokenOverride?: string) => {
    const tok = (tokenOverride ?? authToken).trim();
    if (!tok) {
      setHistory([]);
      return;
    }
    fetch(buildApiUrl("/practice/history"), {
      headers: { Authorization: `Bearer ${tok}` },
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setHistory(d?.items ?? []))
      .catch(() => setHistory([]));
  };

  useEffect(() => {
    Promise.all([
      fetch(buildApiUrl("/practice/lessons")).then((r) => r.json()),
      fetch(buildApiUrl("/practice/evidence-guide")).then((r) => r.json()),
      fetch(buildApiUrl("/practice/cases")).then((r) => r.json()),
    ])
      .then(([l, g, c]) => {
        setLessons(l.items ?? []);
        setGuide(g.items ?? []);
        const cs = c.items ?? [];
        setCases(cs);
        if (cs.length > 0) setSelectedCaseId(cs[0].case_id);
      })
      .catch((e) => setError(String(e)));
  }, []);

  useEffect(() => {
    loadHistory(authToken);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authToken]);

  const activeCase = cases.find((c) => c.case_id === selectedCaseId) ?? null;

  const toggleDoc = (docId: string) => {
    setCheckedDocs((prev) => (prev.includes(docId) ? prev.filter((x) => x !== docId) : [...prev, docId]));
  };

  const handleSelectCase = (id: string) => {
    setSelectedCaseId(id);
    setCheckedDocs([]);
    setRationale("");
    setFeedback(null);
    setError("");
  };

  const handleSubmit = async () => {
    if (!activeCase) return;
    if (!authToken.trim()) {
      setError("Authenticated Bearer JWT token required to submit a practice decision.");
      return;
    }
    if (rationale.trim().length < 10) {
      setError("Please enter a rationale of at least 10 characters.");
      return;
    }
    if (checkedDocs.length === 0) {
      setError("Please check at least one evidence document you inspected.");
      return;
    }
    setSubmitting(true);
    setError("");
    setFeedback(null);
    try {
      const resp = await fetch(buildApiUrl(`/practice/cases/${encodeURIComponent(activeCase.case_id)}/submit`), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${authToken.trim()}`,
        },
        body: JSON.stringify({
          selected_classification: selectedCls,
          rationale: rationale.trim(),
          evidence_refs_inspected: checkedDocs,
        }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        setError(`Submission failed (${resp.status}): ${data.detail ?? "error"}`);
        return;
      }
      setFeedback(data);
      loadHistory();
    } catch (e) {
      setError(String(e));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="term-page">
      <div className="term-page-head">
        <div>
          <h1 className="page-title">Human Review Enablement Workspace</h1>
          <p className="page-subtitle">
            Educational training &amp; isolated practice sandbox — prepares reviewers before touching real Nifty 500 events
          </p>
        </div>
        <span className="badge badge-amber">
          <ShieldAlert size={12} /> PRACTICE DATA — NOT PRODUCTION EVIDENCE
        </span>
      </div>

      <div className="banner-warn">
        <GraduationCap size={15} />
        <span>
          <strong>100% Isolated Practice Mode:</strong> Submissions are saved only to a separate sandbox database (<code>practice_sandbox.sqlite</code>). No production membership events, AI checks, or corporate-action queues are ever modified.
        </span>
      </div>

      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
        {(
          [
            ["lessons", "Learning Centre"],
            ["guide", "Evidence Guide"],
            ["cases", "Practice Cases"],
            ["simulator", "Decision Simulator"],
            ["history", `Practice History (${history.length})`],
          ] as Array<[EnablementTab, string]>
        ).map(([id, label]) => (
          <button key={id} type="button" className={`btn btn-sm ${tab === id ? "btn-primary" : ""}`} onClick={() => setTab(id)}>
            {label}
          </button>
        ))}
      </div>

      {error && <div className="banner-err">{error}</div>}

      {tab === "lessons" && (
        <div className="grid-2">
          {lessons.map((l) => (
            <div key={l.lesson_id} className="panel">
              <div className="panel-header">
                <h2 className="panel-title">
                  <BookOpen size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
                  {l.title}
                </h2>
                <span className="badge badge-blue">BEGINNER</span>
              </div>
              <p style={{ fontSize: 12 }}><strong>What it means:</strong> {l.what_it_means}</p>
              <p style={{ fontSize: 12 }}><strong>Why it matters:</strong> {l.why_it_matters}</p>
              <p style={{ fontSize: 12 }} className="muted"><strong>Simple example:</strong> {l.example}</p>
              <div style={{ fontSize: 11.5, marginTop: 8 }}>
                <strong>Common mistakes:</strong>
                <ul style={{ margin: "4px 0 8px 18px" }}>
                  {l.common_mistakes.map((m: string) => <li key={m}>{m}</li>)}
                </ul>
                <strong>What to verify:</strong>
                <ul style={{ margin: "4px 0 0 18px" }}>
                  {l.what_to_verify.map((v: string) => <li key={v}>{v}</li>)}
                </ul>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === "guide" && (
        <div className="panel" style={{ padding: 0, overflow: "hidden" }}>
          <div className="table-wrap">
            <table className="dense-table">
              <thead>
                <tr>
                  <th>Evidence Source</th>
                  <th>What It Proves</th>
                  <th>What It Cannot Prove</th>
                  <th>Additional Evidence Needed</th>
                  <th>Common Mistake</th>
                </tr>
              </thead>
              <tbody>
                {guide.map((g) => (
                  <tr key={g.source}>
                    <td style={{ fontWeight: 600, whiteSpace: "normal", maxWidth: 190 }}>{g.source}</td>
                    <td style={{ whiteSpace: "normal", maxWidth: 230 }}>{g.proves}</td>
                    <td style={{ whiteSpace: "normal", maxWidth: 230 }} className="text-amber">{g.cannot_prove}</td>
                    <td style={{ whiteSpace: "normal", maxWidth: 210 }} className="muted">{g.additional_evidence}</td>
                    <td style={{ whiteSpace: "normal", maxWidth: 210 }} className="text-red">{g.common_mistake}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === "cases" && (
        <div className="grid-2">
          {cases.map((c) => (
            <div key={c.case_id} className="panel">
              <div className="panel-header">
                <h2 className="panel-title">{c.title}</h2>
                <span className="badge badge-amber">PRACTICE</span>
              </div>
              <p style={{ fontSize: 12 }}>{c.description}</p>
              <div className="kpi-foot" style={{ marginBottom: 8 }}>
                Evidence items: <strong>{c.evidence_packet.length}</strong> · Reference answer hidden until submitted.
              </div>
              <button
                type="button"
                className="btn btn-primary btn-sm"
                onClick={() => {
                  handleSelectCase(c.case_id);
                  setTab("simulator");
                }}
              >
                <ClipboardCheck size={12} /> Open in Decision Simulator
              </button>
            </div>
          ))}
        </div>
      )}

      {tab === "simulator" && activeCase && (
        <div className="grid-2">
          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">{activeCase.title}</h2>
              <select className="select" value={activeCase.case_id} onChange={(e) => handleSelectCase(e.target.value)}>
                {cases.map((c) => <option key={c.case_id} value={c.case_id}>{c.title}</option>)}
              </select>
            </div>
            <p style={{ fontSize: 12 }}>{activeCase.description}</p>
            <div style={{ marginTop: 10 }}>
              <div className="det-sec-title">EVIDENCE PACKET (CHECK INSPECTED ITEMS)</div>
              {activeCase.evidence_packet.map((doc: any) => (
                <label
                  key={doc.doc_id}
                  style={{ display: "block", padding: 8, marginBottom: 6, border: "1px solid var(--border)", borderRadius: 4, cursor: "pointer" }}
                >
                  <input type="checkbox" checked={checkedDocs.includes(doc.doc_id)} onChange={() => toggleDoc(doc.doc_id)} />{" "}
                  <strong className="mono">{doc.doc_id}</strong> — {doc.source_type}{" "}
                  <span className="badge badge-blue">{doc.strength}</span>
                  <div className="muted" style={{ fontSize: 11.5, marginTop: 4 }}>{doc.excerpt}</div>
                </label>
              ))}
            </div>
            <div style={{ marginTop: 10, fontSize: 11.5 }}>
              <strong>Questions to consider:</strong>
              <ul style={{ margin: "4px 0 0 18px" }}>
                {activeCase.questions.map((q: string) => <li key={q}>{q}</li>)}
              </ul>
            </div>
          </div>

          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">Submit Practice Classification</h2>
              <span className="badge badge-amber">SANDBOX ONLY</span>
            </div>
            <div className="field" style={{ marginBottom: 10 }}>
              <label>Learner Bearer JWT</label>
              <input type="password" className="input" value={authToken} onChange={(e) => setAuthToken(e.target.value)} placeholder="Bearer token" />
            </div>
            <div className="field" style={{ marginBottom: 10 }}>
              <label>Classification</label>
              <select className="select" value={selectedCls} onChange={(e) => setSelectedCls(e.target.value as PracticeCls)}>
                <option value="SUPPORTED">SUPPORTED</option>
                <option value="CONTRADICTED">CONTRADICTED</option>
                <option value="INSUFFICIENT_EVIDENCE">INSUFFICIENT_EVIDENCE</option>
                <option value="CONFLICTING_EVIDENCE">CONFLICTING_EVIDENCE</option>
              </select>
            </div>
            <div className="field" style={{ marginBottom: 10 }}>
              <label>Rationale (min 10 characters)</label>
              <textarea className="input" rows={4} value={rationale} onChange={(e) => setRationale(e.target.value)} placeholder="Explain what the evidence proves and does not prove..." />
            </div>
            <button type="button" className="btn btn-primary" onClick={handleSubmit} disabled={submitting}>
              <CheckCircle2 size={13} /> {submitting ? "Submitting..." : "Submit Practice Decision"}
            </button>

            {feedback && (
              <div className="panel" style={{ marginTop: 12, borderColor: feedback.is_match ? "var(--green)" : "var(--amber)" }}>
                <div style={{ fontWeight: 700, marginBottom: 4 }}>
                  Your Selection: <span className="mono">{feedback.selected_classification}</span> · Reference:{" "}
                  <span className="mono">{feedback.reference_classification}</span>
                </div>
                <div style={{ fontSize: 12 }}>{feedback.educational_feedback}</div>
              </div>
            )}
          </div>
        </div>
      )}

      {tab === "history" && (
        <div className="panel">
          <div className="panel-header">
            <h2 className="panel-title">
              <History size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
              Append-Only Practice History ({history.length})
            </h2>
            <span className="badge badge-blue">PRACTICE_SANDBOX_ONLY</span>
          </div>
          {history.length === 0 ? (
            <div className="empty-state">No practice submissions recorded yet.</div>
          ) : (
            <div className="table-wrap">
              <table className="dense-table">
                <thead>
                  <tr><th>ID</th><th>Case</th><th>Learner</th><th>Selected</th><th>Reference</th><th>Match</th><th>Rationale</th></tr>
                </thead>
                <tbody>
                  {history.map((h) => (
                    <tr key={h.submission_id}>
                      <td className="mono">{h.submission_id}</td>
                      <td className="mono">{h.case_id}</td>
                      <td className="mono">{h.learner_user_id}</td>
                      <td className="mono">{h.selected_classification}</td>
                      <td className="mono">{h.reference_classification}</td>
                      <td><span className={`badge ${h.is_match ? "badge-green" : "badge-amber"}`}>{h.is_match ? "MATCH" : "REVIEW"}</span></td>
                      <td style={{ whiteSpace: "normal", maxWidth: 280 }}>{h.rationale}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
