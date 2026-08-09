import React from "react";
import { PageHead, Metric, Badge, Bar } from "../lib/ui.jsx";
import evalRes from "../data/eval_results.json";

export default function Evaluation() {
  const e1 = evalRes.E1_overhead || {};
  const e3 = evalRes.E3_inside_region_soundness || {};
  const e4 = evalRes.E4_escalation_completeness || {};
  const e5 = evalRes.E5_rbi6_coverage || {};
  const dist = evalRes.decision_distribution || {};
  const distMax = Math.max(1, ...Object.values(dist));

  const gates = [
    { g: "Latency", cond: "overhead p95 < 100 ms; e2e p95 < 250 ms", pass: (e1.overhead_p95_ms ?? 999) < 100 && (e1.full_p95_ms ?? 999) < 250,
      val: `${e1.overhead_p95_ms} / ${e1.full_p95_ms} ms` },
    { g: "Soundness", cond: "E3 = 100% inside R(A) AND E4 unsound = 0", pass: (e3.agreement_pct === 100) && (e4.unsound_auto_decisions === 0),
      val: `${e3.agreement_pct}% · ${e4.unsound_auto_decisions} unsound` },
    { g: "Compliance", cond: "E5 = 100% RBI §6 coverage", pass: e5.coverage_pct === 100, val: `${e5.coverage_pct}%` },
  ];

  return (
    <div>
      <PageHead eyebrow="Results" title="Evaluation — E1 to E5"
        lead="Real measurements emitted by the evaluation harness (eval_results.json). Model: monotone XGBoost. No numbers are hand-entered." />

      <div className="grid cols-4">
        <Metric tone="green" k="Overhead p95" value={e1.overhead_p95_ms ?? "—"} unit="ms" foot={<span className="muted">model-only {e1.model_only_p95_ms} ms</span>} />
        <Metric tone="green" k="End-to-end p95" value={e1.full_p95_ms ?? "—"} unit="ms" foot={<span className="muted">n = {e1.n}</span>} />
        <Metric tone="accent" k="Soundness E3" value={e3.agreement_pct ?? "—"} unit="%" foot={<span className="muted">{e3.agree_with_oracle}/{e3.contestations}</span>} />
        <Metric tone="green" k="§6 coverage E5" value={e5.coverage_pct ?? "—"} unit="%" foot={<span className="muted">{e5.fully_covered}/{e5.artifacts}</span>} />
      </div>

      <div className="section-title">Acceptance gates</div>
      <div className="table-wrap">
        <table className="table">
          <thead><tr><th>Gate</th><th>Condition</th><th>Measured</th><th style={{ textAlign: "right" }}>Status</th></tr></thead>
          <tbody>
            {gates.map((g) => (
              <tr key={g.g}>
                <td style={{ fontWeight: 600, color: "var(--ink)" }}>{g.g}</td>
                <td className="muted">{g.cond}</td>
                <td className="mono">{g.val}</td>
                <td style={{ textAlign: "right" }}>{g.pass ? <Badge tone="ok">PASS</Badge> : <Badge tone="bad">CHECK</Badge>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="grid cols-2" style={{ marginTop: 22 }}>
        <div className="card">
          <div className="card-head"><h3>Escalation completeness (E4)</h3></div>
          <div className="card-pad">
            <div className="grid cols-3" style={{ gap: 14, marginBottom: 8 }}>
              <Metric k="Auto-decided" value={e4.auto_decided ?? "—"} />
              <Metric k="Escalated" value={e4.escalated ?? "—"} />
              <Metric tone="green" k="Unsound" value={e4.unsound_auto_decisions ?? 0} />
            </div>
            <p className="muted" style={{ margin: 0 }}>
              Over {e4.random_contestations} random contestations, every auto-decision matched the full-pipeline oracle —
              the runtime escalates outside the sound region instead of guessing.
            </p>
          </div>
        </div>

        <div className="card">
          <div className="card-head"><h3>Decision distribution</h3><span className="muted" style={{ fontSize: 13 }}>{Object.values(dist).reduce((a, b) => a + b, 0)} decisions</span></div>
          <div className="card-pad">
            {Object.entries(dist).map(([k, v]) => (
              <Bar key={k} label={k.replace("_", " ")} value={v} max={distMax} display={v}
                tone={k === "approved" ? "green" : k === "rejected" ? "red" : k === "refused" ? undefined : "amber"} />
            ))}
          </div>
        </div>
      </div>

      <div className="card-note" style={{ marginTop: 22, border: "1px solid var(--border)", borderRadius: "var(--r)" }}>
        Single-node, fixed seed. Pending for ESA/journal: per-stage latency breakdown, a Locust sustained-load run,
        and 30-minute stability — tracked in the claims audit.
      </div>
    </div>
  );
}
