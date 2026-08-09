// pages/manifests.jsx — Use-case manifests list & detail (shows the platform abstraction)

function ManifestsPage({ onNav }) {
  const manifests = window.RC_DATA.MANIFESTS;
  const [pick, setPick] = React.useState(manifests[0].id);
  const m = manifests.find((x) => x.id === pick);

  return (
    <div className="page">
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Manifests · per-use-case configuration</span>
          <h1>Each use case <em>declares</em> its decision contract.</h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-3)", marginTop: 6 }}>
            inputs · model binding · policy bundle · regulation · counterfactual strategy
          </div>
        </div>
        <div className="page-h-r">
          <button className="btn btn-soft">+ new manifest</button>
        </div>
      </div>

      <div className="grid-2" style={{ alignItems: "flex-start", gap: 20 }}>
        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">Registered · {manifests.length}</div>
              <h3>Use cases</h3>
            </div>
          </div>
          <div style={{ display: "flex", flexDirection: "column" }}>
            {manifests.map((x) => (
              <div
                key={x.id}
                onClick={() => setPick(x.id)}
                style={{
                  padding: "14px 18px",
                  borderBottom: "1px solid var(--rule-soft)",
                  cursor: "default",
                  background: pick === x.id ? "var(--ochre-soft)" : "transparent",
                  boxShadow: pick === x.id ? "inset 2px 0 0 var(--ochre)" : "none",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                  <div style={{ fontFamily: "var(--display)", fontSize: 19, color: "var(--ink)" }}>{x.title}</div>
                  <span className={x.status === "live" ? "b b-app" : "b b-mut"}>{x.status}</span>
                </div>
                <div style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em", marginTop: 4 }}>
                  {x.id} · {x.owner}
                </div>
                <div style={{ display: "flex", gap: 14, marginTop: 8, fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)" }}>
                  <span>{(x.decisions_30d || 0).toLocaleString("en-IN")} decisions/30d</span>
                  {x.contest_rate !== null ? <span>· {(x.contest_rate * 100).toFixed(1)}% contested</span> : null}
                  {x.median_latency_ms !== null ? <span>· {x.median_latency_ms}ms p50</span> : null}
                </div>
              </div>
            ))}
          </div>
          <div style={{ padding: 14, background: "var(--bg-deep)", borderTop: "1px solid var(--rule)", fontSize: 12, color: "var(--ink-3)" }}>
            <strong style={{ color: "var(--ink)" }}>Platform claim.</strong> Manifests are the abstraction that lets RegContest
            generalise across decision types — the runtime stays the same, the manifest changes.
          </div>
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow ochre">{m.id}</div>
              <h3>{m.title}</h3>
            </div>
            <span className={m.status === "live" ? "b b-app" : "b b-mut"}>{m.status}</span>
          </div>
          <div className="card-b" style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
              {[
                ["Owner LOB", m.owner],
                ["Regulation", m.regulation],
                ["Model binding", m.model_binding],
                ["Policy bundle", m.policy_bundle],
              ].map(([k, v], i) => (
                <div key={i} style={{ borderTop: "1px solid var(--rule)", paddingTop: 8 }}>
                  <div className="eyebrow" style={{ marginBottom: 4 }}>{k}</div>
                  <div style={{ fontSize: 13.5, color: "var(--ink)", fontFamily: k === "Owner LOB" || k === "Regulation" ? "var(--sans)" : "var(--mono)" }}>{v}</div>
                </div>
              ))}
            </div>

            <div>
              <div className="eyebrow ochre">Declared inputs · {m.inputs.length}</div>
              <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 6 }}>
                {m.inputs.map((f) => (
                  <span key={f} className="pill" style={{ fontFamily: "var(--mono)", textTransform: "none", letterSpacing: 0 }}>{f}</span>
                ))}
              </div>
            </div>

            <div>
              <div className="eyebrow ochre">YAML — manifest snippet</div>
              <div className="codeblock" style={{ marginTop: 8, fontSize: 11 }}>{`use_case_id: ${m.id}
manifest_version: ${m.id === "personal_loan_in_v1" ? "uc-personal-loan-v3" : "uc-card-mc-v0"}
owner: "${m.owner}"
regulation:
  anchor: "${m.regulation}"
  clauses: [§6.1, §6.2, §6.3, §6.4, §6.5]
model:
  binding: "${m.model_binding}"
policy:
  bundle: "${m.policy_bundle}"
inputs:
${m.inputs.map((f) => "  - " + f).join("\n")}
counterfactuals:
  generator: "DiCE-XGB"
  max_alternatives: 3
  actionability_filter: true
  temporal_validity_default: "60d"
appeal_path:
  escalation: manual_review_after_2_failures
  escalation_sla_hours: 48`}</div>
            </div>

            <div style={{ display: "flex", gap: 8, paddingTop: 8, borderTop: "1px solid var(--rule)" }}>
              <button className="btn btn-soft">edit manifest</button>
              <button className="btn btn-soft" onClick={() => onNav("policies", m.policy_bundle)}>open bound policy →</button>
              <button className="btn btn-soft" onClick={() => onNav("decisions")}>recent decisions →</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

window.ManifestsPage = ManifestsPage;
