// Mode B — the same journey as actual product screens.
//
// Three surfaces the three real actors would each see:
//   Customer    — a phone-framed lending app: apply, read the decision, contest it.
//   Underwriter — Meridian's back-office queue: inspect the artifact, verify it.
//   Auditor     — signature/§6 checks and selective Merkle disclosure.
//
// All three are wired to the live service. The customer screen lets you edit
// the application and contest with arbitrary values, so the escalation path is
// reachable by hand, not just the scripted happy path.

import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { PageHead, Badge, Callout, Metric } from "../lib/ui.jsx";
import { api, bandLabel, bandTone, featureLabel, featureValue, inr } from "../lib/api.js";

const SCREENS = [
  { id: "customer", label: "Customer app", ic: "▢" },
  { id: "officer", label: "Underwriter console", ic: "▤" },
  { id: "auditor", label: "Auditor view", ic: "❏" },
];

const EDITABLE = [
  { f: "monthly_income", step: 1000, min: 0 },
  { f: "existing_emi_monthly", step: 500, min: 0 },
  { f: "requested_emi", step: 500, min: 0 },
  { f: "cibil_score", step: 5, min: 300, max: 900 },
  { f: "employment_tenure_months", step: 1, min: 0 },
];

function ServiceDown({ err }) {
  return (
    <Callout tone="bad">
      <strong>The RegContest service isn’t running.</strong>
      <div style={{ marginTop: 8, color: "var(--muted)", fontSize: 14.5, lineHeight: 1.6 }}>
        These screens call the real backend — nothing is mocked. Start it with:
        <pre style={{ margin: "10px 0 0", padding: "10px 12px", background: "rgba(127,127,127,.10)", borderRadius: 8, overflowX: "auto", fontSize: 13 }}>
{`cd regcontest-vertical-slice
make serve      # or: python -m uvicorn regcontest.service:app --port 8000`}
        </pre>
        <div style={{ marginTop: 8, fontSize: 13 }} className="muted">{String(err?.message || err)}</div>
      </div>
    </Callout>
  );
}

/* ------------------------------------------------------------ customer --- */

function CustomerScreen({ bank, personas, state, actions }) {
  const { pid, form, result, contestResult, contestDraft, busy } = state;
  const d = result;
  const cfs = d?.artifact?.minimal_counterfactuals || [];

  return (
    <div className="screen-split">
      <div>
        <div className="phone">
          <div className="phone-notch" />
          <div className="phone-screen">
            <div className="mbank-head">
              <div className="mbank-logo">{bank.bank.short_name[0]}</div>
              <div>
                <div className="mbank-name">{bank.bank.short_name}</div>
                <div className="mbank-sub">{bank.bank.product}</div>
              </div>
            </div>

            {!d && (
              <div className="mbank-body">
                <div className="mbank-title">Your application</div>
                {EDITABLE.map(({ f, step, min, max }) => (
                  <label key={f} className="mfield">
                    <span>{featureLabel(f)}</span>
                    <input
                      type="number" value={form[f]} step={step} min={min} max={max}
                      onChange={(e) => actions.setField(f, e.target.value)}
                    />
                  </label>
                ))}
                <button className="btn primary wide" disabled={busy} onClick={actions.submit}>
                  {busy ? "Submitting…" : "Submit application"}
                </button>
              </div>
            )}

            {d && (
              <div className="mbank-body">
                <div className={"decision-hero " + bandTone(d.decision)}>
                  <div className="dh-label">Decision</div>
                  <div className="dh-value">{bandLabel(d.decision)}</div>
                </div>

                {d.binding_clauses?.length > 0 && (
                  <div className="mnote bad">
                    <strong>Why:</strong> {d.binding_clauses[0].regulation_human}
                  </div>
                )}

                {cfs.length > 0 && (
                  <>
                    <div className="mbank-title" style={{ marginTop: 14 }}>What would change this</div>
                    {cfs.map((c) => (
                      <button
                        key={c.cf_id}
                        className={"cf-pick" + (contestDraft?.cf_id === c.cf_id ? " on" : "")}
                        onClick={() => actions.pickCf(c)}
                      >
                        <div style={{ fontWeight: 600, fontSize: 13.5 }}>{c.description}</div>
                        <div className="muted" style={{ fontSize: 12 }}>
                          {c.actionability} actionability · {c.temporal_validity}
                        </div>
                      </button>
                    ))}
                  </>
                )}

                {contestDraft && (
                  <>
                    <div className="mbank-title" style={{ marginTop: 14 }}>Contest this decision</div>
                    {contestDraft.changes.map((c, ix) => (
                      <label key={c.feature} className="mfield">
                        <span>{featureLabel(c.feature)}</span>
                        <input
                          type="number" value={c.to}
                          onChange={(e) => actions.setContestVal(ix, e.target.value)}
                        />
                      </label>
                    ))}
                    <button className="btn primary wide" disabled={busy} onClick={actions.contest}>
                      {busy ? "Submitting…" : "Submit contest"}
                    </button>
                    <div className="muted" style={{ fontSize: 11.5, marginTop: 6, lineHeight: 1.5 }}>
                      Edit the value to try a change too small to prove — the runtime will escalate
                      instead of guessing.
                    </div>
                  </>
                )}

                {contestResult && (
                  <div
                    className={"contest-out " + bandTone(contestResult.result)}
                    ref={(el) => el && el.scrollIntoView({ behavior: "smooth", block: "nearest" })}
                  >
                    <div className="co-top">
                      <strong>{bandLabel(contestResult.result)}</strong>
                      <Badge tone={contestResult.model_invoked ? "bad" : "ok"}>
                        model {contestResult.model_invoked ? "re-run" : "not called"}
                      </Badge>
                    </div>
                    <div className="co-reason">{contestResult.reason}</div>
                    <div className="muted" style={{ fontSize: 11.5, marginTop: 6 }}>
                      answered in {contestResult.latency_ms} ms
                    </div>
                  </div>
                )}

                <button className="btn wide" style={{ marginTop: 12 }} onClick={actions.reset}>
                  Start over
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      <div>
        <div className="section-title" style={{ marginTop: 0 }}>Try a different applicant</div>
        <div style={{ display: "grid", gap: 8, marginBottom: 18 }}>
          {personas.map((p) => (
            <button
              key={p.id}
              className={"persona-row" + (pid === p.id ? " on" : "")}
              onClick={() => actions.loadPersona(p.id)}
            >
              <div className="pav">{p.avatar}</div>
              <div style={{ textAlign: "left", flex: 1 }}>
                <div style={{ fontWeight: 650 }}>{p.name}</div>
                <div className="muted" style={{ fontSize: 12.5 }}>{p.blurb}</div>
              </div>
              <Badge tone={bandTone(p.expected_band)}>{bandLabel(p.expected_band)}</Badge>
            </button>
          ))}
        </div>

        {d?.persona?.story && (
          <Callout tone="accent">
            <strong>{d.persona.name}</strong>
            <div style={{ marginTop: 6, fontSize: 14, lineHeight: 1.6 }}>{d.persona.story}</div>
          </Callout>
        )}

        {d && !d.band_matches_note && (
          <Callout tone="warn">
            Live outcome (<strong>{bandLabel(d.decision)}</strong>) differs from this persona’s
            documented expectation (<strong>{bandLabel(d.expected_band)}</strong>). The model was
            probably retrained — the UI reports this rather than hiding it.
          </Callout>
        )}
      </div>
    </div>
  );
}

/* ----------------------------------------------------------- underwriter --- */

function OfficerScreen({ bank, state }) {
  const d = state.result;
  if (!d) return <Callout tone="mut">Submit an application on the customer screen first.</Callout>;
  const a = d.artifact;

  return (
    <div>
      <div className="grid cols-4">
        <Metric k="Decision" value={bandLabel(d.decision)} tone={d.decision === "approved" ? "green" : d.decision === "rejected" ? "red" : "amber"} />
        <Metric k="Score" value={d.score?.toFixed(4)} tone="accent"
                foot={<span className="muted">cutoff {bank.thresholds.approve_cutoff}</span>} />
        <Metric k="FOIR" value={d.features?.foir?.toFixed(3)}
                tone={d.features?.foir <= bank.thresholds.foir_cap ? "green" : "red"}
                foot={<span className="muted">cap {bank.thresholds.foir_cap}</span>} />
        <Metric k="Artifact" value={a.artifact_version} foot={<span className="muted">{a.model_version}</span>} />
      </div>

      <div className="section-title">Bound policy clauses</div>
      <div className="table-wrap">
        <table className="table">
          <thead><tr><th>Clause</th><th>Regulation</th><th>Actual</th><th>Threshold</th><th>Outcome</th></tr></thead>
          <tbody>
            {(a.bound_policy_clauses || []).map((c) => (
              <tr key={c.clause_id}>
                <td>{c.title}</td>
                <td className="muted">{c.regulation_ref}</td>
                <td>{Number(c.actual_value).toFixed(3)}</td>
                <td>{Number(c.threshold).toFixed(3)}</td>
                <td><Badge tone={c.outcome === "pass" ? "ok" : "bad"}>{c.outcome}</Badge></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="section-title">Derivation — inputs behind the decision</div>
      <div className="grid cols-3">
        {Object.entries(d.features || {}).map(([k, v]) => (
          <Metric key={k} k={featureLabel(k)} value={featureValue(k, v)} />
        ))}
      </div>

      {(a.appeal_path?.options || []).length > 0 && (
        <>
          <div className="section-title">Appeal path offered to the customer</div>
          <div style={{ display: "grid", gap: 10 }}>
            {a.appeal_path.options.map((o) => (
              <div key={o.option_id} className="card"><div className="card-pad">
                <div style={{ fontWeight: 650 }}>{o.description}</div>
                <div className="muted" style={{ fontSize: 13, marginTop: 4 }}>
                  {o.evidence_type} · satisfies {o.would_satisfy.join(", ")} · ~{o.expected_redecision_latency_ms} ms
                </div>
              </div></div>
            ))}
            <div className="muted" style={{ fontSize: 13.5 }}>
              Escalation: {a.appeal_path.escalation} (SLA {a.appeal_path.escalation_sla_hours} h)
            </div>
          </div>
        </>
      )}
    </div>
  );
}

/* --------------------------------------------------------------- auditor --- */

function AuditorScreen({ state, actions }) {
  const d = state.result;
  if (!d) return <Callout tone="mut">Submit an application on the customer screen first.</Callout>;
  const a = d.artifact;
  const v = state.verification || d.validation;

  return (
    <div>
      <Callout tone="accent">
        An auditor checks the exchange without access to the model or the training data —
        signature, completeness, §6 coverage, and per-field Merkle proofs.
      </Callout>

      <div className="section-title">
        Verification{" "}
        <Badge tone={v.valid ? "ok" : "bad"}>{v.valid ? "artifact valid" : "artifact INVALID"}</Badge>
      </div>
      <div className="grid cols-4">
        {Object.entries(v).filter(([k]) => k !== "valid").map(([k, val]) => (
          <Metric key={k} k={k.replace(/_/g, " ")} value={val ? "PASS" : "FAIL"} tone={val ? "green" : "red"} />
        ))}
      </div>
      <button className="btn" style={{ marginTop: 12 }} onClick={actions.reverify} disabled={state.busy}>
        Re-run verification
      </button>

      <div className="section-title">RBI §6 coverage map</div>
      <div className="table-wrap">
        <table className="table">
          <thead><tr><th>Clause</th><th>Obligation</th><th>Satisfied by artifact field</th><th>Status</th></tr></thead>
          <tbody>
            {Object.entries(a.regulation_mapping || {}).map(([k, val]) => (
              <tr key={k}>
                <td><code style={{ fontSize: 12.5 }}>{k}</code></td>
                <td>{val.obligation || "—"}</td>
                <td className="muted"><code style={{ fontSize: 12 }}>{val.artifact_field || "—"}</code></td>
                <td><Badge tone={val.satisfied ? "ok" : "bad"}>{val.satisfied ? "covered" : "gap"}</Badge></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="section-title">Selective disclosure</div>
      <div className="muted" style={{ fontSize: 14, marginBottom: 10 }}>
        Reveal exactly one field with a Merkle inclusion proof against the signed root —
        the verifier learns that field and nothing else.
      </div>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
        {["decision", "inputs", "bound_policy_clauses", "minimal_counterfactuals", "regulation_mapping"].map((f) => (
          <button key={f} className="btn" onClick={() => actions.disclose(f)} disabled={state.busy}>
            {f}
          </button>
        ))}
      </div>
      {state.disclosure && (
        <div className="card"><div className="card-pad">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
            <strong>{state.disclosure.field}</strong>
            <Badge tone="ok">proof of {state.disclosure.proof?.length} hashes</Badge>
          </div>
          <pre className="json-block">{JSON.stringify(state.disclosure.value, null, 2)}</pre>
          <div className="muted" style={{ fontSize: 12.5 }}>
            root <code>{String(state.disclosure.merkle_root).slice(0, 32)}…</code>
          </div>
        </div></div>
      )}

      <div className="section-title">Raw signed artifact</div>
      <details>
        <summary className="muted" style={{ cursor: "pointer", fontSize: 14 }}>
          Show full JSON ({Object.keys(a).length} fields)
        </summary>
        <pre className="json-block tall">{JSON.stringify(a, null, 2)}</pre>
      </details>
    </div>
  );
}

/* ----------------------------------------------------------------- page --- */

export default function DemoConsole() {
  const [bank, setBank] = useState(null);
  const [personas, setPersonas] = useState([]);
  const [err, setErr] = useState(null);
  const [screen, setScreen] = useState("customer");

  const [pid, setPid] = useState("priya");
  const [form, setForm] = useState(null);
  const [result, setResult] = useState(null);
  const [contestDraft, setContestDraft] = useState(null);
  const [contestResult, setContestResult] = useState(null);
  const [verification, setVerification] = useState(null);
  const [disclosure, setDisclosure] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const [b, p] = await Promise.all([api.bank(), api.personas()]);
        if (!alive) return;
        setBank(b); setPersonas(p.personas);
        const d = await api.decidePersona("priya");
        if (!alive) return;
        setResult(d); setForm(d.application);
      } catch (e) { if (alive) setErr(e); }
    })();
    return () => { alive = false; };
  }, []);

  const actions = {
    setField: (f, v) => setForm((s) => ({ ...s, [f]: v === "" ? "" : Number(v) })),
    loadPersona: async (id) => {
      setBusy(true); setErr(null);
      try {
        const d = await api.decidePersona(id);
        setPid(id); setResult(d); setForm(d.application);
        setContestDraft(null); setContestResult(null); setVerification(null); setDisclosure(null);
      } catch (e) { setErr(e); } finally { setBusy(false); }
    },
    submit: async () => {
      setBusy(true); setErr(null);
      try {
        const r = await api.decide({ ...form, subject_ref: `demo_${pid}` });
        // Shape the /v1/decide response like the persona response the screens expect.
        const art = r.artifact;
        setResult({
          persona: personas.find((p) => p.id === pid) || null,
          application: form,
          decision: r.decision,
          score: null,
          features: art.inputs,
          binding_clauses: (art.bound_policy_clauses || []).filter((c) => c.outcome === "fail"),
          contributions: [],
          artifact: art,
          validation: await api.verify(art.decision_id),
          band_matches_note: true,
        });
        setContestDraft(null); setContestResult(null); setVerification(null); setDisclosure(null);
      } catch (e) { setErr(e); } finally { setBusy(false); }
    },
    pickCf: (c) => {
      setContestDraft({ cf_id: c.cf_id, changes: c.changes.map((x) => ({ feature: x.feature, to: x.to })) });
      setContestResult(null);
    },
    setContestVal: (ix, v) =>
      setContestDraft((s) => {
        const changes = s.changes.slice();
        changes[ix] = { ...changes[ix], to: v === "" ? "" : Number(v) };
        return { ...s, changes };
      }),
    contest: async () => {
      setBusy(true); setErr(null);
      try {
        setContestResult(await api.contest(result.artifact.decision_id, contestDraft.changes));
      } catch (e) { setErr(e); } finally { setBusy(false); }
    },
    reverify: async () => {
      setBusy(true);
      try { setVerification(await api.verify(result.artifact.decision_id)); }
      catch (e) { setErr(e); } finally { setBusy(false); }
    },
    disclose: async (f) => {
      setBusy(true);
      try { setDisclosure(await api.disclose(result.artifact.decision_id, f)); }
      catch (e) { setErr(e); } finally { setBusy(false); }
    },
    reset: () => { setResult(null); setContestDraft(null); setContestResult(null); setDisclosure(null); },
  };

  if (err && !bank) {
    return (
      <div>
        <PageHead eyebrow="Demo · Mode B" title="Live console" />
        <ServiceDown err={err} />
      </div>
    );
  }
  if (!bank || !form) {
    return (
      <div>
        <PageHead eyebrow="Demo · Mode B" title="Live console" />
        <div className="muted">Connecting to the RegContest service…</div>
      </div>
    );
  }

  const state = { pid, form, result, contestDraft, contestResult, verification, disclosure, busy };

  return (
    <div>
      <PageHead
        eyebrow="Demo · Mode B"
        title="Live console"
        lead={`The same journey as working screens for each actor at ${bank.bank.name}. Every action calls the running service — edit any value and the outcome changes with it.`}
        right={<Link className="btn" to="/demo/journey">← Mode A: guided journey</Link>}
      />

      {err && <Callout tone="bad">{String(err.message || err)}</Callout>}

      <div className="seg" style={{ marginBottom: 18 }}>
        {SCREENS.map((s) => (
          <button key={s.id} className={screen === s.id ? "on" : ""} onClick={() => setScreen(s.id)}>
            <span style={{ marginRight: 6 }}>{s.ic}</span>{s.label}
          </button>
        ))}
      </div>

      {screen === "customer" && (
        <CustomerScreen bank={bank} personas={personas} state={state} actions={actions} />
      )}
      {screen === "officer" && <OfficerScreen bank={bank} state={state} />}
      {screen === "auditor" && <AuditorScreen state={state} actions={actions} />}
    </div>
  );
}
