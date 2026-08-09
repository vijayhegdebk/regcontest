// pages/drift.jsx — Drift & Health observability

function MiniLine({ data, color = "var(--ink)", height = 80, threshold }) {
  if (!data || !data.length) return null;
  const W = 320, H = height;
  const max = Math.max(...data, threshold || 0);
  const min = Math.min(...data, 0);
  const range = max - min || 1;
  const pts = data.map((v, i) => {
    const x = (i / (data.length - 1)) * W;
    const y = H - 4 - ((v - min) / range) * (H - 10);
    return [x, y];
  });
  const linePath = pts.map(([x, y], i) => (i === 0 ? "M" : "L") + x.toFixed(1) + "," + y.toFixed(1)).join(" ");
  const tY = threshold != null ? H - 4 - ((threshold - min) / range) * (H - 10) : null;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" style={{ width: "100%", height }}>
      {tY !== null ? <line x1="0" x2={W} y1={tY} y2={tY} stroke="var(--red)" strokeDasharray="4 4" strokeWidth="1" /> : null}
      <path d={linePath} fill="none" stroke={color} strokeWidth="1.8" />
      {pts.map(([x, y], i) => <circle key={i} cx={x} cy={y} r="2" fill={color} />)}
    </svg>
  );
}

function DriftPage({ onNav }) {
  const s = window.RC_DATA.DRIFT_SERIES;
  return (
    <div className="page">
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Drift & Health · observability</span>
          <h1>Is the world still the world the <em>model</em> was trained on?</h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-3)", marginTop: 6 }}>
            Three signals · 14-day window · counterfactual validity is the v2 contribution
          </div>
        </div>
        <div className="page-h-r">
          <span className="pill amber"><span className="d"></span>1 amber signal</span>
        </div>
      </div>

      <div className="grid-3" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow ochre">v2 contribution · second-order</div>
              <h3>Counterfactual validity</h3>
            </div>
            <span className="b b-app">healthy</span>
          </div>
          <div className="card-b">
            <div style={{ fontFamily: "var(--display)", fontSize: 40, color: "var(--green)", lineHeight: 1 }}>91%</div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)", margin: "6px 0 14px" }}>
              of issued counterfactuals that re-validate today · alarm @ &lt;85%
            </div>
            <MiniLine data={s.cf_validity.map((v) => v * 100)} color="var(--green)" threshold={85} />
            <div style={{ fontSize: 12, color: "var(--ink-3)", marginTop: 12, lineHeight: 1.5 }}>
              A counterfactual is "still valid" if re-running its proposed inputs through today's model + policy
              still produces the predicted outcome.
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">RBI DL §6 bound</div>
              <h3>Policy relevance</h3>
            </div>
            <span className="b b-app">healthy</span>
          </div>
          <div className="card-b">
            <div style={{ fontFamily: "var(--display)", fontSize: 40, color: "var(--ochre)", lineHeight: 1 }}>96%</div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)", margin: "6px 0 14px" }}>
              of decisions where the bound policy was the binding constraint · alarm @ &lt;90%
            </div>
            <MiniLine data={s.policy_relevance.map((v) => v * 100)} color="var(--ochre)" threshold={90} />
            <div style={{ fontSize: 12, color: "var(--ink-3)", marginTop: 12, lineHeight: 1.5 }}>
              When this drops, the policy may no longer be the effective constraint — re-tune thresholds
              or amend the manifest.
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">credit-xgb-2026-04</div>
              <h3>Model PSI</h3>
            </div>
            <span className="b b-rev">approaching warn</span>
          </div>
          <div className="card-b">
            <div style={{ fontFamily: "var(--display)", fontSize: 40, color: "var(--amber)", lineHeight: 1 }}>0.13</div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)", margin: "6px 0 14px" }}>
              Population Stability Index · warn @ 0.15 · retrain @ 0.20
            </div>
            <MiniLine data={s.model_psi.map((v) => v * 500)} color="var(--amber)" threshold={75} />
            <div style={{ fontSize: 12, color: "var(--ink-3)", marginTop: 12, lineHeight: 1.5 }}>
              Trending toward the warn threshold over the last 14 days. CIBIL distribution shift in the
              applicant pool is the leading suspect.
            </div>
          </div>
        </div>
      </div>

      <div className="grid-2" style={{ gap: 20 }}>
        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">14d · 8 events</div>
              <h3>Recent health events</h3>
            </div>
          </div>
          <table className="tbl">
            <thead><tr><th>When</th><th>Signal</th><th>Event</th><th>Action</th></tr></thead>
            <tbody>
              {[
                ["May 14", "amber", "Model PSI crossed 0.10", "watch"],
                ["May 13", "amber", "CIBIL band 660–700 share +4.2pp", "noted"],
                ["May 11", "green", "Policy bundle pol-rbi-dl-v2 published", "deployed"],
                ["May 10", "amber", "CF validity dipped 92% → 91%", "watch"],
                ["May 09", "green", "Manifest uc-personal-loan-v3 deployed", "deployed"],
                ["May 07", "green", "Bench scenarios refreshed", "info"],
                ["May 04", "red",   "Three rejections from same FOIR cluster", "investigated"],
                ["May 02", "green", "Counterfactual generator DiCE-XGB upgrade", "deployed"],
              ].map(([when, sig, ev, act], i) => (
                <tr key={i}>
                  <td className="mono" style={{ color: "var(--ink-3)" }}>{when}</td>
                  <td><span className={"b " + (sig === "green" ? "b-app" : sig === "amber" ? "b-rev" : "b-rej")}>{sig}</span></td>
                  <td>{ev}</td>
                  <td><span className="b b-mut">{act}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow ochre">Latency budget · 100ms target</div>
              <h3>Artifact overhead — last 24h</h3>
            </div>
          </div>
          <div className="card-b">
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 14 }}>
              {[
                ["p50", "62 ms", "var(--green)"],
                ["p95", "84 ms", "var(--ochre)"],
                ["p99", "112 ms", "var(--red)"],
                ["max", "186 ms", "var(--red)"],
              ].map(([k, v, c], i) => (
                <div key={i} style={{ padding: 10, border: "1px solid var(--rule)", borderRadius: 2 }}>
                  <div className="eyebrow">{k}</div>
                  <div style={{ fontFamily: "var(--display)", fontSize: 26, color: c }}>{v}</div>
                </div>
              ))}
            </div>
            <div style={{ fontSize: 12, color: "var(--ink-3)", marginBottom: 12 }}>Per-stage breakdown of the median request</div>
            {[
              ["trace_collection", 8, "var(--ink-3)"],
              ["policy_evaluation", 18, "var(--ochre)"],
              ["counterfactual_gen", 22, "var(--blue)"],
              ["appeal_path_compose", 6, "var(--green)"],
              ["signing_+_archive", 8, "var(--ink-3)"],
            ].map(([k, v, c], i) => (
              <div key={i} style={{ marginBottom: 8 }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "var(--ink-3)", fontFamily: "var(--mono)", marginBottom: 4, letterSpacing: ".04em" }}>
                  <span>{k}</span>
                  <span>{v}ms</span>
                </div>
                <div style={{ height: 6, background: "var(--bg-deep)", borderRadius: 2, overflow: "hidden" }}>
                  <div style={{ height: "100%", width: (v / 30 * 100) + "%", background: c }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

window.DriftPage = DriftPage;
