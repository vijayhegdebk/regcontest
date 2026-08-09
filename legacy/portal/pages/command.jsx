// pages/command.jsx — Command (overview dashboard)

function Sparkline({ data, color = "var(--ink)" }) {
  if (!data || !data.length) return null;
  const W = 100, H = 36, max = Math.max(...data), min = Math.min(...data);
  const range = max - min || 1;
  const pts = data.map((v, i) => {
    const x = (i / (data.length - 1)) * W;
    const y = H - 2 - ((v - min) / range) * (H - 6);
    return [x, y];
  });
  const linePath = pts.map(([x, y], i) => (i === 0 ? "M" : "L") + x.toFixed(1) + "," + y.toFixed(1)).join(" ");
  const areaPath = linePath + ` L${W},${H} L0,${H} Z`;
  return (
    <svg className="spark" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none">
      <path className="area" d={areaPath} />
      <path d={linePath} style={{ stroke: color }} />
    </svg>
  );
}

function Bar({ data, color = "ochre" }) {
  if (!data || !data.length) return null;
  const max = Math.max(...data);
  return (
    <div className="bar">
      {data.map((v, i) => (
        <div key={i} className={"col " + color} style={{ height: ((v / max) * 96 + 2) + "px" }} />
      ))}
    </div>
  );
}

function CommandPage({ decisions, onNav }) {
  const totals = React.useMemo(() => {
    const approved = decisions.filter((d) => d.decision === "approved").length;
    const rejected = decisions.filter((d) => d.decision === "rejected").length;
    const review = decisions.filter((d) => d.decision === "manual_review").length;
    return { total: decisions.length, approved, rejected, review };
  }, [decisions]);

  const progress = window.RC_DATA.PROJECT_PROGRESS;
  const recent = decisions.slice(-5).reverse();
  const phasePct = (progress.week / progress.totalWeeks) * 100;
  const effortPct = (progress.effortHrs / progress.effortBudget) * 100;

  return (
    <div className="page">
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Command · operational overview</span>
          <h1>What's happening, <em>right now</em>.</h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-3)", marginTop: 6 }}>
            Live · personal_loan_in_v1 · Week {progress.week} of {progress.totalWeeks} · Phase {progress.phase}: Build Core
          </div>
        </div>
        <div className="page-h-r">
          <span className="pill ochre"><span className="d"></span>artifact runtime · 84ms p95</span>
          <span className="pill"><span className="d"></span>policy bundle · pol-rbi-dl-v2</span>
        </div>
      </div>

      {/* Stat tiles */}
      <div className="grid-4" style={{ marginBottom: 24 }}>
        <div className="stat">
          <div className="k">Decisions · last 24h</div>
          <div className="v">1,247</div>
          <div className="d">
            <Sparkline data={window.RC_DATA.VOLUME_24H} />
            <span className="delta up">+11.4%</span>
          </div>
        </div>
        <div className="stat ochre">
          <div className="k">Artifact overhead · p95</div>
          <div className="v">84<span className="u">ms</span></div>
          <div className="d">
            <Sparkline data={window.RC_DATA.LATENCY_24H} color="var(--ochre)" />
            <span className="delta up">under 100ms target</span>
          </div>
        </div>
        <div className="stat">
          <div className="k">Contestation rate · 7d</div>
          <div className="v">7.8<span className="u">%</span></div>
          <div className="d">
            <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)" }}>of rejected loans</span>
            <span className="delta down">−0.6 pp</span>
          </div>
        </div>
        <div className="stat green">
          <div className="k">Re-decision median latency</div>
          <div className="v">740<span className="u">ms</span></div>
          <div className="d">
            <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)" }}>vs 14d manual</span>
            <span className="delta up">96% cost cut</span>
          </div>
        </div>
      </div>

      {/* Row: Volume + Project progress */}
      <div style={{ display: "grid", gridTemplateColumns: "1.4fr 1fr", gap: 18, marginBottom: 24 }}>
        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">Last 24 hours</div>
              <h3>Decision volume, hourly</h3>
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <span className="b b-app">approved · 71%</span>
              <span className="b b-rej">rejected · 22%</span>
              <span className="b b-rev">review · 7%</span>
            </div>
          </div>
          <div className="card-b">
            <Bar data={window.RC_DATA.VOLUME_24H} color="ochre" />
            <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "var(--mono)", fontSize: 10, color: "var(--ink-4)", marginTop: 8, letterSpacing: ".06em" }}>
              <span>00:00</span><span>06:00</span><span>12:00</span><span>18:00</span><span>now</span>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow ochre">M.Tech build · 24 weeks</div>
              <h3>Project progress</h3>
            </div>
            <button className="btn btn-soft" onClick={() => onNav("docs", "plan")}>open plan →</button>
          </div>
          <div className="card-b" style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "var(--mono)", fontSize: 10.5, letterSpacing: ".06em", color: "var(--ink-3)", marginBottom: 6 }}>
                <span>WEEK {progress.week} / {progress.totalWeeks}</span>
                <span>{phasePct.toFixed(0)}%</span>
              </div>
              <div className="prog-line"><div className="fl" style={{ width: phasePct + "%" }} /></div>
            </div>
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "var(--mono)", fontSize: 10.5, letterSpacing: ".06em", color: "var(--ink-3)", marginBottom: 6 }}>
                <span>EFFORT · {progress.effortHrs}h / {progress.effortBudget}h</span>
                <span>{effortPct.toFixed(0)}%</span>
              </div>
              <div className="prog-line"><div className="fl green" style={{ width: effortPct + "%" }} /></div>
            </div>
            <div style={{ borderTop: "1px solid var(--rule)", paddingTop: 12, display: "flex", flexDirection: "column", gap: 8 }}>
              {progress.phases.map((p) => (
                <div key={p.id} style={{ display: "grid", gridTemplateColumns: "30px 1fr auto", gap: 10, alignItems: "center", fontSize: 12.5 }}>
                  <span style={{ fontFamily: "var(--mono)", color: "var(--ink-4)", letterSpacing: ".1em", fontSize: 10.5 }}>{p.weeks}</span>
                  <span style={{ color: p.status === "active" ? "var(--ink)" : "var(--ink-3)", fontWeight: p.status === "active" ? 600 : 400 }}>
                    Phase {p.id} · {p.title}
                  </span>
                  <span className={
                    p.status === "passed" ? "b b-app" :
                    p.status === "active" ? "b b-ochre" :
                    "b b-mut"
                  }>{p.status}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Row: Distribution + Drift summary */}
      <div className="grid-3" style={{ marginBottom: 24 }}>
        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">Today · n={totals.total}</div>
              <h3>Decision mix</h3>
            </div>
          </div>
          <div className="card-b">
            <div style={{ display: "flex", height: 12, borderRadius: 2, overflow: "hidden", marginBottom: 16 }}>
              <div style={{ width: (totals.approved / totals.total * 100) + "%", background: "var(--green)" }} />
              <div style={{ width: (totals.rejected / totals.total * 100) + "%", background: "var(--red)" }} />
              <div style={{ width: (totals.review / totals.total * 100) + "%", background: "var(--amber)" }} />
            </div>
            {[
              ["Approved", totals.approved, "var(--green)"],
              ["Rejected", totals.rejected, "var(--red)"],
              ["Manual review", totals.review, "var(--amber)"],
            ].map(([k, v, c], i) => (
              <div key={i} style={{ display: "flex", justifyContent: "space-between", padding: "8px 0", borderBottom: "1px dashed var(--rule-soft)", fontSize: 13 }}>
                <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span style={{ width: 8, height: 8, background: c, borderRadius: 50 }} />
                  {k}
                </span>
                <span style={{ fontFamily: "var(--mono)" }}>{v} <span style={{ color: "var(--ink-4)" }}>· {((v/totals.total)*100).toFixed(0)}%</span></span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow ochre">RBI DL §6 · 5 clauses</div>
              <h3>Compliance coverage</h3>
            </div>
          </div>
          <div className="card-b" style={{ display: "flex", flexDirection: "column", gap: 9 }}>
            {[
              ["§6.1", "Reasons for adverse action", true],
              ["§6.2", "Grievance officer named", true],
              ["§6.3", "Defined SLA per option", true],
              ["§6.4", "5-year retention (impl 10y)", true],
              ["§6.5", "Actionable counterfactuals", true],
            ].map(([k, v, ok], i) => (
              <div key={i} style={{ display: "grid", gridTemplateColumns: "60px 1fr auto", gap: 10, alignItems: "center", fontSize: 12.5 }}>
                <span style={{ fontFamily: "var(--mono)", color: "var(--ink-3)", letterSpacing: ".06em" }}>{k}</span>
                <span style={{ color: "var(--ink-2)" }}>{v}</span>
                <span className={ok ? "b b-app" : "b b-mut"}>{ok ? "✓" : "—"}</span>
              </div>
            ))}
            <div style={{ marginTop: 4, paddingTop: 10, borderTop: "1px solid var(--rule)" }}>
              <button className="btn btn-soft" onClick={() => onNav("docs", "rbi")} style={{ width: "100%" }}>full mapping →</button>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-h">
            <div>
              <div className="eyebrow">Drift · 14d</div>
              <h3>Health signals</h3>
            </div>
            <button className="btn btn-soft" onClick={() => onNav("drift")}>open →</button>
          </div>
          <div className="card-b" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "var(--ink-3)", fontFamily: "var(--mono)", letterSpacing: ".04em" }}>
                <span>Counterfactual validity</span>
                <span style={{ color: "var(--green)" }}>91% (−6pp)</span>
              </div>
              <Sparkline data={window.RC_DATA.DRIFT_SERIES.cf_validity.map((v) => v * 100)} color="var(--green)" />
            </div>
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "var(--ink-3)", fontFamily: "var(--mono)", letterSpacing: ".04em" }}>
                <span>Policy relevance</span>
                <span style={{ color: "var(--green)" }}>96% (−3pp)</span>
              </div>
              <Sparkline data={window.RC_DATA.DRIFT_SERIES.policy_relevance.map((v) => v * 100)} color="var(--ochre)" />
            </div>
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "var(--ink-3)", fontFamily: "var(--mono)", letterSpacing: ".04em" }}>
                <span>Model PSI · approach</span>
                <span style={{ color: "var(--amber)" }}>0.13 (warn @ 0.15)</span>
              </div>
              <Sparkline data={window.RC_DATA.DRIFT_SERIES.model_psi.map((v) => v * 500)} color="var(--amber)" />
            </div>
          </div>
        </div>
      </div>

      {/* Recent decisions */}
      <div className="card" style={{ marginBottom: 24 }}>
        <div className="card-h">
          <div>
            <div className="eyebrow">Last 5</div>
            <h3>Most recent decisions</h3>
          </div>
          <button className="btn btn-soft" onClick={() => onNav("decisions")}>full stream →</button>
        </div>
        <table className="tbl">
          <thead>
            <tr>
              <th>Decision</th>
              <th>Applicant</th>
              <th className="num">Income</th>
              <th className="num">FOIR</th>
              <th className="num">CIBIL</th>
              <th>Outcome</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {recent.map((d) => (
              <tr key={d.decision_id} onClick={() => onNav("artifact", d.decision_id)}>
                <td className="id">{d.decision_id}</td>
                <td>
                  <div>{d.applicant_name}</div>
                  <div style={{ color: "var(--ink-4)", fontSize: 11 }}>{d.applicant_city} · {d.applicant_occupation}</div>
                </td>
                <td className="num">{fmtINR(d.inputs.monthly_income)}</td>
                <td className="num" style={{ color: d.inputs.foir > 0.55 ? "var(--red)" : "var(--ink-2)" }}>{d.inputs.foir.toFixed(2)}</td>
                <td className="num" style={{ color: d.inputs.cibil_score < 700 ? "var(--amber)" : "var(--ink-2)" }}>{d.inputs.cibil_score}</td>
                <td><DecisionBadge d={d.decision} /></td>
                <td style={{ textAlign: "right" }}><span style={{ color: "var(--ochre)", fontFamily: "var(--mono)", fontSize: 11 }}>open →</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Soundness statement */}
      <div className="card" style={{ background: "var(--bg-deep)" }}>
        <div className="card-h">
          <div>
            <div className="eyebrow ochre">Formal contribution</div>
            <h3>The soundness invariant</h3>
          </div>
        </div>
        <div className="card-b">
          <blockquote style={{ fontFamily: "var(--display)", fontSize: 20, fontStyle: "italic", lineHeight: 1.4, color: "var(--ink)", margin: 0, paddingLeft: 14, borderLeft: "2px solid var(--ochre)", maxWidth: "78ch" }}>
            For any contestation <em>C</em> valid against artifact <em>A</em> (with bound policy <em>P</em> and model <em>M</em>),
            the re-decision <em>D′</em> produced by the Re-Decisioning Runtime is consistent with what <em>M</em> would have
            returned given the contested inputs — without requiring <em>M</em> to be re-invoked.
          </blockquote>
          <div style={{ marginTop: 12, fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)", letterSpacing: ".06em" }}>
            depends on: causal_derivation completeness · bound_policy_clauses exhaustiveness · contestation expressibility
          </div>
        </div>
      </div>
    </div>
  );
}

window.CommandPage = CommandPage;
