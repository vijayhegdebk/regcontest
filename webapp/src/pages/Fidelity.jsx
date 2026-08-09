import React from "react";
import { PageHead, Badge, Bar, Callout, grade } from "../lib/ui.jsx";
import fid from "../data/fidelity_results.json";
import recal from "../data/recalibration_results.json";

const fmt = (n) => (typeof n === "number" ? n.toLocaleString("en-IN", { maximumFractionDigits: 0 }) : n);

export default function Fidelity() {
  const recalF = recal.features || [];
  const fidF = fid.features || [];
  const detail = (name) => fidF.find((f) => f.feature === name) || {};

  return (
    <div>
      <PageHead eyebrow="Results" title="Data Fidelity"
        lead="We don't assert that the synthetic data is correct — we measure it against the real Kaggle reference with a standard battery (mean, SD, SMD, KS, Wasserstein, KL/JS divergence) and recalibrate until divergence is negligible." />

      <div className="card">
        <div className="card-head"><h3>JS divergence — before vs after recalibration</h3>
          <span className="muted" style={{ fontSize: 13 }}>real n = {recal.real_n ?? fid.real_n ?? "—"}</span></div>
        <div className="card-pad" style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          {recalF.map((f) => (
            <div key={f.feature}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <strong style={{ color: "var(--ink)" }}>{f.feature}</strong>
                <span style={{ display: "flex", gap: 8 }}>{grade(f.grade_before)} → {grade(f.grade_after)}</span>
              </div>
              <Bar label="as-is" value={f.js_before} max={0.8} display={f.js_before?.toFixed(3)} tone="red" />
              <Bar label="recalibrated" value={f.js_after} max={0.8} display={f.js_after?.toFixed(3)} tone="green" />
            </div>
          ))}
        </div>
        <div className="card-note">
          JS in bits, lower is closer. Grades: &lt;0.05 excellent · &lt;0.10 good · &lt;0.25 moderate · ≥0.25 poor.
        </div>
      </div>

      <div className="section-title">As-is detail (synthetic vs real reference)</div>
      <div className="table-wrap">
        <table className="table">
          <thead><tr><th>Feature</th><th className="num">mean (real)</th><th className="num">mean (synth)</th><th className="num">SMD</th><th className="num">KS p</th><th className="num">JS</th><th style={{ textAlign: "right" }}>Grade</th></tr></thead>
          <tbody>
            {recalF.map((f) => {
              const d = detail(f.feature);
              const js = d.js_bits_logscale ?? d.js_bits;
              const g = d.js_grade_logscale ?? d.js_grade ?? f.grade_before;
              return (
                <tr key={f.feature}>
                  <td className="mono">{f.feature}</td>
                  <td className="num">{fmt(d.real?.mean ?? f.real_mean)}</td>
                  <td className="num">{fmt(d.synth?.mean ?? "—")}</td>
                  <td className="num">{d.smd ?? "—"}</td>
                  <td className="num">{d.ks_p != null ? d.ks_p.toExponential(1) : "—"}</td>
                  <td className="num">{js != null ? js.toFixed(3) : "—"}</td>
                  <td style={{ textAlign: "right" }}>{grade(g)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div style={{ marginTop: 22 }}>
        <Callout tone="accent">
          <strong>"Match this CSV" ≠ "correct".</strong> As-is the generator diverges from the Kaggle set — partly a
          regime difference (Kaggle = large asset-backed loans) and partly because that set's CIBIL is itself ~uniform
          (mean 600) while ours targets the real-world Indian average (~720). Fitting to a <em>named</em> reference
          collapses JS to ≤ 0.03 and KS no longer rejects — the statistically defensible fidelity claim.
        </Callout>
      </div>
    </div>
  );
}
