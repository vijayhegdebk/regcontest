// pages/artifact.jsx — single Contestability Artifact viewer (tabs over the 4 components + raw JSON)

const { useState, useMemo } = React;

function fmtINR(n) {
  if (typeof n !== "number") return n;
  return "₹" + n.toLocaleString("en-IN");
}

function DecisionBadge({ d }) {
  if (d === "approved") return <span className="b b-app">approved</span>;
  if (d === "rejected") return <span className="b b-rej">rejected</span>;
  return <span className="b b-rev">manual review</span>;
}

function ArtifactHeader({ artifact, onBack }) {
  return (
    <div className="art-h" style={{ background: "var(--paper)", padding: "18px 22px", borderBottom: "1px solid var(--rule)" }}>
      <div style={{ minWidth: 0 }}>
        <div className="eyebrow ochre" style={{ marginBottom: 4 }}>Contestability artifact · RC-FORMAT v{artifact.artifact_version}</div>
        <h4 style={{ fontFamily: "var(--display)", fontSize: 30, lineHeight: 1.05, margin: 0, fontWeight: 400, fontStyle: "italic", color: "var(--ink)" }}>
          {artifact.applicant_name}
        </h4>
        <div className="sub" style={{ marginTop: 6, fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-4)", letterSpacing: ".08em" }}>
          {artifact.decision_id} · {artifact.applicant_city} · {artifact.applicant_occupation}
        </div>
      </div>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", gap: 8 }}>
        <DecisionBadge d={artifact.decision} />
        <div style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em", textAlign: "right" }}>
          {new Date(artifact.issued_at).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" })}<br/>
          decision {artifact._meta.decision_ms}ms · artifact {artifact._meta.artifact_ms}ms
        </div>
        {onBack ? <button className="btn btn-soft" onClick={onBack}>← back to stream</button> : null}
      </div>
    </div>
  );
}

function MetaRow({ k, v, mono }) {
  return (
    <div className="art-row">
      <div className="k">{k}</div>
      <div className="v" style={mono ? { fontFamily: "var(--mono)", fontSize: 11.5 } : null}>{v}</div>
    </div>
  );
}

// Tab — Inputs & meta
function TabOverview({ artifact }) {
  const a = artifact;
  return (
    <div style={{ display: "grid", gridTemplateColumns: "1.1fr 1fr", gap: 0 }}>
      <div style={{ borderRight: "1px solid var(--rule)" }}>
        <div className="art-sec" style={{ borderTop: 0 }}>
          <div className="art-sec-h">Identity & timestamp</div>
        </div>
        <MetaRow k="decision_id" v={<strong>{a.decision_id}</strong>} mono />
        <MetaRow k="issued_at" v={new Date(a.issued_at).toISOString()} mono />
        <MetaRow k="subject_ref" v={a.subject_ref} mono />
        <MetaRow k="use_case_id" v={a.use_case_id} mono />

        <div className="art-sec">
          <div className="art-sec-h">Provenance — versions pinned</div>
        </div>
        <MetaRow k="manifest" v={a.manifest_version} mono />
        <MetaRow k="policy_bundle" v={a.policy_bundle_version} mono />
        <MetaRow k="model" v={a.model_version} mono />
        <MetaRow k="signature" v={<span style={{ wordBreak: "break-all" }}>{a.signature}</span>} mono />
      </div>
      <div>
        <div className="art-sec" style={{ borderTop: 0 }}>
          <div className="art-sec-h">Inputs — normalised features fed to the policy & model</div>
        </div>
        <MetaRow k="monthly_income" v={<strong>{fmtINR(a.inputs.monthly_income)}</strong>} />
        <MetaRow k="existing_emi_monthly" v={fmtINR(a.inputs.existing_emi_monthly)} />
        <MetaRow k="proposed_loan_emi" v={<span style={{ color: "var(--ink-3)" }}>{fmtINR(a.inputs.proposed_loan_emi)} <span style={{ color: "var(--ink-4)", fontSize: 10 }}>· derived</span></span>} />
        <MetaRow k="foir" v={<strong style={{ color: a.inputs.foir > 0.55 ? "var(--red)" : "var(--ink)" }}>{a.inputs.foir.toFixed(2)}</strong>} />
        <MetaRow k="cibil_score" v={<strong style={{ color: a.inputs.cibil_score < 700 ? "var(--amber)" : "var(--ink)" }}>{a.inputs.cibil_score}</strong>} />
        <MetaRow k="employment_tenure_years" v={a.inputs.employment_tenure_years.toFixed(1)} />
        <MetaRow k="requested_amount_inr" v={fmtINR(a.inputs.requested_amount_inr)} />
        <MetaRow k="requested_tenor_months" v={a.inputs.requested_tenor_months + " mo"} />

        <div className="art-sec">
          <div className="art-sec-h">Regulation mapping · RBI DL §6</div>
        </div>
        <div style={{ padding: "4px 18px 18px" }}>
          {Object.entries(a.regulation_mapping).map(([k, v]) => (
            <div key={k} style={{ display: "grid", gridTemplateColumns: "90px 1fr auto", gap: 12, padding: "6px 0", borderBottom: "1px dashed var(--rule-soft)", alignItems: "center", fontSize: 11.5 }}>
              <span style={{ fontFamily: "var(--mono)", color: "var(--ink-3)", letterSpacing: ".06em" }}>{k}</span>
              <span style={{ color: "var(--ink-2)", fontSize: 11, fontFamily: "var(--mono)" }}>{v.artifact_field}</span>
              <span className={v.satisfied ? "b b-app" : "b b-mut"}>{v.satisfied ? "✓ satisfied" : "—"}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// Tab — Bound policy clauses
function TabPolicy({ artifact }) {
  return (
    <div style={{ padding: 18 }}>
      <div style={{ marginBottom: 14, color: "var(--ink-3)", fontSize: 13, maxWidth: "72ch" }}>
        Bound clauses are the policy rules that <strong style={{ color: "var(--ink)" }}>actually constrained</strong> this decision —
        not a dump of every rule in the bundle. Hard-constraint violations are sufficient to flip the decision;
        soft-constraint violations contribute to a weighted score.
      </div>
      <table className="tbl">
        <thead>
          <tr>
            <th style={{ width: 200 }}>Clause</th>
            <th>Predicate</th>
            <th>Regulation</th>
            <th style={{ width: 100, textAlign: "right" }}>Actual</th>
            <th style={{ width: 100, textAlign: "right" }}>Threshold</th>
            <th style={{ width: 100 }}>Weight</th>
            <th style={{ width: 110 }}>Outcome</th>
          </tr>
        </thead>
        <tbody>
          {artifact.bound_policy_clauses.map((c, i) => (
            <tr key={i} className={c.outcome === "violated" ? "on" : ""}>
              <td>
                <div style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em" }}>{c.clause_id}</div>
                <div style={{ marginTop: 2, color: "var(--ink)" }}>{c.title}</div>
              </td>
              <td className="mono" style={{ color: "var(--ink-2)" }}>{c.predicate}</td>
              <td style={{ color: "var(--ink-3)", fontSize: 12 }}>{c.regulation_human}</td>
              <td className="num">{c.actual_value}</td>
              <td className="num" style={{ color: "var(--ink-3)" }}>{c.threshold}</td>
              <td>
                <span className={c.weight === "hard_constraint" ? "b b-rej" : "b b-mut"}>
                  {c.weight === "hard_constraint" ? "hard" : "soft"}
                </span>
              </td>
              <td>
                {c.outcome === "violated"
                  ? <span className="b b-rej">violated</span>
                  : <span className="b b-app">satisfied</span>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// Tab — Minimal counterfactuals
function TabCounterfactuals({ artifact }) {
  const cfs = artifact.minimal_counterfactuals || [];
  if (!cfs.length) {
    return (
      <div className="empty">
        <div className="glyph">✓</div>
        <div className="t">No counterfactuals — decision was favourable.</div>
        <div className="s">Counterfactuals are required only when the decision was <em>rejected</em> or sent to manual review.</div>
      </div>
    );
  }
  return (
    <div style={{ padding: 18, display: "flex", flexDirection: "column", gap: 14 }}>
      <div style={{ color: "var(--ink-3)", fontSize: 13, maxWidth: "72ch" }}>
        Each counterfactual is the <strong style={{ color: "var(--ink)" }}>smallest realistic change</strong> that would have flipped the outcome.
        Multiple alternatives are provided so the customer has real choice. The runtime guarantees these are sound under the
        currently-bound model & policy bundle, subject to temporal validity.
      </div>
      {cfs.map((cf) => (
        <div key={cf.cf_id} style={{ border: "1px solid var(--rule)", background: "var(--paper)" }}>
          <div style={{ padding: "12px 16px", borderBottom: "1px solid var(--rule-soft)", display: "flex", justifyContent: "space-between", alignItems: "baseline", flexWrap: "wrap", gap: 10 }}>
            <div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 10, letterSpacing: ".14em", color: "var(--ink-4)", textTransform: "uppercase" }}>{cf.cf_id}</div>
              <div style={{ marginTop: 2, fontFamily: "var(--display)", fontSize: 20, color: "var(--ink)", fontStyle: "italic" }}>{cf.description}</div>
            </div>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              <span className={"b " + (cf.actionability === "high" ? "b-app" : cf.actionability === "medium" ? "b-rev" : "b-mut")}>{cf.actionability} action</span>
              <span className="b b-blue">valid {cf.temporal_validity}</span>
              <span className="b b-mut">conf {(cf.confidence * 100).toFixed(0)}%</span>
            </div>
          </div>
          <div style={{ padding: "12px 16px", fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-2)", display: "flex", flexDirection: "column", gap: 6 }}>
            {cf.changes.map((ch, i) => (
              <div key={i} style={{ display: "grid", gridTemplateColumns: "200px 1fr", gap: 12 }}>
                <span style={{ color: "var(--ink-3)" }}>{ch.feature}</span>
                <span>
                  <span style={{ color: "var(--red)" }}>{typeof ch.from === "number" ? ch.from.toLocaleString("en-IN") : ch.from}</span>
                  <span style={{ color: "var(--ink-4)", margin: "0 8px" }}>→</span>
                  <span style={{ color: "var(--green)" }}>{typeof ch.to === "number" ? ch.to.toLocaleString("en-IN") : ch.to}</span>
                </span>
              </div>
            ))}
            <div style={{ display: "grid", gridTemplateColumns: "200px 1fr", gap: 12, color: "var(--ink-3)", marginTop: 4 }}>
              <span>predicted_outcome</span>
              <span><span className="b b-app">{cf.predicted_outcome}</span></span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

// Tab — Appeal path
function TabAppealPath({ artifact, onSimulate }) {
  const ap = artifact.appeal_path;
  if (!ap) {
    return (
      <div className="empty">
        <div className="glyph">—</div>
        <div className="t">No appeal path — decision was favourable.</div>
        <div className="s">Appeal options are pre-computed only for rejections and manual-review escalations.</div>
      </div>
    );
  }
  return (
    <div style={{ padding: 18 }}>
      <div style={{ color: "var(--ink-3)", fontSize: 13, maxWidth: "72ch", marginBottom: 14 }}>
        Pre-computed list of evidence the customer can submit. Each option is linked to one or more counterfactuals
        it would satisfy. The Re-Decisioning Runtime knows how to process each evidence type deterministically — without
        re-invoking the original model.
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        {ap.options.map((o, i) => (
          <div key={o.option_id} style={{ border: "1px solid var(--rule)", background: "var(--paper)", padding: "14px 16px",
            display: "grid", gridTemplateColumns: "40px 1fr 180px", gap: 14, alignItems: "center" }}>
            <div style={{ fontFamily: "var(--mono)", color: "var(--ink-4)", fontSize: 11, letterSpacing: ".1em" }}>0{i + 1}</div>
            <div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ochre)", letterSpacing: ".12em", textTransform: "uppercase", marginBottom: 2 }}>
                {o.evidence_type.replace(/_/g, " ")}
              </div>
              <div style={{ color: "var(--ink)", fontSize: 14 }}>{o.description}</div>
              <div style={{ marginTop: 4, fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em" }}>
                satisfies {o.would_satisfy.join(", ")}
              </div>
            </div>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontFamily: "var(--display)", fontSize: 24, color: "var(--ink)" }}>{o.expected_redecision_latency_ms}<span style={{ fontSize: 11, color: "var(--ink-3)", fontFamily: "var(--mono)", marginLeft: 4 }}>MS SLA</span></div>
              <button className="btn btn-ochre" style={{ marginTop: 6 }} onClick={() => onSimulate && onSimulate(o)}>Simulate appeal →</button>
            </div>
          </div>
        ))}
      </div>
      <div style={{ marginTop: 18, padding: "14px 16px", background: "var(--bg-deep)", border: "1px solid var(--rule)", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
        <div style={{ fontSize: 12.5, color: "var(--ink-3)" }}>
          <strong style={{ color: "var(--ink)" }}>Escalation:</strong> {ap.escalation.replace(/_/g, " ")}
        </div>
        <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)", letterSpacing: ".06em" }}>
          escalation SLA · <strong style={{ color: "var(--ink)" }}>{ap.escalation_sla_hours}h</strong>
        </div>
      </div>
    </div>
  );
}

// Tab — Causal derivation tree (as a visual tree)
function TreeNode({ n, depth = 0 }) {
  const palette = {
    decision: { bg: "var(--ink)", fg: "#fff", lbl: "DECISION" },
    policy_check: { bg: "var(--ochre-soft)", fg: "var(--ink)", lbl: "POLICY" },
    model_score: { bg: "var(--blue-soft)", fg: "var(--ink)", lbl: "MODEL" },
    feature: { bg: "var(--bg-deep)", fg: "var(--ink-2)", lbl: "FEATURE" },
    threshold: { bg: "var(--bg-deep)", fg: "var(--ink-2)", lbl: "THRESHOLD" },
  };
  const p = palette[n.kind] || palette.feature;
  return (
    <div style={{ marginLeft: depth * 22, paddingLeft: depth ? 14 : 0, borderLeft: depth ? "1px dashed var(--rule)" : "none", paddingTop: 4, paddingBottom: 4 }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: p.bg, color: p.fg, padding: "6px 11px", borderRadius: 2, fontFamily: "var(--mono)", fontSize: 11.5 }}>
        <span style={{ fontSize: 9, letterSpacing: ".14em", fontWeight: 600, opacity: .7 }}>{p.lbl}</span>
        <span>{n.label}</span>
        {n.value !== undefined ? <span style={{ opacity: .7 }}>· {String(n.value)}</span> : null}
        {n.contrib ? <span style={{ color: n.contrib.startsWith("+") ? "var(--green)" : "var(--red)" }}>{n.contrib}</span> : null}
        {n.outcome ? <span className={n.outcome === "violated" ? "b b-rej" : "b b-app"} style={{ marginLeft: 4 }}>{n.outcome}</span> : null}
      </div>
      {(n.children || []).map((c, i) => <TreeNode key={i} n={c} depth={depth + 1} />)}
    </div>
  );
}

function TabCausal({ artifact }) {
  return (
    <div style={{ padding: 18 }}>
      <div style={{ color: "var(--ink-3)", fontSize: 13, maxWidth: "72ch", marginBottom: 14 }}>
        A typed, reconstructible chain from inputs through policy evaluations through model contributions to the final decision.
        This is the structure the <strong style={{ color: "var(--ink)" }}>soundness theorem</strong> operates on: any contestation
        expressible as a change to inputs covered by this tree is processable deterministically.
      </div>
      <div className="tree-wrap">
        <TreeNode n={artifact.causal_derivation} />
      </div>
    </div>
  );
}

// Tab — Raw JSON
function TabRaw({ artifact }) {
  const a = { ...artifact };
  delete a._meta;
  delete a.applicant_name;
  delete a.applicant_city;
  delete a.applicant_age;
  delete a.applicant_occupation;
  const json = JSON.stringify(a, null, 2);
  return (
    <div style={{ padding: 18 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
        <div className="eyebrow ochre">Canonicalised JSON · signed with ed25519</div>
        <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-4)" }}>{json.length.toLocaleString("en-IN")} bytes</div>
      </div>
      <div className="codeblock" style={{ maxHeight: 520 }}>{json}</div>
    </div>
  );
}

// Composed page
function ArtifactPage({ artifactId, decisions, onBack, onNav }) {
  const artifact = useMemo(() => decisions.find((d) => d.decision_id === artifactId) || decisions[0], [artifactId, decisions]);
  const [tab, setTab] = useState("overview");

  const cfCt = artifact.minimal_counterfactuals.length;
  const apCt = artifact.appeal_path ? artifact.appeal_path.options.length : 0;
  const pcCt = artifact.bound_policy_clauses.length;

  return (
    <div className="page">
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Artifact Viewer · single decision</span>
          <h1>Decision <em>{artifact.decision_id.slice(4, 14)}</em></h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 11.5, color: "var(--ink-3)", letterSpacing: ".04em", marginTop: 4 }}>
            personal_loan_in_v1 · {artifact.applicant_name} · {fmtINR(artifact.inputs.requested_amount_inr)} · {artifact.inputs.requested_tenor_months}mo
          </div>
        </div>
        <div className="page-h-r">
          <DecisionBadge d={artifact.decision} />
          <button className="btn btn-soft" onClick={onBack}>← decisions</button>
          {artifact.appeal_path
            ? <button className="btn btn-ochre" onClick={() => onNav && onNav("contestation", artifact.decision_id)}>Open contestation simulator →</button>
            : null}
        </div>
      </div>

      <div className="card" style={{ padding: 0 }}>
        <ArtifactHeader artifact={artifact} />

        <div className="tabs">
          {[
            ["overview", "Identity & Inputs", null],
            ["policy", "Bound Policy", pcCt],
            ["cf", "Counterfactuals", cfCt],
            ["appeal", "Appeal Path", apCt],
            ["causal", "Causal Derivation", null],
            ["raw", "Raw JSON", null],
          ].map(([id, label, ct]) => (
            <button key={id} className={tab === id ? "on" : ""} onClick={() => setTab(id)}>
              {label}{ct !== null ? <span className="ct">{ct}</span> : null}
            </button>
          ))}
        </div>

        <div style={{ background: "var(--paper)" }}>
          {tab === "overview"  && <TabOverview artifact={artifact} />}
          {tab === "policy"    && <TabPolicy artifact={artifact} />}
          {tab === "cf"        && <TabCounterfactuals artifact={artifact} />}
          {tab === "appeal"    && <TabAppealPath artifact={artifact} onSimulate={() => onNav && onNav("contestation", artifact.decision_id)} />}
          {tab === "causal"    && <TabCausal artifact={artifact} />}
          {tab === "raw"       && <TabRaw artifact={artifact} />}
        </div>
      </div>
    </div>
  );
}

window.ArtifactPage = ArtifactPage;
window.DecisionBadge = DecisionBadge;
window.fmtINR = fmtINR;
