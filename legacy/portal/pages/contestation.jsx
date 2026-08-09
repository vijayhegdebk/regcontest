// pages/contestation.jsx — Re-Decisioning Runtime simulator
// Customer picks an appeal option, "submits evidence", we re-evaluate the policy + model
// deterministically against the changed inputs and surface a re-decision.

function ContestationPage({ decisions, artifactId, onNav, onBack }) {
  const candidates = React.useMemo(() => decisions.filter((d) => d.appeal_path), [decisions]);
  const initial = artifactId ? decisions.find((d) => d.decision_id === artifactId) : null;
  const [pick, setPick] = React.useState(
    (initial && initial.appeal_path) ? initial : candidates[0]
  );
  const [selectedOption, setSelectedOption] = React.useState(null);
  const [phase, setPhase] = React.useState("idle"); // idle | submitting | redeciding | done
  const [result, setResult] = React.useState(null);
  const [elapsed, setElapsed] = React.useState(0);
  const [progress, setProgress] = React.useState(0);

  // Reset when picking a different artifact
  React.useEffect(() => {
    setSelectedOption(null);
    setPhase("idle");
    setResult(null);
    setElapsed(0);
    setProgress(0);
  }, [pick && pick.decision_id]);

  const startAppeal = (opt) => {
    setSelectedOption(opt);
    setPhase("submitting");
    setResult(null);
    setElapsed(0);
    setProgress(0);

    const sla = opt.expected_redecision_latency_ms;

    // Phase 1 — submission ~80ms
    setTimeout(() => {
      setPhase("redeciding");
      const start = performance.now();
      const tick = () => {
        const e = performance.now() - start;
        setElapsed(Math.round(e));
        setProgress(Math.min(1, e / sla));
        if (e < sla) requestAnimationFrame(tick);
        else {
          // Compute re-decision deterministically against the artifact's bound policy
          const cf = pick.minimal_counterfactuals.find((c) => opt.would_satisfy.includes(c.cf_id));
          const newInputs = { ...pick.inputs };
          if (cf) {
            cf.changes.forEach((ch) => { newInputs[ch.feature] = ch.to; });
          }
          // Scale proposed_loan_emi if the tenor changed (EMI ∝ 1/tenor, approx.)
          if (cf && newInputs.requested_tenor_months !== pick.inputs.requested_tenor_months) {
            newInputs.proposed_loan_emi = Math.round(
              pick.inputs.proposed_loan_emi * pick.inputs.requested_tenor_months / newInputs.requested_tenor_months
            );
          }
          // FOIR = (existing_emi + proposed_loan_emi) / monthly_income
          newInputs.foir = +(
            (newInputs.existing_emi_monthly + (newInputs.proposed_loan_emi || 0)) / newInputs.monthly_income
          ).toFixed(2);
          // Apply each bound clause
          const reChecks = pick.bound_policy_clauses.map((c) => {
            let actual = c.actual_value;
            if (c.clause_id === "internal.credit.4.2.1") actual = newInputs.foir;
            if (c.clause_id === "internal.credit.4.2.2") actual = newInputs.cibil_score;
            if (c.clause_id === "internal.credit.4.3.1") actual = newInputs.employment_tenure_years;
            const satisfied = (c.clause_id === "internal.credit.4.2.1") ? actual <= c.threshold :
                              (c.clause_id === "internal.credit.4.2.2") ? actual >= c.threshold :
                              actual >= c.threshold;
            return { ...c, actual_value: actual, outcome: satisfied ? "satisfied" : "violated" };
          });
          const hardViolated = reChecks.some((c) => c.weight === "hard_constraint" && c.outcome === "violated");
          const softViolated = reChecks.filter((c) => c.weight === "soft_constraint" && c.outcome === "violated").length;
          const newDecision = hardViolated ? "rejected" : (softViolated >= 2 ? "manual_review" : "approved");
          setResult({
            decision: newDecision,
            elapsed: Math.round(performance.now() - start),
            newInputs,
            reChecks,
            counterfactual: cf,
          });
          setPhase("done");
        }
      };
      requestAnimationFrame(tick);
    }, 80);
  };

  const reset = () => {
    setSelectedOption(null);
    setPhase("idle");
    setResult(null);
    setElapsed(0);
    setProgress(0);
  };

  if (!candidates.length) {
    return (
      <div className="page">
        <div className="empty">
          <div className="glyph">—</div>
          <div className="t">No rejected artifacts loaded.</div>
          <div className="s">The simulator runs against rejected or manual-review decisions only.</div>
        </div>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Contestation Simulator · re-decisioning runtime</span>
          <h1>From rejection to <em>re-decision</em>, in milliseconds.</h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-3)", marginTop: 6 }}>
            14-day grievance loop → sub-second deterministic re-evaluation · without re-invoking the original model
          </div>
        </div>
        <div className="page-h-r">
          <button className="btn btn-soft" onClick={() => onNav("artifact", pick.decision_id)}>open full artifact →</button>
          {onBack ? <button className="btn btn-soft" onClick={onBack}>← back</button> : null}
        </div>
      </div>

      {/* Artifact picker */}
      <div className="card" style={{ marginBottom: 18 }}>
        <div style={{ padding: "12px 16px", display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap", borderBottom: "1px solid var(--rule)" }}>
          <div className="eyebrow">Choose a rejected artifact</div>
          <select
            value={pick.decision_id}
            onChange={(e) => setPick(decisions.find((d) => d.decision_id === e.target.value))}
            style={{ flex: 1, minWidth: 280, padding: "7px 10px", fontFamily: "var(--mono)", fontSize: 11, border: "1px solid var(--rule)", background: "var(--paper)", borderRadius: 2 }}
          >
            {candidates.map((d) => (
              <option key={d.decision_id} value={d.decision_id}>
                {d.decision_id} — {d.applicant_name} · {d.applicant_city} · ₹{(d.inputs.requested_amount_inr/100000).toFixed(1)}L · FOIR {d.inputs.foir} · CIBIL {d.inputs.cibil_score}
              </option>
            ))}
          </select>
          <DecisionBadge d={pick.decision} />
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 0 }}>
          {/* Original */}
          <div style={{ padding: 18, borderRight: "1px solid var(--rule)" }}>
            <div className="eyebrow" style={{ color: "var(--red)", marginBottom: 8 }}>Original decision</div>
            <div style={{ fontFamily: "var(--display)", fontSize: 24, marginBottom: 12, color: "var(--ink)" }}>
              {pick.applicant_name}
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, marginLeft: 12, color: "var(--ink-4)", letterSpacing: ".06em" }}>{pick.applicant_city}</span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, fontSize: 12.5, fontFamily: "var(--mono)" }}>
              <div><span style={{ color: "var(--ink-4)" }}>income</span><br/>{fmtINR(pick.inputs.monthly_income)}</div>
              <div><span style={{ color: "var(--ink-4)" }}>existing emi</span><br/>{fmtINR(pick.inputs.existing_emi_monthly)}</div>
              <div><span style={{ color: "var(--ink-4)" }}>foir</span><br/><span style={{ color: pick.inputs.foir > 0.55 ? "var(--red)" : "var(--ink)" }}>{pick.inputs.foir.toFixed(2)}</span> <span style={{ color: "var(--ink-4)" }}>/ 0.55</span></div>
              <div><span style={{ color: "var(--ink-4)" }}>cibil</span><br/><span style={{ color: pick.inputs.cibil_score < 700 ? "var(--amber)" : "var(--ink)" }}>{pick.inputs.cibil_score}</span></div>
              <div><span style={{ color: "var(--ink-4)" }}>requested</span><br/>{fmtINR(pick.inputs.requested_amount_inr)} · {pick.inputs.requested_tenor_months}mo</div>
              <div><span style={{ color: "var(--ink-4)" }}>tenure</span><br/>{pick.inputs.employment_tenure_years.toFixed(1)} years</div>
            </div>
            <div style={{ marginTop: 12, fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)" }}>
              violated: {pick.bound_policy_clauses.filter((c) => c.outcome === "violated").map((c) => c.clause_id).join(", ") || "—"}
            </div>
          </div>

          {/* Result panel */}
          <div style={{ padding: 18, background: result ? (result.decision === "approved" ? "var(--green-soft)" : "var(--red-soft)") : "var(--bg-deep)", transition: "background .3s ease" }}>
            <div className="eyebrow" style={{ color: result ? (result.decision === "approved" ? "var(--green)" : "var(--red)") : "var(--ink-3)", marginBottom: 8 }}>
              {phase === "idle" ? "Awaiting evidence" : phase === "submitting" ? "Submitting…" : phase === "redeciding" ? "Re-deciding deterministically" : "Re-decision"}
            </div>
            {phase === "idle" && !result ? (
              <div style={{ color: "var(--ink-3)", fontSize: 13, lineHeight: 1.55, marginTop: 14, maxWidth: "44ch" }}>
                Pick one of the appeal-path options below. The runtime will deterministically re-evaluate the bound policy clauses
                using the new inputs — <strong style={{ color: "var(--ink)" }}>without re-invoking the original model</strong>.
              </div>
            ) : null}
            {(phase === "submitting" || phase === "redeciding") ? (
              <div style={{ marginTop: 18 }}>
                <div style={{ fontFamily: "var(--display)", fontSize: 36, color: "var(--ink)", fontStyle: "italic" }}>
                  {phase === "submitting" ? "Verifying evidence…" : `${elapsed}ms`}
                </div>
                <div style={{ marginTop: 10 }}>
                  <div className="prog-line"><div className="fl ochre" style={{ width: (progress * 100) + "%", background: "var(--ochre)" }} /></div>
                </div>
                <div style={{ marginTop: 10, fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)" }}>
                  SLA target {selectedOption ? selectedOption.expected_redecision_latency_ms : 0}ms
                </div>
              </div>
            ) : null}
            {result ? (
              <div>
                <div style={{ fontFamily: "var(--display)", fontSize: 36, color: result.decision === "approved" ? "var(--green)" : "var(--red)", fontStyle: "italic", lineHeight: 1.05 }}>
                  {result.decision === "approved" ? "Approved" : result.decision === "manual_review" ? "Escalated" : "Rejected"}
                </div>
                <div style={{ marginTop: 6, fontFamily: "var(--mono)", fontSize: 11.5, color: "var(--ink-3)", letterSpacing: ".06em" }}>
                  re-decision returned in {result.elapsed}ms · soundness held against {result.reChecks.length} bound clauses
                </div>
                <div style={{ marginTop: 16, padding: 12, background: "var(--paper)", border: "1px solid var(--rule)", fontFamily: "var(--mono)", fontSize: 11.5 }}>
                  <div style={{ color: "var(--ink-4)", fontSize: 10, letterSpacing: ".14em", textTransform: "uppercase", marginBottom: 6 }}>updated inputs</div>
                  {result.counterfactual && result.counterfactual.changes.map((ch, i) => (
                    <div key={i} style={{ display: "flex", justifyContent: "space-between" }}>
                      <span style={{ color: "var(--ink-3)" }}>{ch.feature}</span>
                      <span><span style={{ color: "var(--red)" }}>{typeof ch.from === "number" ? ch.from.toLocaleString("en-IN") : ch.from}</span> <span style={{ color: "var(--ink-4)" }}>→</span> <span style={{ color: "var(--green)" }}>{typeof ch.to === "number" ? ch.to.toLocaleString("en-IN") : ch.to}</span></span>
                    </div>
                  ))}
                  <div style={{ display: "flex", justifyContent: "space-between", marginTop: 6, paddingTop: 6, borderTop: "1px dashed var(--rule-soft)" }}>
                    <span style={{ color: "var(--ink-3)" }}>foir (derived)</span>
                    <span style={{ color: result.newInputs.foir > 0.55 ? "var(--red)" : "var(--green)" }}>{result.newInputs.foir.toFixed(2)}</span>
                  </div>
                </div>
                <button className="btn btn-soft" onClick={reset} style={{ marginTop: 14 }}>Try another option</button>
              </div>
            ) : null}
          </div>
        </div>
      </div>

      {/* Appeal options */}
      <div className="card">
        <div className="card-h">
          <div>
            <div className="eyebrow ochre">Pre-computed by RegContest at decision time</div>
            <h3>Appeal-path options</h3>
          </div>
          <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)" }}>
            {pick.appeal_path.options.length} options · escalation in {pick.appeal_path.escalation_sla_hours}h
          </div>
        </div>
        <div style={{ padding: 14, display: "flex", flexDirection: "column", gap: 10 }}>
          {pick.appeal_path.options.map((o, i) => {
            const isOn = selectedOption && selectedOption.option_id === o.option_id;
            return (
              <div key={o.option_id} style={{
                border: "1px solid " + (isOn ? "var(--ochre)" : "var(--rule)"),
                background: isOn ? "var(--ochre-soft)" : "var(--paper)",
                padding: "14px 16px",
                display: "grid",
                gridTemplateColumns: "44px 1fr 160px 130px",
                gap: 14,
                alignItems: "center",
                transition: "all .15s ease"
              }}>
                <div style={{ fontFamily: "var(--mono)", color: "var(--ink-4)", fontSize: 11, letterSpacing: ".1em" }}>0{i + 1}</div>
                <div>
                  <div style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ochre)", letterSpacing: ".12em", textTransform: "uppercase", marginBottom: 2 }}>
                    {o.evidence_type.replace(/_/g, " ")}
                  </div>
                  <div style={{ color: "var(--ink)", fontSize: 14 }}>{o.description}</div>
                </div>
                <div style={{ textAlign: "right" }}>
                  <div style={{ fontFamily: "var(--display)", fontSize: 22, color: "var(--ink)" }}>{o.expected_redecision_latency_ms}<span style={{ fontSize: 10.5, color: "var(--ink-3)", fontFamily: "var(--mono)", marginLeft: 4 }}>MS SLA</span></div>
                  <div style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--ink-4)", letterSpacing: ".06em" }}>satisfies {o.would_satisfy.join(", ")}</div>
                </div>
                <button
                  className={"btn " + (phase !== "idle" && phase !== "done" ? "btn-soft" : "btn-ochre")}
                  disabled={phase !== "idle" && phase !== "done"}
                  onClick={() => startAppeal(o)}
                >
                  {phase === "redeciding" && isOn ? "running…" : "Submit evidence →"}
                </button>
              </div>
            );
          })}
        </div>
        <div style={{ padding: "12px 16px", borderTop: "1px solid var(--rule)", background: "var(--bg-deep)", fontSize: 12, color: "var(--ink-3)", display: "flex", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}>
          <span>If two consecutive options fail, the runtime escalates to a human reviewer (RBI DL §6.2).</span>
          <span style={{ fontFamily: "var(--mono)", fontSize: 11 }}>fallback SLA · {pick.appeal_path.escalation_sla_hours}h</span>
        </div>
      </div>
    </div>
  );
}

window.ContestationPage = ContestationPage;
