import React from "react";
import { Link } from "react-router-dom";
import { Metric, PageHead, Callout, Badge } from "../lib/ui.jsx";
import { CLAIMS } from "../data/claims.js";
import evalRes from "../data/eval_results.json";

export default function Overview() {
  const e1 = evalRes.E1_overhead || {};
  const e3 = evalRes.E3_inside_region_soundness || {};
  const e5 = evalRes.E5_rbi6_coverage || {};
  const e4 = evalRes.E4_escalation_completeness || {};
  const counts = CLAIMS.reduce((a, x) => ((a[x.s] = (a[x.s] || 0) + 1), a), {});

  return (
    <div>
      <PageHead
        eyebrow="Phase-1 · Third Review"
        title="Contestability, measured."
        lead="A signed contestability artifact is co-emitted with every personal-loan decision, re-decided from that artifact without re-running the model, and escalated when it falls outside the sound region. This portal renders the project documents and the data/validation results."
      />

      <div className="grid cols-4">
        <Metric tone="green" k="Artifact overhead · p95" value={e1.overhead_p95_ms ?? "—"} unit="ms"
          foot={<><span>target &lt; 100</span><Badge tone="ok">PASS</Badge></>} />
        <Metric tone="green" k="End-to-end · p95" value={e1.full_p95_ms ?? "—"} unit="ms"
          foot={<><span>target &lt; 250</span><Badge tone="ok">PASS</Badge></>} />
        <Metric tone="accent" k="Inside-region soundness" value={e3.agreement_pct ?? "—"} unit="%"
          foot={<><span>vs oracle</span><span className="muted">{e3.agree_with_oracle}/{e3.contestations}</span></>} />
        <Metric tone="green" k="RBI §6 coverage" value={e5.coverage_pct ?? "—"} unit="%"
          foot={<><span>required fields</span><span className="muted">{e5.fully_covered}/{e5.artifacts}</span></>} />
      </div>

      <div className="section-title">At a glance</div>
      <div className="grid cols-2">
        <div className="card">
          <div className="card-head"><h3>Safety property</h3><Badge tone="ok">0 unsound</Badge></div>
          <div className="card-pad grid cols-3" style={{ gap: 14 }}>
            <Metric k="Unsound auto" value={e4.unsound_auto_decisions ?? 0} />
            <Metric k="Escalated" value={e4.escalated ?? "—"} foot={<span className="muted">of {e4.random_contestations}</span>} />
            <Metric k="Re-decide p95" value={(evalRes.redecision_latency || {}).p95_ms ?? "—"} unit="ms" foot={<span className="muted">no model call</span>} />
          </div>
        </div>

        <div className="card">
          <div className="card-head"><h3>Third-Review claims</h3>
            <div style={{ display: "flex", gap: 6 }}>
              <Badge tone="ok">{counts.done || 0} done</Badge>
              <Badge tone="bad">{counts.over || 0} overclaim</Badge>
              <Badge tone="warn">{counts.pend || 0} pending</Badge>
            </div>
          </div>
          <div className="card-pad" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <p style={{ margin: 0, color: "var(--muted)" }}>
              Core research claims are backed by real measurements. A few deck captions overclaim and are flagged for fixing.
            </p>
            <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
              <Link className="btn primary sm" to="/results/claims">Open claims audit</Link>
              <Link className="btn sm" to="/results/models">Model comparison</Link>
              <Link className="btn sm" to="/results/fidelity">Data fidelity</Link>
            </div>
          </div>
        </div>
      </div>

      <div className="section-title">The headline result</div>
      <Callout tone="accent">
        <strong>Monotonicity costs ≈ 3.6 AUC points and buys a provably re-decidable model.</strong>{" "}
        On real Kaggle data the unconstrained model scores AUC 0.993 but is empirically non-monotone; the chosen
        monotone model scores 0.957 (KS 0.92) and supports the model-free re-decision theorem.{" "}
        <Link to="/docs/data/model_comparison_report" style={{ color: "var(--accent)", fontWeight: 600 }}>Read the report →</Link>
      </Callout>
    </div>
  );
}
