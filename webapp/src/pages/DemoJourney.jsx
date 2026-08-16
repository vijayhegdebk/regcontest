// Mode A — the journey as narrated steps.
//
// Walks Priya's case end to end, one step at a time, with a swimlane diagram
// showing which actor is active and where RegContest sits relative to the
// bank's existing stack. Each step that corresponds to a real API call shows
// the live payload returned by that call — the narration is driven by actual
// backend responses, not a script with baked-in numbers.

import React, { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { PageHead, Badge, Callout, Metric } from "../lib/ui.jsx";
import { api, ApiDown, bandLabel, bandTone, featureLabel, featureValue, inr } from "../lib/api.js";

const LANE_TONE = { customer: "info", bank: "mut", regcontest: "acc", oversight: "warn" };

function ServiceDown({ err }) {
  return (
    <Callout tone="bad">
      <strong>The RegContest service isn’t running.</strong>
      <div style={{ marginTop: 8, color: "var(--muted)", fontSize: 14.5, lineHeight: 1.6 }}>
        This page runs against the real backend — nothing here is mocked. Start it with:
        <pre style={{ margin: "10px 0 0", padding: "10px 12px", background: "var(--code-bg, rgba(127,127,127,.10))", borderRadius: 8, overflowX: "auto", fontSize: 13 }}>
{`cd regcontest-vertical-slice
make serve      # or: python -m uvicorn regcontest.service:app --port 8000`}
        </pre>
        <div style={{ marginTop: 8, fontSize: 13 }} className="muted">{String(err?.message || err)}</div>
      </div>
    </Callout>
  );
}

/** Swimlane strip: four lanes, the active one highlighted for the current step. */
function Lanes({ lanes, activeLane }) {
  return (
    <div className="lane-strip">
      {lanes.map((l) => {
        const active = l.id === activeLane;
        return (
          <div key={l.id} className={"lane" + (active ? " active" : "")}>
            <div className="lane-top">
              <Badge tone={active ? LANE_TONE[l.id] || "acc" : "mut"} dot={active}>{l.label}</Badge>
            </div>
            <div className="lane-note">{l.note}</div>
          </div>
        );
      })}
    </div>
  );
}

/** Small labelled key/value grid used for payload display. */
function KV({ rows }) {
  return (
    <div className="kv">
      {rows.map(([k, v]) => (
        <React.Fragment key={k}>
          <div className="kv-k">{k}</div>
          <div className="kv-v">{v}</div>
        </React.Fragment>
      ))}
    </div>
  );
}

export default function DemoJourney() {
  const [bank, setBank] = useState(null);
  const [steps, setSteps] = useState([]);
  const [decided, setDecided] = useState(null);   // POST /v1/demo/personas/priya/decide
  const [contest, setContest] = useState(null);   // successful contest
  const [weak, setWeak] = useState(null);         // deliberately insufficient contest
  const [verify, setVerify] = useState(null);
  const [err, setErr] = useState(null);
  const [i, setI] = useState(0);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const [b, j, d] = await Promise.all([api.bank(), api.journey(), api.decidePersona("priya")]);
        if (!alive) return;
        setBank(b); setSteps(j.steps); setDecided(d);

        const id = d.artifact.decision_id;
        const cfs = d.artifact.minimal_counterfactuals || [];
        const changes = cfs.length
          ? cfs[0].changes.map((c) => ({ feature: c.feature, to: c.to }))
          : [];
        // The headline contest, plus a deliberately-too-small one so the demo
        // shows the runtime escalating rather than only its happy path.
        const [ok, notEnough, v] = await Promise.all([
          changes.length ? api.contest(id, changes) : Promise.resolve(null),
          api.contest(id, [{ feature: "existing_emi_monthly", to: 13500 }]),
          api.verify(id),
        ]);
        if (!alive) return;
        setContest(ok); setWeak(notEnough); setVerify(v);
      } catch (e) {
        if (alive) setErr(e);
      }
    })();
    return () => { alive = false; };
  }, []);

  const step = steps[i];
  const cfs = decided?.artifact?.minimal_counterfactuals || [];

  // Payload panel for whichever step is showing.
  const panel = useMemo(() => {
    if (!step || !decided) return null;
    const a = decided.artifact;
    switch (step.key) {
      case "apply":
        return {
          title: "Application submitted",
          body: <KV rows={Object.entries(decided.application).map(([k, v]) => [featureLabel(k), featureValue(k, v)])} />,
        };
      case "policy": {
        const foir = decided.features?.foir;
        const cap = bank?.thresholds?.foir_cap;
        const pass = foir <= cap;
        return {
          title: "Hard policy evaluation",
          body: (
            <>
              <div className="grid cols-2" style={{ marginBottom: 12 }}>
                <Metric k="FOIR" value={foir?.toFixed(3)} tone={pass ? "green" : "red"}
                        foot={<span className="muted">cap {cap}</span>} />
                <Metric k="Clause outcome" value={pass ? "PASS" : "FAIL"} tone={pass ? "green" : "red"}
                        foot={<span className="muted">RBI FOIR ceiling</span>} />
              </div>
              {decided.binding_clauses?.length ? (
                <Callout tone="bad">
                  Binding clause: <strong>{decided.binding_clauses[0].title}</strong>
                  <div className="muted" style={{ fontSize: 13.5, marginTop: 4 }}>
                    {decided.binding_clauses[0].regulation_human}
                  </div>
                </Callout>
              ) : (
                <div className="muted" style={{ fontSize: 14 }}>
                  No hard clause is violated — the decision now depends on the model score.
                </div>
              )}
            </>
          ),
        };
      }
      case "score":
        return {
          title: "Model invoked — once",
          body: (
            <>
              <div className="grid cols-3" style={{ marginBottom: 12 }}>
                <Metric k="Score" value={decided.score?.toFixed(4)} tone="accent" />
                <Metric k="Approve cutoff" value={bank?.thresholds?.approve_cutoff} />
                <Metric k="Review cutoff" value={bank?.thresholds?.review_cutoff} />
              </div>
              <div className="muted" style={{ fontSize: 14, marginBottom: 8 }}>
                Top contributions ({decided.artifact.model_version}):
              </div>
              <KV rows={(decided.contributions || []).map((c) => [
                featureLabel(c.feature), `${c.direction} ${c.magnitude}`,
              ])} />
            </>
          ),
        };
      case "emit":
        return {
          title: "Signed artifact co-emitted",
          body: (
            <>
              <KV rows={[
                ["decision_id", <code key="d">{a.decision_id}</code>],
                ["artifact_version", a.artifact_version],
                ["policy clauses", (a.bound_policy_clauses || []).length],
                ["counterfactuals", cfs.length],
                ["score certificates", (a.score_certificates || []).length],
                ["Merkle root", <code key="m">{String(a.merkle_root).slice(0, 24)}…</code>],
                ["signature", <code key="s">{String(a.signature).slice(0, 24)}…</code>],
              ]} />
              <Callout tone="accent">
                Emission is <strong>gated</strong>: if the derivation tree were not input-complete,
                or RBI §6 coverage incomplete, the assembler refuses and the case downgrades to
                manual review. No partial artifact is ever released.
              </Callout>
            </>
          ),
        };
      case "adverse":
        return {
          title: `Decision: ${bandLabel(decided.decision)}`,
          body: cfs.length ? (
            <>
              <div className="muted" style={{ fontSize: 14, marginBottom: 10 }}>
                Minimal, actionable changes that would flip the outcome:
              </div>
              {cfs.map((c) => (
                <div key={c.cf_id} className="cf-row">
                  <div>
                    <div style={{ fontWeight: 600 }}>{c.description}</div>
                    <div className="muted" style={{ fontSize: 12.5, marginTop: 2 }}>
                      {c.cf_id} · confidence {c.confidence} · {c.temporal_validity}
                    </div>
                  </div>
                  <Badge tone={c.actionability === "high" ? "ok" : "warn"}>{c.actionability}</Badge>
                </div>
              ))}
            </>
          ) : <div className="muted">No counterfactuals — this decision was not adverse.</div>,
        };
      case "contest":
        return {
          title: "Contest submitted",
          body: cfs.length ? (
            <KV rows={cfs[0].changes.map((c) => [
              featureLabel(c.feature),
              `${featureValue(c.feature, c.from)} → ${featureValue(c.feature, c.to)}`,
            ])} />
          ) : <div className="muted">—</div>,
        };
      case "redecide":
        return {
          title: "Runtime re-decision",
          body: contest ? (
            <>
              <div className="grid cols-3" style={{ marginBottom: 12 }}>
                <Metric k="Result" value={bandLabel(contest.result)}
                        tone={contest.result === "approved" ? "green" : "amber"} />
                <Metric k="Model invoked" value={contest.model_invoked ? "YES" : "NO"}
                        tone={contest.model_invoked ? "red" : "green"} />
                <Metric k="Latency" value={contest.latency_ms} unit="ms" tone="accent" />
              </div>
              <Callout tone="ok">{contest.reason}</Callout>
              {weak && (
                <>
                  <div className="section-title" style={{ marginTop: 18 }}>And when it can’t prove it</div>
                  <div className="muted" style={{ fontSize: 14, marginBottom: 8 }}>
                    The same runtime, given a change too small to settle the question:
                  </div>
                  <div className="grid cols-2" style={{ marginBottom: 10 }}>
                    <Metric k="Result" value={bandLabel(weak.result)} tone="amber" />
                    <Metric k="Bounds" value={
                      weak.score_bounds ? `${weak.score_bounds[0].toFixed(3)} – ${weak.score_bounds[1].toFixed(3)}` : "—"
                    } />
                  </div>
                  <Callout tone="warn">{weak.reason}</Callout>
                </>
              )}
            </>
          ) : <div className="muted">—</div>,
        };
      case "audit":
        return {
          title: "Independent verification",
          body: verify ? (
            <div className="grid cols-2">
              {Object.entries(verify).map(([k, v]) => (
                <Metric key={k} k={k.replace(/_/g, " ")} value={v ? "PASS" : "FAIL"}
                        tone={v ? "green" : "red"} />
              ))}
            </div>
          ) : <div className="muted">—</div>,
        };
      default:
        return null;
    }
  }, [step, decided, contest, weak, verify, bank, cfs]);

  if (err) {
    return (
      <div>
        <PageHead eyebrow="Demo · Mode A" title="Guided journey" />
        <ServiceDown err={err} />
      </div>
    );
  }

  if (!bank || !steps.length || !decided) {
    return (
      <div>
        <PageHead eyebrow="Demo · Mode A" title="Guided journey" />
        <div className="muted">Running Priya’s application through the live pipeline…</div>
      </div>
    );
  }

  return (
    <div>
      <PageHead
        eyebrow="Demo · Mode A"
        title="Guided journey"
        lead={`One rejected applicant at ${bank.bank.name}, followed from application to contest to audit. Every number on this page comes from a live call to the RegContest service.`}
        right={<Link className="btn" to="/demo/console">Open Mode B: live console →</Link>}
      />

      <Callout tone="mut">
        <strong>{bank.bank.name}</strong> — {bank.bank.disclaimer}
      </Callout>

      <Lanes lanes={bank.architecture.lanes} activeLane={step?.actor} />

      <div className="step-shell">
        <div className="step-rail">
          {steps.map((s, n) => (
            <button
              key={s.key}
              className={"step-dot" + (n === i ? " active" : "") + (n < i ? " done" : "")}
              onClick={() => setI(n)}
              title={s.title}
            >
              <span className="n">{s.n}</span>
              <span className="t">{s.title}</span>
            </button>
          ))}
        </div>

        <div className="step-body">
          <div className="card">
            <div className="card-pad">
              <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                <Badge tone={LANE_TONE[step.actor] || "acc"} dot>
                  {bank.architecture.lanes.find((l) => l.id === step.actor)?.label || step.actor}
                </Badge>
                {step.api && <code className="api-chip">{step.api}</code>}
              </div>
              <h2 style={{ margin: "12px 0 8px", fontSize: 22, letterSpacing: "-.01em" }}>
                {step.n}. {step.title}
              </h2>
              <p style={{ color: "var(--muted)", lineHeight: 1.65, margin: 0 }}>{step.body}</p>
            </div>

            {panel && (
              <div className="card-pad" style={{ borderTop: "1px solid var(--line, rgba(127,127,127,.18))" }}>
                <div className="section-title" style={{ marginTop: 0 }}>{panel.title}</div>
                {panel.body}
              </div>
            )}
          </div>

          <div style={{ display: "flex", gap: 10, marginTop: 16 }}>
            <button className="btn" onClick={() => setI((v) => Math.max(0, v - 1))} disabled={i === 0}>
              ← Previous
            </button>
            <button
              className="btn primary"
              onClick={() => setI((v) => Math.min(steps.length - 1, v + 1))}
              disabled={i === steps.length - 1}
            >
              Next step →
            </button>
            <span className="muted" style={{ alignSelf: "center", fontSize: 13.5 }}>
              Step {i + 1} of {steps.length}
            </span>
          </div>
        </div>
      </div>

      <div className="section-title">Where RegContest sits</div>
      <Callout tone="accent">{bank.architecture.claim}</Callout>
      <div className="grid cols-2">
        {bank.architecture.lanes.map((lane) => (
          <div key={lane.id} className="card">
            <div className="card-pad">
              <Badge tone={LANE_TONE[lane.id] || "mut"}>{lane.label}</Badge>
              <div style={{ marginTop: 12, display: "grid", gap: 10 }}>
                {bank.architecture.nodes.filter((n) => n.lane === lane.id).map((n) => (
                  <div key={n.id}>
                    <div style={{ fontWeight: 650, fontSize: 14.5 }}>{n.label}</div>
                    <div className="muted" style={{ fontSize: 13.5, lineHeight: 1.55 }}>{n.detail}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
