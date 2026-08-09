// pages/presentations.jsx — Decks: zeroth review (9 slides), planned mid_term & final_viva.
// Slides re-implemented from scripts/build_zeroth_review_deck.js so the content stays in sync.

// ── Midnight Executive palette (from the build script) ─────────────────
const P = {
  NAVY: "#0F2447",
  NAVY_DEEP: "#081834",
  ICE: "#CADCFC",
  AMBER: "#F2A341",
  RED: "#C84B4B",
  GREEN: "#2F9E70",
  TEXT: "#1A2540",
  MUTED: "#6B7280",
  WHITE: "#FFFFFF",
  CARD: "#F4F6FB",
  ICE_DIM: "#9CB0D9",
};

const SW = 1280;
const SH = 720;
// 1 inch = 96px; pres script uses inches. Conversion factor.
const IN = 96;

// ── Slide stage with scale-to-fit ──────────────────────────────────────
function SlideStage({ children, background = P.WHITE, scale = 1, label = "" }) {
  return (
    <div style={{
      position: "relative",
      width: SW * scale,
      height: SH * scale,
      flex: "0 0 auto",
    }}>
      <div style={{
        position: "absolute",
        top: 0, left: 0,
        width: SW,
        height: SH,
        background,
        transformOrigin: "top left",
        transform: `scale(${scale})`,
        fontFamily: "Calibri, 'IBM Plex Sans', sans-serif",
        color: P.TEXT,
        overflow: "hidden",
        boxShadow: scale < 1 ? "none" : "0 24px 60px -24px rgba(15,36,71,.3)",
        border: scale < 1 ? "1px solid var(--rule)" : "none",
      }}>
        {children}
      </div>
      {label ? <div style={{ position: "absolute", top: 4, left: 6, fontFamily: "var(--mono)", fontSize: 10, letterSpacing: ".12em", color: "var(--ink-4)", textTransform: "uppercase" }}>{label}</div> : null}
    </div>
  );
}

// Helper: positional text/shape using inches → px
const inPx = (n) => n * IN;
function abs(x, y, w, h, extra = {}) {
  return { position: "absolute", left: inPx(x), top: inPx(y), width: inPx(w), height: inPx(h), ...extra };
}

// ── Slide 1 — Title ─────────────────────────────────────────────────────
function Slide1() {
  return (
    <SlideStage background={P.NAVY_DEEP}>
      <div style={{ ...abs(0.7, 0.7, 0.25, 0.25), background: P.AMBER }} />
      <div style={{ ...abs(1.1, 0.55, 6, 0.5), fontFamily: "Calibri", fontSize: 18, fontWeight: 700, color: P.AMBER, letterSpacing: 6, textTransform: "uppercase", display: "flex", alignItems: "center" }}>REGCONTEST</div>
      <div style={{ ...abs(0.7, 2.2, 12, 2.0), fontFamily: "Georgia, 'IBM Plex Serif', serif", fontSize: 64, fontWeight: 700, color: P.WHITE, lineHeight: 1.05 }}>
        Contestability-by-Construction<br/>for Agentic Banking Decisions
      </div>
      <div style={{ ...abs(0.7, 4.45, 11.5, 0.7), fontFamily: "Calibri", fontSize: 24, color: P.ICE, fontStyle: "italic" }}>
        A runtime framework that ships every AI banking decision with a verifiable receipt for contestation.
      </div>
      <div style={{ ...abs(0.7, 6.6, 1.2, 0.04), background: P.AMBER }} />
      <div style={{ ...abs(0.7, 6.75, 8, 0.4), fontFamily: "Calibri", fontSize: 16, color: P.ICE }}>
        Zeroth Review &nbsp;·&nbsp; M.Tech Project &nbsp;·&nbsp; 2026
      </div>
      <div style={{ ...abs(0.7, 7.05, 12, 0.35), fontFamily: "Calibri", fontSize: 14, color: P.ICE_DIM }}>
        AI Governance &amp; Runtime Governance for Agentic Systems in Regulated Banking
      </div>
    </SlideStage>
  );
}

// ── Slide title helpers ─────────────────────────────────────────────────
function SlideTitle({ title, sub }) {
  return (
    <>
      <div style={{ ...abs(0.7, 0.5, 12, 0.6), fontFamily: "Georgia, 'IBM Plex Serif', serif", fontSize: 42, fontWeight: 700, color: P.NAVY }}>{title}</div>
      <div style={{ ...abs(0.7, 1.05, 12, 0.4), fontFamily: "Calibri", fontSize: 18, color: P.MUTED, fontStyle: "italic" }}>{sub}</div>
    </>
  );
}

// ── Slide 2 — Problem ──────────────────────────────────────────────────
function Slide2() {
  return (
    <SlideStage>
      <SlideTitle title="The Problem" sub="A scenario every banking customer recognises" />

      <div style={{ ...abs(0.7, 1.85, 0.5, 0.5), background: P.AMBER, borderRadius: 4, display: "flex", alignItems: "center", justifyContent: "center", color: P.WHITE, fontSize: 26 }}>⏱</div>
      <div style={{ ...abs(1.35, 1.85, 6, 0.5), fontFamily: "Georgia", fontSize: 24, fontWeight: 700, color: P.NAVY, display: "flex", alignItems: "center" }}>
        8 seconds to reject. 14 days to contest.
      </div>

      <div style={{ ...abs(0.7, 2.55, 7.0, 3.5), fontFamily: "Calibri", fontSize: 18, color: P.TEXT, lineHeight: 1.5 }}>
        A customer applies for a personal loan in the bank's app.<br/>
        An AI rejects the application in 8 seconds with a generic <i>"Application not approved"</i> message.<br/><br/>
        She calls customer care. The agent cannot see why the model rejected her.<br/>
        She raises a grievance. <b style={{ color: P.RED }}>14 days later</b>, a human reviewer confirms the rejection.<br/><br/>
        She has lost two weeks. The bank has spent <b>₹2,000+ on manual review</b>. Neither knows what would have changed the outcome.
      </div>

      <div style={{ ...abs(8.4, 1.85, 4.2, 4.7), background: P.NAVY }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: inPx(0.08), height: "100%", background: P.AMBER }} />
        <div style={{ position: "absolute", left: inPx(0.2), top: inPx(0.15), fontSize: 16, fontWeight: 700, color: P.AMBER, letterSpacing: 3, textTransform: "uppercase" }}>Today's reality</div>

        <div style={{ position: "absolute", left: inPx(0.2), top: inPx(0.6), fontFamily: "Georgia", fontSize: 72, fontWeight: 700, color: P.WHITE, lineHeight: 1 }}>8 sec</div>
        <div style={{ position: "absolute", left: inPx(0.2), top: inPx(1.55), fontSize: 16, color: P.ICE }}>to make the decision</div>

        <div style={{ position: "absolute", left: inPx(0.2), top: inPx(2.0), fontFamily: "Georgia", fontSize: 72, fontWeight: 700, color: P.WHITE, lineHeight: 1 }}>14 days</div>
        <div style={{ position: "absolute", left: inPx(0.2), top: inPx(2.95), fontSize: 16, color: P.ICE }}>to process a contestation</div>

        <div style={{ position: "absolute", left: inPx(0.2), top: inPx(3.4), fontFamily: "Georgia", fontSize: 72, fontWeight: 700, color: P.AMBER, lineHeight: 1 }}>0</div>
        <div style={{ position: "absolute", left: inPx(0.2), top: inPx(4.35), fontSize: 16, color: P.ICE }}>standard mechanisms to do better</div>
      </div>

      <div style={{ ...abs(0.7, 6.85, 12, 0.4), fontFamily: "Calibri", fontSize: 16, color: P.MUTED, fontStyle: "italic" }}>
        As banks adopt AI agents, this gap widens — there is no longer a single model to inspect.
      </div>
    </SlideStage>
  );
}

// ── Slide 3 — What I'm Building ────────────────────────────────────────
function Slide3() {
  const cards = [
    { num: "01", title: "Minimal counterfactual", body: "What single change would flip this decision?" },
    { num: "02", title: "Bound policy clauses",   body: "Which exact rules constrained the outcome?" },
    { num: "03", title: "Pre-computed appeal path", body: "What evidence would overturn the decision?" },
    { num: "04", title: "Causal derivation tree", body: "How inputs → policy → decision, fully reconstructible." },
  ];
  const cardW = 2.85, gap = 0.18;
  const totalW = cards.length * cardW + (cards.length - 1) * gap;
  const startX = (13.3 - totalW) / 2;
  return (
    <SlideStage>
      <SlideTitle title="What I'm Building" sub="A decision passport that travels with every AI-driven banking decision" />

      <div style={{ ...abs(0.7, 1.75, 11.9, 1.4), background: P.CARD }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: inPx(0.12), height: "100%", background: P.AMBER }} />
        <div style={{ position: "absolute", left: inPx(0.3), top: inPx(0.1), right: inPx(0.3), bottom: inPx(0.1), fontFamily: "Georgia", fontSize: 22, fontStyle: "italic", color: P.TEXT, lineHeight: 1.3, display: "flex", alignItems: "center" }}>
          <span>Every AI banking decision generates a structured <b style={{ color: P.NAVY }}>Contestability Artifact</b> at decision time — a small, machine-verifiable receipt that says what happened, why, and exactly what would change it.</span>
        </div>
      </div>

      {cards.map((c, i) => {
        const x = startX + i * (cardW + gap);
        return (
          <div key={i} style={{ ...abs(x, 3.55, cardW, 2.7), background: P.WHITE, border: "1px solid #D5DCEA" }}>
            <div style={{ position: "absolute", left: inPx(0.25), top: inPx(0.3), width: inPx(0.45), height: inPx(0.45), background: P.AMBER, borderRadius: 4 }} />
            <div style={{ position: "absolute", right: inPx(0.25), top: inPx(0.25), fontFamily: "Georgia", fontSize: 22, fontWeight: 700, color: P.AMBER }}>{c.num}</div>
            <div style={{ position: "absolute", left: inPx(0.25), top: inPx(0.95), right: inPx(0.25), fontFamily: "Georgia", fontSize: 20, fontWeight: 700, color: P.NAVY, lineHeight: 1.2 }}>{c.title}</div>
            <div style={{ position: "absolute", left: inPx(0.25), top: inPx(1.65), right: inPx(0.25), bottom: inPx(0.25), fontFamily: "Calibri", fontSize: 16, color: P.TEXT, lineHeight: 1.4 }}>{c.body}</div>
          </div>
        );
      })}

      <div style={{ ...abs(0.7, 6.55, 11.9, 0.7), fontFamily: "Calibri", fontSize: 16, color: P.MUTED, fontStyle: "italic", textAlign: "center" }}>
        The bank generates this at decision time, not when someone complains. Contestation becomes deterministic — sub-second — without re-querying the original model.
      </div>
    </SlideStage>
  );
}

// ── Slide 4 — Worked Example ───────────────────────────────────────────
function Slide4() {
  return (
    <SlideStage>
      <SlideTitle title="Worked Example" sub="Personal loan rejection · Indian retail context" />

      <div style={{ ...abs(0.7, 1.65, 11.9, 0.65), background: P.NAVY, fontFamily: "Calibri", fontSize: 18, color: P.WHITE, display: "flex", alignItems: "center", paddingLeft: inPx(0.3) }}>
        <span style={{ color: P.AMBER, fontWeight: 700, marginRight: 6 }}>Customer:</span>
        Loan ₹3,00,000 &nbsp;·&nbsp; CIBIL 720 &nbsp;·&nbsp; FOIR 52% &nbsp;·&nbsp; Tenure 14 mo &nbsp;·&nbsp; Existing EMIs ₹18,500/mo
      </div>

      {/* TODAY */}
      <div style={{ ...abs(0.7, 2.55, 5.65, 4.3), background: P.CARD }}>
        <div style={{ position: "absolute", left: 0, top: 0, right: 0, height: inPx(0.55), background: P.RED, display: "flex", alignItems: "center", paddingLeft: inPx(0.65), color: P.WHITE, fontWeight: 700, letterSpacing: 4, fontSize: 16 }}>
          ✕ &nbsp; TODAY
        </div>
        <div style={{ position: "absolute", left: inPx(0.3), top: inPx(0.75), right: inPx(0.3), bottom: inPx(0.2), fontFamily: "Calibri", fontSize: 16, color: P.TEXT, lineHeight: 1.45 }}>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.RED }}>→</b> Generic SMS: "Application not approved."</p>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.RED }}>→</b> Customer calls support; agent cannot see model reasons.</p>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.RED }}>→</b> Grievance filed; manual review begins.</p>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.RED }}>→</b> 14 days later: same rejection, same opacity.</p>
          <p style={{ margin: 0 }}><b style={{ color: P.RED }}>→</b> Customer never learns what to actually fix.</p>
        </div>
      </div>

      {/* WITH REGCONTEST */}
      <div style={{ ...abs(6.95, 2.55, 5.65, 4.3), background: P.CARD }}>
        <div style={{ position: "absolute", left: 0, top: 0, right: 0, height: inPx(0.55), background: P.GREEN, display: "flex", alignItems: "center", paddingLeft: inPx(0.65), color: P.WHITE, fontWeight: 700, letterSpacing: 4, fontSize: 16 }}>
          ✓ &nbsp; WITH REGCONTEST
        </div>
        <div style={{ position: "absolute", left: inPx(0.3), top: inPx(0.75), right: inPx(0.3), bottom: inPx(0.2), fontFamily: "Calibri", fontSize: 16, color: P.TEXT, lineHeight: 1.45 }}>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.GREEN }}>→</b> Decision + artifact returned together.</p>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.GREEN }}>→</b> Bound policy: internal credit clause 4.2.1 (RBI MD).</p>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.GREEN }}>→</b> Cause: FOIR 52% &gt; threshold 50%.</p>
          <p style={{ margin: "0 0 6px" }}><b style={{ color: P.GREEN }}>→</b> Counterfactual: reduce EMI by ₹2,500 OR document +₹4,800 income.</p>
          <p style={{ margin: 0 }}><b style={{ color: P.GREEN }}>→</b> Submit evidence → re-decision in &lt;1 second, no model re-query.</p>
        </div>
      </div>

      <div style={{ ...abs(0.7, 7.0, 11.9, 0.4), fontFamily: "Calibri", fontSize: 16, color: P.MUTED, fontStyle: "italic", textAlign: "center" }}>
        Same decision. Same regulation. Dramatically different downstream cost.
      </div>
    </SlideStage>
  );
}

// ── Slide 5 — Why It Matters ───────────────────────────────────────────
function Slide5() {
  const groups = [
    { label: "FOR THE CUSTOMER",  title: "Real recourse, not paperwork",      body: "Today, the right to contest exists in law (RBI Digital Lending §6, EU AI Act Art. 86) but is slow and opaque in practice. The artifact converts contestation from \"argue with a human in 14 days\" to \"submit specific evidence, get an immediate re-decision.\"" },
    { label: "FOR THE BANK",      title: "Lower cost, stronger compliance",   body: "Banks already pay heavily for grievance redressal. Most contestations become deterministic, sub-second processes. The artifact also forms a ready-made audit trail — direct evidence under SR 26-2 and RBI norms." },
    { label: "FOR THE REGULATOR", title: "Decision-level observability",      body: "Today regulators audit by sampling logs. With this system every decision is self-auditable because it carries its own justification. A step-change in regulatory observability without bespoke per-bank tooling." },
  ];
  return (
    <SlideStage>
      <SlideTitle title="Why It Matters" sub="Three stakeholders, three concrete value propositions" />

      {groups.map((g, i) => {
        const y = 1.85 + i * (1.65 + 0.15);
        return (
          <div key={i} style={{ ...abs(0.7, y, 11.9, 1.65), background: P.WHITE, border: "1px solid #D5DCEA" }}>
            <div style={{ position: "absolute", left: 0, top: 0, width: inPx(0.12), height: "100%", background: P.AMBER }} />
            <div style={{ position: "absolute", left: inPx(1.05), top: inPx(0.35), width: inPx(0.95), height: inPx(0.95), background: P.CARD, borderRadius: 999, display: "flex", alignItems: "center", justifyContent: "center", color: P.NAVY, fontSize: 28 }}>
              {i === 0 ? "👤" : i === 1 ? "🏛" : "⚖"}
            </div>
            <div style={{ position: "absolute", left: inPx(2.3), top: inPx(0.25), fontSize: 14, fontWeight: 700, color: P.AMBER, letterSpacing: 4 }}>{g.label}</div>
            <div style={{ position: "absolute", left: inPx(2.3), top: inPx(0.55), right: inPx(0.3), fontFamily: "Georgia", fontSize: 24, fontWeight: 700, color: P.NAVY }}>{g.title}</div>
            <div style={{ position: "absolute", left: inPx(2.3), top: inPx(1.05), right: inPx(0.3), bottom: inPx(0.15), fontFamily: "Calibri", fontSize: 16, color: P.TEXT, lineHeight: 1.35 }}>{g.body}</div>
          </div>
        );
      })}
    </SlideStage>
  );
}

// ── Slide 6 — Comparison table ─────────────────────────────────────────
function Slide6() {
  const rows = [
    ["Sudjianto et al. 2026\n(Wells Fargo + Alan Turing)", "Runtime governance for agentic AI in finance — telemetry, authorisation, conformance, drift, containment", "Bank-side oversight only. No customer-facing artifact."],
    ["MI9 / Wang et al. 2025\n(Barclays MRM)",             "Six-component runtime safety for agentic AI — agency-risk index, FSM conformance, graded containment",   "No contestability component. Audit trail only."],
    ["Policy Cards\n(Mavračić 2025)",                       "Machine-readable policy specifications with NIST / ISO / EU AI Act crosswalks",                          "Static policy specs, not bound to specific runtime decisions."],
    ["CAS\n(Contestability Assessment Score)",              "Composite score measuring how contestable a system is, across 8 properties",                              "Measures contestability externally; doesn't enact it inside decisions."],
  ];
  return (
    <SlideStage>
      <SlideTitle title="How This Is Different" sub="Built on existing work — fills the one gap nobody has closed" />

      <div style={{ ...abs(0.7, 1.7, 11.9, 5.3) }}>
        <div style={{ display: "grid", gridTemplateColumns: "2.8fr 5.2fr 3.9fr", gap: 0, height: "100%" }}>
          {/* header */}
          <div style={{ background: P.NAVY, color: P.WHITE, fontWeight: 700, padding: "12px 14px", fontSize: 14 }}>Existing work</div>
          <div style={{ background: P.NAVY, color: P.WHITE, fontWeight: 700, padding: "12px 14px", fontSize: 14 }}>What it does</div>
          <div style={{ background: P.NAVY, color: P.WHITE, fontWeight: 700, padding: "12px 14px", fontSize: 14 }}>What's missing</div>
          {/* rows */}
          {rows.map((r, i) => (
            <React.Fragment key={i}>
              <div style={{ padding: "12px 14px", borderBottom: "1px solid #D5DCEA", fontWeight: 700, color: P.NAVY, fontSize: 14, whiteSpace: "pre-line" }}>{r[0]}</div>
              <div style={{ padding: "12px 14px", borderBottom: "1px solid #D5DCEA", color: P.TEXT, fontSize: 14 }}>{r[1]}</div>
              <div style={{ padding: "12px 14px", borderBottom: "1px solid #D5DCEA", color: P.RED, fontSize: 14, fontStyle: "italic" }}>{r[2]}</div>
            </React.Fragment>
          ))}
          {/* highlighted last row */}
          <div style={{ padding: "12px 14px", background: P.AMBER, color: P.WHITE, fontWeight: 700, fontSize: 14 }}>RegContest (this work)</div>
          <div style={{ padding: "12px 14px", background: P.AMBER, color: P.WHITE, fontWeight: 700, fontSize: 14 }}>Generates a structured contestability artifact at decision time, runtime-bound, with deterministic re-decisioning</div>
          <div style={{ padding: "12px 14px", background: P.AMBER, color: P.WHITE, fontWeight: 700, fontSize: 14 }}>Synthesises bank-side runtime governance with customer-side contestability.</div>
        </div>
      </div>

      <div style={{ ...abs(0.7, 7.0, 11.9, 0.4), fontFamily: "Calibri", fontSize: 16, color: P.MUTED, fontStyle: "italic", textAlign: "center" }}>
        RegContest doesn't reinvent the wheel. It snaps the missing customer-side artifact onto the strongest current bank-side frameworks.
      </div>
    </SlideStage>
  );
}

// ── Slide 7 — The obvious question ─────────────────────────────────────
function Slide7() {
  return (
    <SlideStage>
      <SlideTitle title="The Obvious Question" sub="Anticipating what you're probably thinking" />

      <div style={{ ...abs(0.7, 1.85, 11.9, 1.5), background: P.NAVY, display: "flex", alignItems: "center", paddingLeft: inPx(0.9) }}>
        <div style={{ width: inPx(0.7), height: inPx(0.7), background: P.AMBER, borderRadius: 999, display: "flex", alignItems: "center", justifyContent: "center", color: P.WHITE, fontSize: 32, fontWeight: 700, marginRight: 18 }}>?</div>
        <div style={{ fontFamily: "Georgia", fontSize: 32, fontStyle: "italic", color: P.WHITE }}>
          "Isn't this just explainability with extra steps?"
        </div>
      </div>

      <div style={{ ...abs(0.7, 3.85, 5.85, 3.30), background: P.CARD }}>
        <div style={{ position: "absolute", left: inPx(0.25), top: inPx(0.25), fontSize: 14, fontWeight: 700, color: P.MUTED, letterSpacing: 4 }}>EXPLAINABILITY</div>
        <div style={{ position: "absolute", left: inPx(0.25), top: inPx(0.7), right: inPx(0.25), fontFamily: "Georgia", fontSize: 22, fontWeight: 700, color: P.NAVY, lineHeight: 1.2 }}>Tells you why a decision was made.</div>
        <div style={{ position: "absolute", left: inPx(0.25), top: inPx(1.55), right: inPx(0.25), fontFamily: "Calibri", fontSize: 16, color: P.TEXT, lineHeight: 1.4 }}>
          <p style={{ margin: "0 0 6px" }}>→ SHAP values, LIME, attention weights.</p>
          <p style={{ margin: "0 0 6px" }}>→ Useful for the model engineer.</p>
          <p style={{ margin: 0 }}>→ Doesn't tell the customer <i>what to do next</i>.</p>
        </div>
      </div>

      <div style={{ ...abs(6.75, 3.85, 5.85, 3.30), background: P.NAVY }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: inPx(0.12), height: "100%", background: P.AMBER }} />
        <div style={{ position: "absolute", left: inPx(0.35), top: inPx(0.25), fontSize: 14, fontWeight: 700, color: P.AMBER, letterSpacing: 4 }}>CONTESTABILITY (THIS WORK)</div>
        <div style={{ position: "absolute", left: inPx(0.35), top: inPx(0.7), right: inPx(0.3), fontFamily: "Georgia", fontSize: 21, fontWeight: 700, color: P.WHITE, lineHeight: 1.22 }}>
          Tells you what would change it — and guarantees the change is processed correctly.
        </div>
        <div style={{ position: "absolute", left: inPx(0.35), top: inPx(1.85), right: inPx(0.3), fontFamily: "Calibri", fontSize: 16, color: P.ICE, lineHeight: 1.4 }}>
          <p style={{ margin: "0 0 6px" }}>→ Counterfactuals + bound policies + appeal path.</p>
          <p style={{ margin: "0 0 6px" }}>→ Useful for the affected customer.</p>
          <p style={{ margin: 0 }}>→ Comes with a <b style={{ color: P.AMBER }}>soundness guarantee</b> on re-decisioning.</p>
        </div>
      </div>
    </SlideStage>
  );
}

// ── Slide 8 — Plan & Deliverables ──────────────────────────────────────
function Slide8() {
  const phases = [
    { wk: "Wk 1–4",   title: "Foundation",      body: "Reading, related-work table, schema sketch, paper outline." },
    { wk: "Wk 5–12",  title: "Build core",      body: "Artifact runtime, policy DSL, causal tree, re-decisioning, latency." },
    { wk: "Wk 13–20", title: "Evaluate & write",body: "Experiments, soundness statement, paper draft, OSS launch." },
    { wk: "Wk 21–24", title: "Viva",            body: "Mock viva, optional provisional patent, defence." },
  ];
  const dels = [
    { t: "Working open-source prototype",   b: "End-to-end on a banking-realistic credit dataset.", emoji: "⚙" },
    { t: "Measured latency overhead",       b: "Artifact generation within operational budget.",    emoji: "⚡" },
    { t: "Formal soundness statement",      b: "Re-decisioning consistent with policy & oracle model.", emoji: "⚖" },
    { t: "Workshop paper submission",       b: "Target: FAccT, AIES, or ICAIF.",                     emoji: "📖" },
  ];
  const phaseW = 2.85, phaseGap = 0.18;
  const phaseTotalW = phases.length * phaseW + (phases.length - 1) * phaseGap;
  const phaseStartX = (13.3 - phaseTotalW) / 2;
  return (
    <SlideStage>
      <SlideTitle title="Plan & Deliverables" sub="Six months · 25 hours/week · four phase gates" />

      {phases.map((p, i) => {
        const x = phaseStartX + i * (phaseW + phaseGap);
        return (
          <div key={i} style={{ ...abs(x, 1.85, phaseW, 2.0), background: P.CARD }}>
            <div style={{ position: "absolute", left: inPx(0.25), top: inPx(0.25), width: inPx(0.5), height: inPx(0.5), background: P.AMBER, borderRadius: 999, color: P.WHITE, fontFamily: "Georgia", fontSize: 22, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
            <div style={{ position: "absolute", left: inPx(0.85), top: inPx(0.32), fontSize: 14, fontWeight: 700, color: P.AMBER, letterSpacing: 3 }}>{p.wk}</div>
            <div style={{ position: "absolute", left: inPx(0.25), top: inPx(0.95), right: inPx(0.25), fontFamily: "Georgia", fontSize: 19, fontWeight: 700, color: P.NAVY }}>{p.title}</div>
            <div style={{ position: "absolute", left: inPx(0.25), top: inPx(1.4), right: inPx(0.25), bottom: inPx(0.2), fontFamily: "Calibri", fontSize: 14, color: P.TEXT, lineHeight: 1.4 }}>{p.body}</div>
          </div>
        );
      })}

      <div style={{ ...abs(0.7, 4.15, 8, 0.4), fontFamily: "Georgia", fontSize: 22, fontWeight: 700, color: P.NAVY }}>Concrete deliverables</div>

      {dels.map((d, i) => {
        const col = i % 2, row = Math.floor(i / 2);
        const delW = (13.3 - 1.4 - 0.15) / 2;
        const x = 0.7 + col * (delW + 0.15);
        const y = 4.7 + row * (1.05 + 0.15);
        return (
          <div key={i} style={{ ...abs(x, y, delW, 1.05), background: P.WHITE, border: "1px solid #D5DCEA" }}>
            <div style={{ position: "absolute", left: inPx(0.25), top: inPx(0.25), width: inPx(0.55), height: inPx(0.55), background: P.AMBER, borderRadius: 4, color: P.WHITE, fontSize: 24, display: "flex", alignItems: "center", justifyContent: "center" }}>{d.emoji}</div>
            <div style={{ position: "absolute", left: inPx(1.0), top: inPx(0.15), fontFamily: "Georgia", fontSize: 17, fontWeight: 700, color: P.NAVY }}>{d.t}</div>
            <div style={{ position: "absolute", left: inPx(1.0), top: inPx(0.55), fontFamily: "Calibri", fontSize: 14, color: P.TEXT }}>{d.b}</div>
          </div>
        );
      })}

      <div style={{ ...abs(0.7, 7.0, 11.9, 0.4), fontFamily: "Calibri", fontSize: 16, color: P.MUTED, fontStyle: "italic", textAlign: "center" }}>
        Grounded in RBI Digital Lending Guidelines §6 and EU AI Act Article 86.
      </div>
    </SlideStage>
  );
}

// ── Slide 9 — The Ask ───────────────────────────────────────────────────
function Slide9() {
  const asks = [
    "Approve the topic & scope",
    "Confirm guide alignment",
    "Flag any blind spots I've missed",
  ];
  const askW = 3.9, askGap = 0.15;
  return (
    <SlideStage background={P.NAVY_DEEP}>
      <div style={{ ...abs(0.7, 0.7, 0.25, 0.25), background: P.AMBER }} />
      <div style={{ ...abs(1.1, 0.55, 6, 0.5), fontSize: 18, fontWeight: 700, color: P.AMBER, letterSpacing: 6 }}>THE ASK</div>

      <div style={{ ...abs(0.7, 2.1, 12, 2.0), fontFamily: "Georgia", fontSize: 52, fontWeight: 700, color: P.WHITE, lineHeight: 1.1 }}>
        A 6-month bet on something<br/>banks will need within 18 months.
      </div>

      <div style={{ ...abs(0.7, 4.4, 12, 1.0), fontFamily: "Calibri", fontSize: 22, color: P.ICE, fontStyle: "italic", lineHeight: 1.4 }}>
        SR 26-2 (Apr 2026) explicitly puts agentic AI outside its scope, but tells banks they must still govern it. The market will need answers fast — RegContest is one of them.
      </div>

      {asks.map((a, i) => {
        const x = 0.7 + i * (askW + askGap);
        return (
          <div key={i} style={{ ...abs(x, 5.85, askW, 0.85), background: P.NAVY, border: `1px solid ${P.AMBER}`, display: "flex", alignItems: "center", paddingLeft: inPx(0.3) }}>
            <span style={{ width: inPx(0.35), height: inPx(0.35), background: P.GREEN, borderRadius: 4, display: "inline-flex", alignItems: "center", justifyContent: "center", color: P.WHITE, fontSize: 16, fontWeight: 700, marginRight: 14 }}>✓</span>
            <span style={{ fontSize: 18, fontWeight: 700, color: P.WHITE }}>{a}</span>
          </div>
        );
      })}

      <div style={{ ...abs(0.7, 7.05, 1.2, 0.04), background: P.AMBER }} />
      <div style={{ ...abs(0.7, 7.15, 8, 0.35), fontFamily: "Calibri", fontSize: 16, color: P.ICE }}>
        Thank you &nbsp;·&nbsp; Questions welcome
      </div>
    </SlideStage>
  );
}

// ── Decks catalog ──────────────────────────────────────────────────────
const ZEROTH_SLIDES = [
  { title: "Title",                  comp: Slide1, notes: "Open with the project name and tagline. Pace yourself — this slide stays up while you breathe." },
  { title: "The Problem",            comp: Slide2, notes: "Tell the 8-sec / 14-day story. Don't introduce jargon yet." },
  { title: "What I'm Building",      comp: Slide3, notes: "The decision passport metaphor. Four components, no formalism here." },
  { title: "Worked Example",         comp: Slide4, notes: "Concrete Indian retail case. The counterfactual is the punch line." },
  { title: "Why It Matters",         comp: Slide5, notes: "Three audiences. Customer first; bank and regulator inherit the win." },
  { title: "How This Is Different",  comp: Slide6, notes: "Position against Sudjianto, MI9, Policy Cards, CAS. We close the gap." },
  { title: "The Obvious Question",   comp: Slide7, notes: "Pre-empt 'isn't this XAI?'. Two columns; soundness is the differentiator." },
  { title: "Plan & Deliverables",    comp: Slide8, notes: "Four phases, four deliverables, one gate per phase." },
  { title: "The Ask",                comp: Slide9, notes: "Three concrete asks. End on the SR 26-2 timing pressure." },
];

const DECKS = [
  {
    id: "zeroth_review",
    title: "Zeroth Review",
    subtitle: "Initial project proposal to the guide and panel",
    status: "ready",
    slides: ZEROTH_SLIDES,
    palette: "Midnight Executive — Georgia + Calibri",
    target: "10 minutes spoken + 5 minutes Q&A",
    week: "Week 1",
  },
  {
    id: "mid_term",
    title: "Mid-Term Review",
    subtitle: "Demo + soundness statement + early evaluation",
    status: "planned",
    week: "Week 12",
    target: "20 minutes + Q&A",
  },
  {
    id: "final_viva",
    title: "Final Viva",
    subtitle: "Defence presentation",
    status: "planned",
    week: "Week 21–24",
    target: "30 minutes + Q&A",
  },
];

// ── Presentations page ─────────────────────────────────────────────────
function PresentationsPage({ onNav }) {
  const [deckId, setDeckId] = React.useState("zeroth_review");
  const [slideIdx, setSlideIdx] = React.useState(0);
  const [viewMode, setViewMode] = React.useState("focus"); // 'focus' | 'grid'

  const deck = DECKS.find((d) => d.id === deckId);
  const slides = deck.slides || [];

  // Keyboard navigation
  React.useEffect(() => {
    const onKey = (e) => {
      if (viewMode !== "focus" || !slides.length) return;
      if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
      if (e.key === "ArrowRight" || e.key === "PageDown") setSlideIdx((i) => Math.min(slides.length - 1, i + 1));
      if (e.key === "ArrowLeft"  || e.key === "PageUp")   setSlideIdx((i) => Math.max(0, i - 1));
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [viewMode, slides.length]);

  const SlideComp = slides[slideIdx] ? slides[slideIdx].comp : null;

  return (
    <div className="page" style={{ paddingBottom: 120 }}>
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Presentations · decks for reviews and viva</span>
          <h1>{deck.title}<em style={{ color: "var(--ochre)" }}>.</em></h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-3)", marginTop: 6 }}>
            {deck.subtitle} · {deck.week} · {deck.target}
          </div>
        </div>
        <div className="page-h-r">
          <span className={"pill " + (deck.status === "ready" ? "" : "amber")}><span className="d"></span>{deck.status}</span>
          <button className="btn btn-soft" onClick={() => onNav("docs", "pres-readme")}>about the decks →</button>
        </div>
      </div>

      {/* Deck switcher */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 14, marginBottom: 24 }}>
        {DECKS.map((d) => (
          <div key={d.id}
            onClick={() => { setDeckId(d.id); setSlideIdx(0); }}
            className="lift"
            style={{
              padding: "16px 18px",
              background: deckId === d.id ? "var(--paper)" : "var(--bg-deep)",
              border: "1px solid " + (deckId === d.id ? "var(--ochre)" : "var(--rule)"),
              borderLeftWidth: deckId === d.id ? 3 : 1,
              borderLeftColor: deckId === d.id ? "var(--ochre)" : "var(--rule)",
              cursor: "default",
            }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 4 }}>
              <div className="eyebrow">{d.week}</div>
              <span className={d.status === "ready" ? "b b-app" : "b b-mut"}>{d.status}</span>
            </div>
            <div style={{ fontFamily: "var(--display)", fontSize: 22, color: "var(--ink)", fontStyle: "italic", lineHeight: 1.15 }}>{d.title}</div>
            <div style={{ fontSize: 13, color: "var(--ink-3)", marginTop: 4 }}>{d.subtitle}</div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-4)", marginTop: 8, letterSpacing: ".06em" }}>
              {d.slides ? d.slides.length + " slides" : "not built yet"}
            </div>
          </div>
        ))}
      </div>

      {/* Body */}
      {!slides.length ? (
        <div className="card">
          <div className="empty">
            <div className="glyph">—</div>
            <div className="t">This deck is planned but not yet built.</div>
            <div className="s">It will be added in {deck.week}. Until then, use this slot as a placeholder in the plan.</div>
          </div>
        </div>
      ) : (
        <>
          {/* Toolbar */}
          <div className="card" style={{ marginBottom: 18 }}>
            <div style={{ padding: "10px 14px", display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
              <div style={{ display: "flex", border: "1px solid var(--rule)", borderRadius: 2 }}>
                <button className={"btn " + (viewMode === "focus" ? "" : "btn-soft")} onClick={() => setViewMode("focus")} style={{ borderRadius: 0 }}>Focus</button>
                <button className={"btn " + (viewMode === "grid" ? "" : "btn-soft")} onClick={() => setViewMode("grid")} style={{ borderRadius: 0 }}>Grid</button>
              </div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)", letterSpacing: ".06em" }}>
                {slides.length} slides · {deck.palette}
              </div>
              <div style={{ flex: 1 }}></div>
              {viewMode === "focus" ? (
                <>
                  <button className="btn btn-soft" disabled={slideIdx === 0} onClick={() => setSlideIdx(slideIdx - 1)}>← prev</button>
                  <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink-3)", padding: "0 6px" }}>
                    {String(slideIdx + 1).padStart(2, "0")} / {String(slides.length).padStart(2, "0")}
                  </div>
                  <button className="btn btn-soft" disabled={slideIdx === slides.length - 1} onClick={() => setSlideIdx(slideIdx + 1)}>next →</button>
                </>
              ) : null}
              <button className="btn btn-soft" onClick={() => onNav("docs", "pres-readme")}>view source →</button>
            </div>
          </div>

          {viewMode === "focus" ? (
            <FocusView slides={slides} slideIdx={slideIdx} setSlideIdx={setSlideIdx} SlideComp={SlideComp} />
          ) : (
            <GridView slides={slides} onPick={(i) => { setSlideIdx(i); setViewMode("focus"); }} />
          )}
        </>
      )}
    </div>
  );
}

function FocusView({ slides, slideIdx, setSlideIdx, SlideComp }) {
  // Scale to fit content area (~880px wide on default cockpit width).
  const wrapRef = React.useRef(null);
  const [scale, setScale] = React.useState(0.68);
  React.useEffect(() => {
    const recompute = () => {
      if (!wrapRef.current) return;
      const w = wrapRef.current.clientWidth;
      const target = Math.min(0.95, w / SW);
      setScale(target);
    };
    recompute();
    const ro = new ResizeObserver(recompute);
    ro.observe(wrapRef.current);
    return () => ro.disconnect();
  }, []);

  return (
    <div className="grid-2" style={{ gap: 18, alignItems: "flex-start", gridTemplateColumns: "minmax(0, 1fr) 320px" }}>
      <div ref={wrapRef} style={{ display: "flex", justifyContent: "center" }}>
        <SlideStage scale={scale}>{<SlideComp />}</SlideStage>
      </div>

      <div className="card" style={{ position: "sticky", top: 16 }}>
        <div className="card-h">
          <div>
            <div className="eyebrow">Slide {slideIdx + 1} of {slides.length}</div>
            <h3>{slides[slideIdx].title}</h3>
          </div>
        </div>
        <div className="card-b" style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div>
            <div className="eyebrow ochre">Speaker note</div>
            <div style={{ marginTop: 8, fontFamily: "var(--serif)", fontSize: 14, lineHeight: 1.55, color: "var(--ink-2)", fontStyle: "italic" }}>
              {slides[slideIdx].notes}
            </div>
          </div>
          <div style={{ borderTop: "1px solid var(--rule)", paddingTop: 12 }}>
            <div className="eyebrow ochre" style={{ marginBottom: 8 }}>All slides</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 1, maxHeight: 320, overflowY: "auto" }}>
              {slides.map((s, i) => (
                <div key={i}
                  onClick={() => setSlideIdx(i)}
                  className={"side-item" + (i === slideIdx ? " on" : "")}
                  style={{ padding: "7px 10px", borderRadius: 2 }}>
                  <span style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em", minWidth: 22 }}>{String(i + 1).padStart(2, "0")}</span>
                  <span className="lbl">{s.title}</span>
                </div>
              ))}
            </div>
          </div>
          <div style={{ borderTop: "1px solid var(--rule)", paddingTop: 12, fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em" }}>
            ← / → arrow keys to navigate
          </div>
        </div>
      </div>
    </div>
  );
}

function GridView({ slides, onPick }) {
  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(330px, 1fr))", gap: 16 }}>
      {slides.map((s, i) => (
        <div key={i} onClick={() => onPick(i)} className="lift" style={{ background: "var(--paper)", border: "1px solid var(--rule)", padding: 10, display: "flex", flexDirection: "column", gap: 8 }}>
          <div style={{ overflow: "hidden", display: "flex", justifyContent: "center" }}>
            <SlideStage scale={0.24}>{React.createElement(s.comp)}</SlideStage>
          </div>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 4px" }}>
            <span style={{ fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em" }}>{String(i + 1).padStart(2, "0")}</span>
            <span style={{ fontFamily: "var(--display)", fontSize: 15, color: "var(--ink)", fontStyle: "italic" }}>{s.title}</span>
            <span style={{ color: "var(--ochre)", fontFamily: "var(--mono)", fontSize: 10, letterSpacing: ".1em" }}>open →</span>
          </div>
        </div>
      ))}
    </div>
  );
}

window.PresentationsPage = PresentationsPage;
