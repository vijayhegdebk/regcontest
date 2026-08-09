import React, { useState } from "react";
import { PageHead, Bar, Badge, Callout } from "../lib/ui.jsx";
import real from "../data/model_comparison_real.json";
import synth from "../data/model_comparison_synth.json";

export default function Models() {
  const [which, setWhich] = useState("real");
  const data = which === "real" ? real : synth;
  const models = data.models || [];

  const auc = (m) => m.auc ?? 0;
  const gap = real.models && real.models.length >= 3
    ? (real.models[1].auc - real.models[2].auc) : null;

  const monBadge = (s) =>
    /yes/i.test(s) ? <Badge tone="ok">monotone ✓</Badge>
      : /no/i.test(s) ? <Badge tone="bad">non-monotone</Badge>
        : <Badge tone="mut">{s}</Badge>;

  return (
    <div>
      <PageHead eyebrow="Results" title="Model Comparison — Axis A"
        lead="Logistic Regression vs XGBoost (unconstrained) vs XGBoost (monotone), all on the same 5 monotone features. The contribution is not a better credit model — it is a governable one."
        right={
          <div className="seg">
            <button className={which === "real" ? "on" : ""} onClick={() => setWhich("real")}>Real Kaggle</button>
            <button className={which === "synth" ? "on" : ""} onClick={() => setWhich("synth")}>Synthetic</button>
          </div>
        } />

      {gap != null && (
        <Callout tone="accent">
          <strong>Monotonicity costs ≈ {gap.toFixed(3)} AUC points on real data</strong>{" "}
          ({real.models[1].auc.toFixed(4)} unconstrained → {real.models[2].auc.toFixed(4)} monotone). The unconstrained
          model is more accurate but empirically non-monotone, so it cannot support the model-free re-decision theorem.
        </Callout>
      )}

      <div className="card" style={{ marginTop: 22 }}>
        <div className="card-head">
          <h3>{which === "real" ? "Real Kaggle data (real loan_status)" : "Synthetic v2 data"}</h3>
          <span className="muted" style={{ fontSize: 13 }}>n = {data.n} · test {data.n_test} · approval {data.approval_rate}</span>
        </div>
        <div className="card-pad">
          <div className="muted" style={{ fontSize: 12.5, fontWeight: 700, textTransform: "uppercase", letterSpacing: ".04em", marginBottom: 8 }}>AUC</div>
          {models.map((m) => (
            <Bar key={m.model} label={m.model.replace(" <- chosen", "")} value={auc(m)} max={1} display={auc(m).toFixed(4)}
              tone={/monotone/i.test(m.model) ? "green" : /unconstrained/i.test(m.model) ? undefined : "amber"} />
          ))}
          <div className="muted" style={{ fontSize: 12.5, fontWeight: 700, textTransform: "uppercase", letterSpacing: ".04em", margin: "18px 0 8px" }}>KS</div>
          {models.map((m) => (
            <Bar key={m.model + "ks"} label={m.model.replace(" <- chosen", "")} value={m.ks ?? 0} max={1} display={(m.ks ?? 0).toFixed(4)} />
          ))}
        </div>
      </div>

      <div className="table-wrap" style={{ marginTop: 22 }}>
        <table className="table">
          <thead><tr><th>Model</th><th className="num">AUC</th><th className="num">KS</th><th style={{ textAlign: "right" }}>Constraint</th></tr></thead>
          <tbody>
            {models.map((m) => {
              const chosen = /chosen/.test(m.model);
              return (
                <tr key={m.model}>
                  <td style={{ fontWeight: chosen ? 700 : 500, color: chosen ? "var(--ink)" : "var(--ink-2)" }}>
                    {m.model.replace(" <- chosen", "")}{chosen ? <Badge tone="acc" >chosen</Badge> : null}
                  </td>
                  <td className="num">{auc(m).toFixed(4)}</td>
                  <td className="num">{(m.ks ?? 0).toFixed(4)}</td>
                  <td style={{ textAlign: "right" }}>{monBadge(m.monotone || "")}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="card-note" style={{ marginTop: 18, border: "1px solid var(--border)", borderRadius: "var(--r)" }}>
        On synthetic data the three models nearly tie — which is why the credible comparison is reported on real data.
        Absolute AUCs are high (the Kaggle set is CIBIL-dominated); the <strong>gap between models</strong> is the result.
      </div>
    </div>
  );
}
