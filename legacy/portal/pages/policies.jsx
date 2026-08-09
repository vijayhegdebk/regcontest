// pages/policies.jsx — Policy bundles (Rego/OPA)

function PoliciesPage({ onNav, focusId }) {
  const policies = window.RC_DATA.POLICIES;
  const [pick, setPick] = React.useState(focusId || policies[0].id);
  const p = policies.find((x) => x.id === pick) || policies[0];

  React.useEffect(() => { if (focusId) setPick(focusId); }, [focusId]);

  const rego = `package regcontest.personal_loan

import future.keywords.if
import future.keywords.in

# ── RBI Digital Lending §6 — derived clauses ───────────────────────────

# Hard constraint: FOIR (Fixed Obligation to Income Ratio) cap.
# Anchored in RBI Master Direction on Lending — Unsecured Retail.
foir_cap := 0.55

# Soft constraint: CIBIL score tier for unsecured lending.
cibil_tier_2 := 700

# Soft constraint: minimum employment tenure (years).
tenure_floor := 3.0

# ── Decision logic ────────────────────────────────────────────────────

decision := "rejected" if {
    input.foir > foir_cap                          # 4.2.1 hard violation
}

decision := "rejected" if {
    input.cibil_score < cibil_tier_2
    input.employment_tenure_years < tenure_floor   # both soft → rejection
}

decision := "manual_review" if {
    input.cibil_score < cibil_tier_2
    input.foir <= foir_cap
    not (input.employment_tenure_years < tenure_floor)
}

decision := "approved" if {
    input.foir <= foir_cap
    input.cibil_score >= cibil_tier_2
    input.employment_tenure_years >= tenure_floor
}

# ── Bound clauses exported to the artifact ────────────────────────────

bound_clauses := [c |
    c := build_clause(rule)
    rule := rules[_]
]`;

  return (
    <div className="page">
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Policies · OPA / Rego bundles</span>
          <h1>Where regulation becomes <em>runtime constraint</em>.</h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-3)", marginTop: 6 }}>
            Each policy bundle is versioned, signed, and bound to one or more use-case manifests.
          </div>
        </div>
        <div className="page-h-r">
          <button className="btn btn-soft">+ new bundle</button>
        </div>
      </div>

      <div className="grid-2" style={{ gap: 20, alignItems: "flex-start" }}>
        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">Registered · {policies.length}</div>
              <h3>Policy bundles</h3>
            </div>
          </div>
          {policies.map((x) => (
            <div
              key={x.id}
              onClick={() => setPick(x.id)}
              style={{
                padding: "14px 18px",
                borderBottom: "1px solid var(--rule-soft)",
                background: pick === x.id ? "var(--ochre-soft)" : "transparent",
                boxShadow: pick === x.id ? "inset 2px 0 0 var(--ochre)" : "none",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                <div style={{ fontFamily: "var(--display)", fontSize: 19, color: "var(--ink)" }}>{x.title}</div>
                <span className="b b-mut">{x.rego_size_kb}kb</span>
              </div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", marginTop: 4, letterSpacing: ".06em" }}>
                {x.id} · updated {x.last_updated}
              </div>
              <div style={{ display: "flex", gap: 8, marginTop: 8, flexWrap: "wrap" }}>
                <span className="b b-mut">{x.clauses} clauses</span>
                {x.bound_to.map((b) => <span key={b} className="b b-ochre">{b}</span>)}
              </div>
            </div>
          ))}
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow ochre">{p.id}</div>
              <h3>{p.title}</h3>
            </div>
            <button className="btn btn-soft" onClick={() => onNav("docs", "rbi")}>regulation mapping →</button>
          </div>
          <div className="card-b" style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10 }}>
              {[
                ["Clauses", p.clauses],
                ["Authored by", p.authored_by],
                ["Last updated", p.last_updated],
              ].map(([k, v], i) => (
                <div key={i} style={{ borderTop: "1px solid var(--rule)", paddingTop: 8 }}>
                  <div className="eyebrow">{k}</div>
                  <div style={{ marginTop: 4, fontSize: 13.5, color: "var(--ink)" }}>{v}</div>
                </div>
              ))}
            </div>
            <div>
              <div className="eyebrow ochre">Rego source · excerpt</div>
              <div className="codeblock" style={{ marginTop: 8 }}>{rego}</div>
            </div>
            <div style={{ borderTop: "1px solid var(--rule)", paddingTop: 12 }}>
              <div className="eyebrow ochre">Bound to manifests</div>
              <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 6 }}>
                {p.bound_to.map((b) => <button key={b} className="pill" onClick={() => onNav("manifests")}>{b}</button>)}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

window.PoliciesPage = PoliciesPage;
