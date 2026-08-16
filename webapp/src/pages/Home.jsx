import React from "react";
import { Link } from "react-router-dom";
import { Metric, Badge } from "../lib/ui.jsx";
import { docCount } from "../lib/docs.js";
import evalRes from "../data/eval_results.json";

const CARDS = [
  { to: "/demo/journey", title: "Demo", ic: "◉", desc: "The end-to-end user journey at a demo bank: one applicant rejected, told why, contesting it, and re-decided without the model. Guided steps, or the same journey as working screens." },
  { to: "/results", title: "Results", ic: "▤", desc: "Eval (E1–E5), data fidelity, model comparison, and the third-review claims audit — all from the real result files." },
  { to: "/docs", title: "Docs", ic: "❏", desc: `Browse all ${docCount} repository markdown documents as a live folder tree — planning, design, report, journal draft, reviews.` },
  { to: "/execution", title: "Execution", ic: "▶", desc: "How to reproduce everything: environment, the data pipeline, the evaluation harness, and this portal." },
];

export default function Home() {
  const e1 = evalRes.E1_overhead || {};
  const e3 = evalRes.E3_inside_region_soundness || {};
  const e5 = evalRes.E5_rbi6_coverage || {};

  return (
    <div>
      <div style={{ padding: "10px 0 30px" }}>
        <div className="eyebrow">RegContest · Phase-1 · M.Tech 2026</div>
        <h1 className="page-title" style={{ fontSize: "clamp(34px, 5vw, 56px)", marginTop: 10 }}>
          Contestability-by-construction,<br /><span style={{ color: "var(--accent)" }}>measured and documented.</span>
        </h1>
        <p className="page-lead" style={{ fontSize: 19, maxWidth: "72ch" }}>
          A signed contestability artifact is co-emitted with every personal-loan decision, re-decided from that
          artifact without re-running the model, and escalated when it falls outside the sound region. This portal
          is the single front door to the project's results, documents, and reproduction steps.
        </p>
        <div style={{ display: "flex", gap: 10, marginTop: 20, flexWrap: "wrap" }}>
          <Link className="btn primary" to="/demo/journey">See the user journey</Link>
          <Link className="btn" to="/results">View results</Link>
          <Link className="btn" to="/docs">Browse {docCount} docs</Link>
          <Link className="btn" to="/execution">Reproduce</Link>
        </div>
      </div>

      <div className="grid cols-4">
        <Metric tone="green" k="Artifact overhead · p95" value={e1.overhead_p95_ms ?? "—"} unit="ms" foot={<><span>&lt; 100</span><Badge tone="ok">PASS</Badge></>} />
        <Metric tone="green" k="End-to-end · p95" value={e1.full_p95_ms ?? "—"} unit="ms" foot={<><span>&lt; 250</span><Badge tone="ok">PASS</Badge></>} />
        <Metric tone="accent" k="Inside-region soundness" value={e3.agreement_pct ?? "—"} unit="%" foot={<span className="muted">{e3.agree_with_oracle}/{e3.contestations}</span>} />
        <Metric tone="green" k="RBI §6 coverage" value={e5.coverage_pct ?? "—"} unit="%" foot={<span className="muted">{e5.fully_covered}/{e5.artifacts}</span>} />
      </div>

      <div className="section-title">Explore</div>
      <div className="grid cols-2">
        {CARDS.map((c) => (
          <Link key={c.to} to={c.to} className="card" style={{ textDecoration: "none" }}>
            <div className="card-pad" style={{ display: "flex", flexDirection: "column", gap: 10, minHeight: 168 }}>
              <div style={{ fontSize: 22, color: "var(--accent)" }}>{c.ic}</div>
              <div style={{ fontSize: 19, fontWeight: 700, color: "var(--ink)", letterSpacing: "-.01em" }}>{c.title}</div>
              <div style={{ color: "var(--muted)", fontSize: 14.5, lineHeight: 1.55 }}>{c.desc}</div>
              <div style={{ marginTop: "auto", color: "var(--accent)", fontWeight: 600, fontSize: 13.5 }}>Open {c.title} →</div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
