// Mode A v2 — the journey with the AI/ML content and all six Phase-2
// capabilities on screen, ending with what has NOT been done.
//
// The v1 journey (pages/DemoJourney.jsx) is untouched and still routed at
// /demo/journey. This is an additional narration of the same system: every
// panel is filled from a live call to the vertical-slice service, and where a
// number comes from a committed evaluation run rather than this request, the
// panel says so.
//
// The zero-knowledge step is deliberately on-demand: the proof takes about a
// second to build and the same again to verify, and that cost is part of the
// finding rather than something to hide behind a spinner on page load.

import React, { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { PageHead, Badge, Callout, Metric } from "../lib/ui.jsx";
import { api, ApiDown, bandLabel, featureLabel, featureValue } from "../lib/api.js";

const LANE_TONE = { customer: "info", bank: "mut", regcontest: "acc", oversight: "warn" };

/**
 * Two different failures look identical if you only print the message, and the
 * distinction is the whole diagnosis:
 *
 *   ApiDown  — nothing is listening; the service was never started.
 *   404      — the service IS running, but it predates the /v2 router. `make serve`
 *              runs uvicorn without --reload, so a process started before the v2
 *              code existed will serve /v1 happily and 404 every /v2 route.
 *
 * The second is the common one during development, and telling the user their
 * service "isn't running" when /v1 works fine sends them the wrong way.
 */
function ServiceDown({ err }) {
  const msg = String(err?.message || err || "");
  const stale = !(err instanceof ApiDown) && /404|not found/i.test(msg);

  if (stale) {
    return (
      <Callout tone="warn">
        <strong>The service is running, but it doesn’t have the v2 routes yet.</strong>
        <div style={{ marginTop: 8, color: "var(--muted)", fontSize: 14.5, lineHeight: 1.6 }}>
          Every <code>/v2</code> endpoint returns 404 while <code>/v1</code> works, which means the
          backend process was started before the v2 router existed. <code>make serve</code> runs
          uvicorn <em>without</em> <code>--reload</code>, so it will never pick the change up on its
          own. Restart both processes:
          <pre style={{ margin: "10px 0 0", padding: "10px 12px", background: "var(--code-bg, rgba(127,127,127,.10))", borderRadius: 8, overflowX: "auto", fontSize: 13 }}>
{`# terminal 1 — stop it (Ctrl-C), then:
cd regcontest-vertical-slice
make serve

# terminal 2 — stop it (Ctrl-C), then:
cd webapp
npm run dev`}
          </pre>
          <div style={{ marginTop: 8 }}>
            The dev server needs restarting too: the <code>/v2</code> proxy was added to{" "}
            <code>vite.config.js</code>, and Vite does not hot-reload proxy configuration.
          </div>
          <div style={{ marginTop: 8, fontSize: 13 }} className="muted">{msg}</div>
        </div>
      </Callout>
    );
  }

  return (
    <Callout tone="bad">
      <strong>The RegContest service isn’t running.</strong>
      <div style={{ marginTop: 8, color: "var(--muted)", fontSize: 14.5, lineHeight: 1.6 }}>
        This page runs against the real backend — nothing here is mocked. Start it with:
        <pre style={{ margin: "10px 0 0", padding: "10px 12px", background: "var(--code-bg, rgba(127,127,127,.10))", borderRadius: 8, overflowX: "auto", fontSize: 13 }}>
{`cd regcontest-vertical-slice
make serve      # or: python -m uvicorn regcontest.service:app --port 8000`}
        </pre>
        <div style={{ marginTop: 8, fontSize: 13 }} className="muted">{msg}</div>
      </div>
    </Callout>
  );
}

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

/** Bulleted list used by the ZK scope and gap panels. */
function Points({ items, tone }) {
  return (
    <ul style={{ margin: "6px 0 0", paddingLeft: 18, color: `var(--${tone || "muted"})`, fontSize: 13.8, lineHeight: 1.65 }}>
      {items.map((t, i) => <li key={i} style={{ marginBottom: 4 }}>{t}</li>)}
    </ul>
  );
}

/**
 * Per-step accountability: what this step claims, how that claim is checked,
 * how it is achieved, and what it is worth to each side. Served from
 * `journey_v2.STEP_EVIDENCE` so the prose and the code cannot drift apart.
 */
function Evidence({ ev }) {
  if (!ev) return null;
  const row = (label, text, tone) => (
    <div style={{ marginBottom: 12 }}>
      <div className="section-title" style={{ marginTop: 0, marginBottom: 4, color: `var(--${tone || "muted"})` }}>
        {label}
      </div>
      <div style={{ fontSize: 13.8, lineHeight: 1.65 }}>{text}</div>
    </div>
  );
  return (
    <>
      <Callout tone="accent"><strong>Claim.</strong> {ev.claim}</Callout>
      <div style={{ marginTop: 14 }}>
        {row("How this is verified", ev.verified_by, "green")}
        {row("How it is achieved", ev.mechanism)}
      </div>
      <div className="grid cols-2">
        <div className="card">
          <div className="card-pad">
            <Badge tone="mut">What the bank gets</Badge>
            <div style={{ marginTop: 8, fontSize: 13.8, lineHeight: 1.65 }}>{ev.for_bank}</div>
          </div>
        </div>
        <div className="card">
          <div className="card-pad">
            <Badge tone="info">What the customer gets</Badge>
            <div style={{ marginTop: 8, fontSize: 13.8, lineHeight: 1.65 }}>{ev.for_customer}</div>
          </div>
        </div>
      </div>
      {ev.honest_note && (
        <Callout tone="warn"><strong>Scope.</strong> {ev.honest_note}</Callout>
      )}
    </>
  );
}

export default function DemoJourneyV2() {
  const [bank, setBank] = useState(null);
  const [steps, setSteps] = useState([]);
  const [decided, setDecided] = useState(null);
  const [model, setModel] = useState(null);
  const [region, setRegion] = useState(null);
  const [gaps, setGaps] = useState(null);
  const [contest, setContest] = useState(null);
  const [weak, setWeak] = useState(null);
  const [verify, setVerify] = useState(null);
  const [drift, setDrift] = useState(null);
  const [driftScenario, setDriftScenario] = useState("clause_threshold");
  const [driftBusy, setDriftBusy] = useState(false);
  const [second, setSecond] = useState(null);
  const [zk, setZk] = useState(null);
  const [zkBusy, setZkBusy] = useState(false);
  const [zkErr, setZkErr] = useState(null);
  const [err, setErr] = useState(null);
  const [i, setI] = useState(0);

  const changes = useMemo(() => {
    const cfs = decided?.artifact?.minimal_counterfactuals || [];
    return cfs.length ? cfs[0].changes.map((c) => ({ feature: c.feature, to: c.to })) : [];
  }, [decided]);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const [b, j, d, m, rg, gp] = await Promise.all([
          api.bank(), api.v2.journey(), api.v2.decideFlow("priya"),
          api.v2.model(), api.v2.region(), api.v2.gaps(),
        ]);
        if (!alive) return;
        setBank(b); setSteps(j.steps); setDecided(d);
        setModel(m); setRegion(rg); setGaps(gp);

        const id = d.artifact.decision_id;
        const cfs = d.artifact.minimal_counterfactuals || [];
        const ch = cfs.length ? cfs[0].changes.map((c) => ({ feature: c.feature, to: c.to })) : [];

        const [ok, notEnough, v, dr, sc] = await Promise.all([
          ch.length ? api.contest(id, ch) : Promise.resolve(null),
          api.contest(id, [{ feature: "existing_emi_monthly", to: 13500 }]),
          api.verify(id),
          ch.length ? api.v2.drift(id, ch, "clause_threshold") : Promise.resolve(null),
          api.v2.secondUseCase(),
        ]);
        if (!alive) return;
        setContest(ok); setWeak(notEnough); setVerify(v); setDrift(dr); setSecond(sc);
      } catch (e) {
        if (alive) setErr(e);
      }
    })();
    return () => { alive = false; };
  }, []);

  async function runDrift(scenario) {
    if (!decided || !changes.length) return;
    setDriftScenario(scenario);
    setDriftBusy(true);
    try {
      setDrift(await api.v2.drift(decided.artifact.decision_id, changes, scenario));
    } finally {
      setDriftBusy(false);
    }
  }

  async function runZk() {
    if (!decided || !changes.length) return;
    setZkBusy(true); setZkErr(null);
    try {
      const built = await api.v2.zkProve(decided.artifact.decision_id, changes);
      const checked = await api.v2.zkVerify(built.proof);
      setZk({ built, checked });
    } catch (e) {
      setZkErr(e);
    } finally {
      setZkBusy(false);
    }
  }

  const step = steps[i];
  const cfs = decided?.artifact?.minimal_counterfactuals || [];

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

      case "model": {
        const cmp = model?.comparison_real;
        return {
          title: "The scorer, and the price of constraining it",
          body: (
            <>
              <div className="grid cols-3" style={{ marginBottom: 14 }}>
                <Metric k="Model" value={model?.kind || "—"} tone="accent"
                        foot={<span className="muted">{model?.n_trees ? `${model.n_trees} trees` : "analytic fallback"}</span>} />
                <Metric k="Score" value={decided.score?.toFixed(4)} tone="accent"
                        foot={<span className="muted">approve ≥ {model?.cutoffs?.approve}</span>} />
                <Metric k="Monotone features" value={Object.keys(model?.monotone_directions || {}).length} />
              </div>

              {cmp && (
                <>
                  <div className="section-title" style={{ marginTop: 4 }}>
                    Measured on real data (n={cmp.n}, test {cmp.n_test})
                  </div>
                  <div style={{ overflowX: "auto" }}>
                    <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13.8 }}>
                      <thead>
                        <tr style={{ textAlign: "left", color: "var(--muted)" }}>
                          <th style={{ padding: "6px 8px" }}>Model</th>
                          <th style={{ padding: "6px 8px", textAlign: "right" }}>AUC</th>
                          <th style={{ padding: "6px 8px", textAlign: "right" }}>KS</th>
                          <th style={{ padding: "6px 8px" }}>Monotone?</th>
                        </tr>
                      </thead>
                      <tbody>
                        {cmp.models.map((r) => {
                          const chosen = r.model.includes("monotone");
                          return (
                            <tr key={r.model} style={{ borderTop: "1px solid var(--border)" }}>
                              <td style={{ padding: "7px 8px", fontWeight: chosen ? 700 : 500 }}>{r.model}</td>
                              <td style={{ padding: "7px 8px", textAlign: "right", fontVariantNumeric: "tabular-nums" }}>{r.auc.toFixed(4)}</td>
                              <td style={{ padding: "7px 8px", textAlign: "right", fontVariantNumeric: "tabular-nums" }}>{r.ks.toFixed(4)}</td>
                              <td style={{ padding: "7px 8px" }}>
                                <Badge tone={r.monotone.startsWith("yes") ? "ok" : r.monotone.startsWith("no") ? "bad" : "mut"}>
                                  {r.monotone}
                                </Badge>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                  <Callout tone="accent">{model.why_monotone}</Callout>
                </>
              )}

              <div className="section-title">Top contributions for this application</div>
              <KV rows={(decided.contributions || []).map((c) => [
                featureLabel(c.feature), `${c.direction} ${c.magnitude}`,
              ])} />
            </>
          ),
        };
      }

      case "flow":
        return {
          title: "Agent trace",
          body: (
            <>
              <div className="grid cols-2" style={{ marginBottom: 12 }}>
                <Metric k="Trace complete" value={decided.trace_complete ? "YES" : "NO"}
                        tone={decided.trace_complete ? "green" : "red"}
                        foot={<span className="muted">every feature consumed</span>} />
                <Metric k="Matches single pipeline" value={decided.flow_matches_single_pipeline ? "YES" : "NO"}
                        tone={decided.flow_matches_single_pipeline ? "green" : "red"}
                        foot={<span className="muted">bit-identical outcome</span>} />
              </div>
              <div style={{ display: "grid", gap: 8 }}>
                {(decided.agent_trace || []).map((ag) => (
                  <div key={ag.agent_id} className="cf-row">
                    <div>
                      <div style={{ fontWeight: 600 }}>{ag.agent_id}</div>
                      <div className="muted" style={{ fontSize: 12.5, marginTop: 2 }}>{ag.role}</div>
                      <div className="muted" style={{ fontSize: 12, marginTop: 3 }}>
                        consumes {ag.consumed.length} · produces {ag.produced.join(", ") || "—"}
                      </div>
                    </div>
                    <Badge tone="mut">{ag.duration_ms} ms</Badge>
                  </div>
                ))}
              </div>
              <Callout tone="warn">
                Scoped honestly: these agents are deterministic and the outcome is identical to the
                single-call pipeline. What is demonstrated is per-step provenance the artifact can
                span — not autonomy.
              </Callout>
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
                ["score certificates", decided.certificate_count],
                ["agent trace steps", (a.agent_trace || []).length],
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

      case "recourse":
        return {
          title: `Decision: ${bandLabel(decided.decision)}`,
          body: cfs.length ? (
            <>
              <div className="muted" style={{ fontSize: 14, marginBottom: 10 }}>
                Each of these was run through the full pipeline at generation time and observed
                to return APPROVED — they are verified witnesses, not post-hoc explanations.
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

      case "region": {
        const esc = region?.escalation;
        return {
          title: "Re-decidable region, measured",
          body: esc ? (
            <>
              <div className="grid cols-3" style={{ marginBottom: 12 }}>
                <Metric k="Phase-1 (witness)" value={esc.witness.escalation_rate_pct} unit="%"
                        tone="amber" foot={<span className="muted">escalated</span>} />
                <Metric k="Phase-2 (certificates)" value={esc.certificates.escalation_rate_pct} unit="%"
                        tone="green" foot={<span className="muted">escalated</span>} />
                <Metric k="Reduction" value={region.enlargement?.escalation_reduction_pts} unit=" pts"
                        tone="accent" />
              </div>
              <div className="grid cols-2" style={{ marginBottom: 10 }}>
                <Metric k="Unsound (witness)" value={esc.witness.unsound_auto_decisions} tone="green" />
                <Metric k="Unsound (certificates)" value={esc.certificates.unsound_auto_decisions} tone="green" />
              </div>
              <Callout tone="ok">{region.note}</Callout>
              <div className="muted" style={{ fontSize: 12.5, marginTop: 8 }}>
                From the committed evaluation run (<code>eval_results.json</code>), not this request.
              </div>
            </>
          ) : <div className="muted">Region data unavailable — run <code>make eval</code>.</div>,
        };
      }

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

      case "drift": {
        const SCENARIOS = [
          ["clause_threshold", "Threshold moves"],
          ["policy_bundle", "Policy bundle revised"],
          ["model", "Scorer retrained"],
        ];
        return {
          title: "Stale-promise guard",
          body: (
            <>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
                {SCENARIOS.map(([id, label]) => (
                  <button
                    key={id}
                    className={"btn sm" + (driftScenario === id ? " primary" : "")}
                    onClick={() => runDrift(id)}
                    disabled={driftBusy}
                  >
                    {label}
                  </button>
                ))}
              </div>

              {!drift ? <div className="muted">—</div> : (
                <>
                  <Callout tone="mut">{drift.scenario_description}</Callout>
                  <div className="grid cols-2" style={{ margin: "12px 0" }}>
                    <Metric k="Under current deployment" value={bandLabel(drift.under_current_policy.result)}
                            tone={drift.under_current_policy.result === "approved" ? "green" : "amber"} />
                    <Metric k="Under drifted deployment" value={bandLabel(drift.under_drifted_policy.result)}
                            tone={drift.under_drifted_policy.result === "escalated" ? "amber" : "red"} />
                  </div>
                  <div className="grid cols-2" style={{ marginBottom: 12 }}>
                    <Metric k="Drift grade" value={drift.drift_grade} tone="amber" />
                    <Metric k="Findings" value={(drift.findings || []).join(", ") || "—"} />
                  </div>

                  {driftScenario === "model" && (
                    <KV rows={[
                      ["Artifact scored by", <code key="a">{drift.artifact_model_version}</code>],
                      ["Currently deployed", <code key="b">{drift.current_model_version}</code>],
                    ]} />
                  )}

                  <Callout tone={drift.blocked ? "ok" : "bad"}>
                    {drift.under_drifted_policy.reason}
                  </Callout>

                  {driftScenario === "model" && (
                    <Callout tone="warn">
                      <strong>What “model drift” means here.</strong>{" "}
                      <span className="muted">{drift.what_model_drift_means}</span>
                    </Callout>
                  )}

                  <div className="muted" style={{ fontSize: 13.5, marginTop: 8 }}>{drift.note}</div>
                </>
              )}
            </>
          ),
        };
      }

      case "zk": {
        const scope = gaps?.zk_scope;
        return {
          title: "Zero-knowledge dominance proof",
          body: (
            <>
              {!zk && (
                <>
                  <div className="muted" style={{ fontSize: 14, marginBottom: 10 }}>
                    Building the proof takes about a second, and verifying it takes about the same.
                    That cost is part of the result — it is not hidden behind page load.
                  </div>
                  <button className="btn primary" onClick={runZk} disabled={zkBusy || !changes.length}>
                    {zkBusy ? "Proving…" : "Generate the proof"}
                  </button>
                </>
              )}
              {zkErr && <Callout tone="bad">{String(zkErr.message || zkErr)}</Callout>}

              {zk && (
                <>
                  <div className="grid cols-3" style={{ marginBottom: 12 }}>
                    <Metric k="Verified" value={zk.checked.ok ? "PASS" : "FAIL"}
                            tone={zk.checked.ok ? "green" : "red"} />
                    <Metric k="Implies" value={bandLabel(zk.checked.implies_redecision || "—")} tone="green" />
                    <Metric k="Range bits" value={zk.built.proof.n_range_bits} />
                  </div>
                  <div className="grid cols-3" style={{ marginBottom: 12 }}>
                    <Metric k="Prove" value={Math.round(zk.built.proof.prove_ms)} unit="ms" tone="amber" />
                    <Metric k="Verify" value={Math.round(zk.checked.verify_ms)} unit="ms" tone="amber" />
                    <Metric k="Proof size" value={(zk.built.size_bytes / 1024).toFixed(0)} unit=" KiB" />
                  </div>

                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 10 }}>
                    <Badge tone={zk.built.mode === "committed" ? "ok" : "warn"} dot>
                      {zk.built.mode === "committed"
                        ? "Schema v2 — committed certificate"
                        : "Legacy — cleartext certificate point"}
                    </Badge>
                    <Badge tone="mut">disclosed leaf: {zk.built.disclosed_leaf}</Badge>
                  </div>

                  <Callout tone="ok">
                    The verifier used the proof and the public statement only — no artifact lookup,
                    no model, no bank cooperation. Compare with the plain re-decision at{" "}
                    <strong>{contest?.latency_ms} ms</strong>: zero knowledge costs roughly three
                    orders of magnitude more.
                  </Callout>

                  {zk.built.mode === "committed" ? (
                    <Callout tone="accent">
                      Because this artifact is <strong>schema v2</strong>, the certificate point is
                      published only as a Pedersen commitment. Dominance is proved against the
                      committed point homomorphically, so <strong>nothing applicant-derived</strong> —
                      not her contested values, not her position at decision time — reaches the
                      verifier. Only <code>certificate_commitments</code> is disclosed;{" "}
                      <code>inputs</code> and <code>score_certificates</code> stay sealed.
                    </Callout>
                  ) : (
                    <Callout tone="warn">
                      This artifact predates schema v2, so the certificate point travels in the
                      clear. Certificate points are applicant-derived, so this mode discloses her
                      position at decision time.
                    </Callout>
                  )}

                  {scope && (
                    <div className="grid cols-2" style={{ marginTop: 14 }}>
                      <div className="card">
                        <div className="card-pad">
                          <Badge tone="ok">Hidden from the verifier</Badge>
                          <Points items={scope.hides} />
                          <div className="muted" style={{ fontSize: 12.5, marginTop: 8 }}>
                            Withheld: {zk.built.contested_values_withheld.map(featureLabel).join(", ")}
                          </div>
                        </div>
                      </div>
                      <div className="card">
                        <div className="card-pad">
                          <Badge tone="warn">Still revealed</Badge>
                          <Points items={scope.still_reveals} />
                        </div>
                      </div>
                    </div>
                  )}
                  {scope?.closed_in_schema_v2 && (
                    <Callout tone="mut">
                      <strong>How schema v2 closes the decision-time leak:</strong>{" "}
                      <span className="muted">{scope.closed_in_schema_v2}</span>
                    </Callout>
                  )}
                </>
              )}
            </>
          ),
        };
      }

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

      case "second":
        return {
          title: "Card-limit change, same pipeline",
          body: second ? (
            <>
              <div className="grid cols-3" style={{ marginBottom: 12 }}>
                <Metric k="Decision" value={bandLabel(second.decision)} tone="red" />
                <Metric k="Score" value={second.score?.toFixed(4)} tone="accent" />
                <Metric k="Re-decision" value={bandLabel(second.contest?.result || "—")}
                        tone="green" foot={<span className="muted">model invoked: {String(second.contest?.model_invoked)}</span>} />
              </div>
              <div className="section-title">Different features, different directions</div>
              <KV rows={Object.entries(second.monotone_directions).map(([f, d]) => [
                featureLabel(f), `${d > 0 ? "higher is better" : "lower is better"} · ${featureValue(f, second.features[f])}`,
              ])} />
              <div className="section-title">Binding clause</div>
              <div className="muted" style={{ fontSize: 13.8 }}>{second.regulation}</div>
              <Callout tone="accent">{second.note}</Callout>
            </>
          ) : <div className="muted">—</div>,
        };

      case "gaps":
        return {
          title: "Not done — stated, not implied",
          body: gaps ? (
            <>
              <Callout tone="mut">{gaps.principle}</Callout>
              <div style={{ display: "grid", gap: 12, marginTop: 12 }}>
                {gaps.open_gaps.map((g) => (
                  <div key={g.item} className="card">
                    <div className="card-pad">
                      <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                        <strong style={{ fontSize: 15 }}>{g.item}</strong>
                        <Badge tone={g.status === "not_run" ? "warn" : "mut"}>{g.status.replace(/_/g, " ")}</Badge>
                      </div>
                      <div style={{ marginTop: 10, display: "grid", gap: 6, fontSize: 13.8, lineHeight: 1.6 }}>
                        <div><span className="muted">Exists: </span>{g.what_exists}</div>
                        <div><span className="muted">Missing: </span><strong>{g.what_is_missing}</strong></div>
                        <div><span className="muted">Why: </span>{g.why}</div>
                        <div className="muted" style={{ fontSize: 12.5 }}><code>{g.reference}</code></div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </>
          ) : <div className="muted">—</div>,
        };

      default:
        return null;
    }
  }, [step, decided, model, region, gaps, contest, weak, verify, drift, driftScenario,
      driftBusy, second, zk, zkBusy, zkErr, bank, cfs, changes]);

  if (err) {
    return (
      <div>
        <PageHead eyebrow="Demo · Mode A (v2)" title="Guided journey — v2" />
        <ServiceDown err={err} />
      </div>
    );
  }

  if (!bank || !steps.length || !decided) {
    return (
      <div>
        <PageHead eyebrow="Demo · Mode A (v2)" title="Guided journey — v2" />
        <div className="muted">Running Priya’s application through the live pipeline…</div>
      </div>
    );
  }

  return (
    <div>
      <PageHead
        eyebrow="Demo · Mode A (v2)"
        title="Guided journey — v2"
        lead={`The same rejected applicant at ${bank.bank.name}, narrated so the model, the six Phase-2 capabilities and the unfinished work are all visible. Every number comes from a live call, except where a panel says it comes from a committed evaluation run.`}
        right={<Link className="btn" to="/demo/journey">v1 journey →</Link>}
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
                {step.covers && <Badge tone="acc">ESA item {step.covers}</Badge>}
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

            {step.evidence && (
              <div className="card-pad" style={{ borderTop: "1px solid var(--line, rgba(127,127,127,.18))", background: "var(--surface-2)" }}>
                <div className="section-title" style={{ marginTop: 0 }}>Evidence &amp; impact</div>
                <Evidence ev={step.evidence} />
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
