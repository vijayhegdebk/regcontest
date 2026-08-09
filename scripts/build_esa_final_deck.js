// RegContest — Phase-1 ESA FINAL Deck (external-examiner edition) — pptxgenjs only.
// Self-contained: assumes the examiner has seen NONE of the zeroth/first/second/third reviews.
// Tells the whole story (context -> problem -> idea -> literature -> system -> data -> model ->
// theorem -> implementation -> MEASURED results -> demo -> limitations) with real numbers pulled
// from data/*.json and regcontest-vertical-slice/eval_results.json.
// Run: node scripts/build_esa_final_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, initDeck, titleSlide, contentSlide, caption, accentCard, referencesSlide } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "esa", "RegContest_Phase1_ESA_Final.pptx");

// small helpers ---------------------------------------------------------------
const bullets = (arr) => arr.map((t) => ({ text: (typeof t === "string" ? "•  " + t : t.text) + "\n", options: t.options || {} }));

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Phase-1 ESA (Final)");

  // 1 — Title -----------------------------------------------------------------
  titleSlide(pres, {
    kicker: "REGCONTEST · PHASE-1 · END-SEMESTER ASSESSMENT",
    title: "Contestability-by-Construction\nfor Regulated Banking AI",
    subtitle: "A decision-time artifact with provably sound, model-free re-decisioning — with a runnable vertical slice and measured results.",
    footer: "Vijay Hegde · SRN: PES2PGE24DS217 · Guide: Dr. Pulkit Dwedi · M.Tech Data Science · PES University + Great Learning · 2026",
  });

  // 2 — Roadmap / agenda (orient a cold examiner) -----------------------------
  {
    const s = contentSlide(pres, "What You Will See in 20 Minutes", "A self-contained walk from the problem to a running, measured system");
    const beats = [
      ["01", "The problem", "an AI rejects a loan in seconds; contesting it takes ~14 days"],
      ["02", "The idea", "co-emit a signed contestability artifact with every decision"],
      ["03", "Where it sits", "base papers, the research gap, and our four contributions"],
      ["04", "The system", "data → model → serving → re-decisioning, end to end"],
      ["05", "The theorem", "why model-free re-decisioning is sound, not a shortcut"],
      ["06", "It runs", "a vertical slice + measured results, then a live demo"],
    ];
    const cols = 2, gap = 0.3, w = (11.9 - (cols - 1) * gap) / cols, h = 1.35; let y0 = 1.65;
    beats.forEach((b, i) => {
      const col = i % cols, row = Math.floor(i / cols);
      const x = 0.7 + col * (w + gap); const y = y0 + row * (h + 0.2);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 1.0, h, fill: { color: P.NAVY }, line: { color: P.NAVY } });
      s.addText(b[0], { x, y, w: 1.0, h, fontFace: "Georgia", fontSize: 22, bold: true, color: P.AMBER, align: "center", valign: "middle", margin: 0 });
      s.addText(b[1], { x: x + 1.2, y: y + 0.18, w: w - 1.4, h: 0.4, fontFace: "Georgia", fontSize: 15, bold: true, color: P.NAVY, margin: 0 });
      s.addText(b[2], { x: x + 1.2, y: y + 0.6, w: w - 1.4, h: 0.6, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.1 });
    });
    caption(pres, s, "Every quantitative figure in this deck is a real measurement on synthetic / semi-synthetic data — never a production-performance claim.");
  }

  // 3 — Context for a cold examiner ------------------------------------------
  {
    const s = contentSlide(pres, "The Setting", "How an automated loan decision works today — and the asymmetry it creates");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.NAVY });
    s.addText("The decision", { x: 1.0, y: 1.9, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.NAVY, margin: 0 });
    s.addText("A customer applies for a personal loan. A machine-learning model scores it against the bank's policy and returns approve / reject in well under a second. Fast, consistent, auditable for the bank.", { x: 1.0, y: 2.35, w: 5.4, h: 1.6, fontFace: "Calibri", fontSize: 13.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    s.addText("The asymmetry", { x: 1.0, y: 4.05, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.RED, margin: 0 });
    s.addText("If it says no, the customer enters a manual grievance loop that takes on the order of two weeks — during which even the bank cannot readily reconstruct why the model said no, or what would change the answer.", { x: 1.0, y: 4.5, w: 5.4, h: 1.4, fontFace: "Calibri", fontSize: 13.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    // Right: the timeline contrast
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addText("THE GAP, IN ONE LINE", { x: 7.05, y: 1.95, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 3, margin: 0 });
    s.addText([
      { text: "8 seconds", options: { bold: true, color: P.WHITE, fontSize: 30 } },
      { text: "  to reject\n", options: { color: P.ICE, fontSize: 16 } },
      { text: "~14 days", options: { bold: true, color: P.AMBER, fontSize: 30 } },
      { text: "  to contest it", options: { color: P.ICE, fontSize: 16 } },
    ], { x: 7.05, y: 2.55, w: 5.4, h: 1.5, fontFace: "Georgia", margin: 0, lineSpacingMultiple: 1.25 });
    s.addText("The right to contest a decision exists in law. The mechanism to exercise it, in real time, does not. That missing mechanism is this project.", { x: 7.05, y: 4.35, w: 5.4, h: 1.5, fontFace: "Calibri", fontSize: 14, italic: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "The 14-day figure is industry-context motivation, not a measured result of this work.");
  }

  // 4 — Problem & research gap ------------------------------------------------
  {
    const s = contentSlide(pres, "Problem & Research Gap", "Contestable in law — not in mechanism");
    const rows = [
      [{ text: "Line of work", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "What it delivers", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "What is still missing", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Regulation\n(RBI DL §6, EU AI Act Art. 86, US FCRA)", options: { bold: true, color: P.NAVY } },
       { text: "Asserts a right to an explanation and to contest an automated decision", options: { color: P.TEXT } },
       { text: "Specifies no mechanism — no artifact, no runtime, no test of correctness", options: { color: P.RED, bold: true } }],
      [{ text: "Bank-side governance\n(Sudjianto 2026, MI9)", options: { bold: true, color: P.NAVY } },
       { text: "Audits and governs the model for the bank at runtime", options: { color: P.TEXT } },
       { text: "Serves the bank, not the customer; no contestable artifact is emitted", options: { color: P.TEXT } }],
      [{ text: "Contestability research\n(CAS, Toni)", options: { bold: true, color: P.NAVY } },
       { text: "Defines and measures contestability post-hoc", options: { color: P.TEXT } },
       { text: "Measures it after the fact; does not enact it at decision time", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [3.4, 4.25, 4.25], rowH: [0.5, 1.15, 1.05, 1.05], fontFace: "Calibri", fontSize: 12.5, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "The gap: no one enacts, by construction at decision time, a customer-side, regulation-bound artifact that supports a provably sound re-decision.");
  }

  // 5 — What RegContest is (plain overview) -----------------------------------
  {
    const s = contentSlide(pres, "What RegContest Is", "One sentence, then the four things it puts in the box");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 11.9, h: 1.15, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 0.12, h: 1.15, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("With every loan decision, RegContest co-emits a signed contestability artifact; a separate runtime can then re-decide a contestation from that artifact alone — without ever re-invoking the model.", { x: 1.1, y: 1.65, w: 11.0, h: 1.15, fontFace: "Georgia", fontSize: 16.5, italic: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    const cards = [
      ["Minimal counterfactuals", "The smallest changes that would flip the decision — actionable recourse, not just an explanation."],
      ["Regulation-bound clauses", "Every clause applied is linked to the exact RBI §6 provision it enforces."],
      ["Pre-computed appeal path", "What evidence the customer can supply, and what each item would satisfy."],
      ["Causal derivation tree", "A typed, complete trace of how the inputs produced the outcome."],
    ];
    const cols = 4, gap = 0.2, w = (11.9 - (cols - 1) * gap) / cols, h = 2.7; let y = 3.15;
    cards.forEach((c, i) => {
      const x = 0.7 + i * (w + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.12, fill: { color: P.AMBER }, line: { color: P.AMBER } });
      s.addText((i + 1).toString(), { x: x + 0.2, y: y + 0.25, w: 0.6, h: 0.5, fontFace: "Georgia", fontSize: 22, bold: true, color: P.AMBER, margin: 0 });
      s.addText(c[0], { x: x + 0.2, y: y + 0.8, w: w - 0.4, h: 0.7, fontFace: "Georgia", fontSize: 13.5, bold: true, color: P.NAVY, margin: 0, lineSpacingMultiple: 1.05 });
      s.addText(c[1], { x: x + 0.2, y: y + 1.55, w: w - 0.4, h: 1.05, fontFace: "Calibri", fontSize: 11, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.15 });
    });
    caption(pres, s, "The artifact is signed (Ed25519) and content-addressed; it is the customer's evidence and the runtime's input.");
  }

  // 6 — Worked example (the demo case, concrete) ------------------------------
  {
    const s = contentSlide(pres, "Worked Example", "One applicant, start to finish — the same case you will see in the live demo");
    // Applicant card
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 3.7, h: 4.3, fill: P.CARD, accent: P.NAVY });
    s.addText("THE APPLICATION", { x: 0.95, y: 1.9, w: 3.2, h: 0.35, fontFace: "Calibri", fontSize: 11, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "Monthly income", options: { color: P.MUTED, fontSize: 11 } }, { text: "   ₹45,000\n", options: { bold: true, color: P.NAVY } },
      { text: "Existing EMI", options: { color: P.MUTED, fontSize: 11 } }, { text: "   ₹18,500\n", options: { bold: true, color: P.NAVY } },
      { text: "Requested EMI", options: { color: P.MUTED, fontSize: 11 } }, { text: "   ₹9,000\n", options: { bold: true, color: P.NAVY } },
      { text: "CIBIL score", options: { color: P.MUTED, fontSize: 11 } }, { text: "   720\n", options: { bold: true, color: P.NAVY } },
      { text: "Job tenure", options: { color: P.MUTED, fontSize: 11 } }, { text: "   30 months\n\n", options: { bold: true, color: P.NAVY } },
      { text: "FOIR = (18,500 + 9,000) / 45,000 ", options: { color: P.TEXT, fontSize: 11.5 } },
      { text: "≈ 0.61", options: { bold: true, color: P.RED, fontSize: 13 } },
      { text: "  >  0.50 cap", options: { color: P.RED, fontSize: 11.5 } },
    ], { x: 0.95, y: 2.35, w: 3.2, h: 3.5, fontFace: "Calibri", fontSize: 13, margin: 0, lineSpacingMultiple: 1.35 });
    // Flow
    const steps = [
      ["REJECT + artifact", P.RED, "Hard FOIR cap breached. Decision + signed artifact emitted together — the artifact states the exact clause and the counterfactual witness that would clear it."],
      ["Customer acts", P.AMBER, "The appeal path shows: reduce the existing EMI (e.g. close an existing loan) so FOIR falls back within the cap. The customer supplies this and contests."],
      ["Re-decide — live", P.NAVY, "The runtime re-checks the change against the re-decidable region and re-decides from the artifact alone — no model call. We run this end-to-end in the live HTML demo, next."],
    ];
    let y = 1.75; const h = 1.35;
    steps.forEach((st, i) => {
      const x = 4.65, w = 7.95;
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.12, h, fill: { color: st[1] }, line: { color: st[1] } });
      s.addText((i + 1).toString(), { x: x + 0.25, y: y + 0.1, w: 0.6, h: 0.6, fontFace: "Georgia", fontSize: 22, bold: true, color: st[1], margin: 0 });
      s.addText(st[0], { x: x + 0.9, y: y + 0.15, w: w - 1.1, h: 0.4, fontFace: "Georgia", fontSize: 15, bold: true, color: P.NAVY, margin: 0 });
      s.addText(st[2], { x: x + 0.9, y: y + 0.58, w: w - 1.1, h: 0.7, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.15 });
      y += h + 0.13;
    });
    caption(pres, s, "Illustrative figures for one applicant; the actual decision, artifact, and re-decision are produced live in the HTML demo (and in scripts/demo.py).");
  }

  // 7 — Base papers & positioning ---------------------------------------------
  {
    const s = contentSlide(pres, "Base Papers & Positioning", "What we replicate as baselines, and where our delta begins");
    const rows = [
      [{ text: "Designated base work", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "What it does", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "RegContest delta", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "CAS\n(arXiv:2506.01662)", options: { bold: true, color: P.NAVY } },
       { text: "Scores contestability post-hoc across eight properties", options: { color: P.TEXT } },
       { text: "Reproduced as a baseline; RegContest enacts contestability at decision time and adds a soundness guarantee", options: { color: P.TEXT } }],
      [{ text: "Sudjianto et al. 2026\n(SSRN 6567199)", options: { bold: true, color: P.NAVY } },
       { text: "Bank-side runtime governance for agentic financial AI", options: { color: P.TEXT } },
       { text: "Adds the customer-side artifact the framework presupposes but never generates", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [3.2, 4.2, 4.5], rowH: [0.5, 1.35, 1.35], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Phase-1 reproduces the baselines and establishes the mechanism; the novelty extension is scoped for Phase-2.");
  }

  // 8 — Contribution ----------------------------------------------------------
  {
    const s = contentSlide(pres, "Contribution", "Research led · engineering reused");
    const items = [
      ["RC1", "By-construction contestability artifact", "A runtime mechanism that emits the artifact at decision time — not a post-hoc report."],
      ["RC2", "Re-decidable-region soundness", "A theorem: model-free re-decision equals the full pipeline inside a region, and escalates outside it."],
      ["RC3", "Completeness-bearing causal derivation tree", "A typed trace whose completeness is checked, so the artifact provably explains the outcome."],
      ["RC4", "RBI §6 binding enforced in code", "The regulation is wired into artifact assembly; a decision cannot ship without full clause coverage."],
    ];
    let y = 1.7; const h = 1.12;
    items.forEach((it) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 1.15, h, fill: { color: P.NAVY }, line: { color: P.NAVY } });
      s.addText(it[0], { x: 0.7, y, w: 1.15, h, fontFace: "Georgia", fontSize: 20, bold: true, color: P.AMBER, align: "center", valign: "middle", margin: 0 });
      s.addText(it[1], { x: 2.1, y: y + 0.14, w: 4.6, h: h - 0.28, fontFace: "Georgia", fontSize: 14.5, bold: true, color: P.NAVY, valign: "middle", margin: 0, lineSpacingMultiple: 1.05 });
      s.addText(it[2], { x: 6.9, y: y + 0.14, w: 5.5, h: h - 0.28, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, valign: "middle", margin: 0, lineSpacingMultiple: 1.15 });
      y += h + 0.12;
    });
    caption(pres, s, "Reused (not claimed novel): DiCE · Open Policy Agent / Rego · Ed25519 · FastAPI · XGBoost · MLflow.");
  }

  // 9 — System / operational picture ------------------------------------------
  {
    const s = contentSlide(pres, "The System, End to End", "Two pipelines and one re-decisioning loop — everything you will see running");
    const lanes = [
      { label: "OFFLINE — model preparation", dark: false, items: ["Synthetic data", "Feature eng.", "Train / test split", "XGBoost (monotone)", "MLflow → pinned"] },
      { label: "ONLINE — decision serving (hot path)", dark: false, items: ["Ingress", "Model score", "Policy (OPA)", "Counterfactuals", "Tree + appeal", "Sign + persist"] },
      { label: "RE-DECISIONING LOOP — customer contests (no model re-query)", dark: true, items: ["Verify artifact", "Region test", "Re-check policy", "Dominate witness?", "Decide | ESCALATE"] },
    ];
    let y = 1.75;
    lanes.forEach((lane) => {
      s.addText(lane.label, { x: 0.7, y, w: 11.9, h: 0.3, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 1, margin: 0 });
      const n = lane.items.length, gap = 0.16, w = (11.9 - (n - 1) * gap) / n, by = y + 0.34, h = 0.85;
      lane.items.forEach((t, i) => {
        const x = 0.7 + i * (w + gap);
        s.addShape(pres.shapes.RECTANGLE, { x, y: by, w, h, fill: { color: lane.dark ? P.NAVY : P.CARD }, line: { color: lane.dark ? P.NAVY : P.LINE, width: 1 } });
        s.addText(t, { x, y: by, w, h, fontFace: "Calibri", fontSize: 10.5, bold: true, color: lane.dark ? P.WHITE : P.NAVY, align: "center", valign: "middle", margin: 0, lineSpacingMultiple: 1.05 });
      });
      y = by + h + 0.35;
    });
    caption(pres, s, "Output of every decision: the decision · a signed contestability artifact · an append-only audit event.");
  }

  // 10 — Data + fidelity -------------------------------------------------------
  {
    const s = contentSlide(pres, "The Data — and How We Prove It", "Synthetic Indian retail credit, with fidelity measured, not asserted");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.AMBER });
    s.addText("WHY SYNTHETIC, AND WHAT IT IS", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "No bank grants a student access to real retail loan books; public sets are US-centric (CIBIL ≠ FICO)",
      "Generated by a seeded, stdlib-only script — reproducible byte-for-byte",
      "Five monotone model features: income↑, existing EMI↓, requested EMI↓, CIBIL↑, tenure↑",
      "Mean CIBIL ≈ 719; FOIR capped at the RBI 0.50 norm; 8,000 applications",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addText("\"CORRECT\" = MEASURED FIDELITY", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      { text: "We do not assert realism — we measure it against real Kaggle data (n = 4,269) with a statistical battery: SMD, KS 2-sample, Wasserstein, KL / JS divergence.", options: { color: P.ICE } },
      { text: "Where the marginals differ, it is disclosed and explained: the reference is large asset-backed loans; we model small unsecured personal loans — a product difference by design.", options: { color: P.ICE } },
      { text: "recalibrate.py fits the generator to a real reference and re-measures — the method, not a single dataset.", options: { color: P.ICE } },
    ]), { x: 7.05, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "This preempts the obvious challenge — \"your data was built to fit your model\" — with a disclosed, reproducible fidelity report.");
  }

  // 11 — Model comparison (cost of soundness) ---------------------------------
  {
    const s = contentSlide(pres, "Model Comparison — The Cost of Soundness", "On real Kaggle data (n = 4,269 · 75/25 split · real loan_status labels)");
    const rows = [
      [{ text: "Model (same 5 features)", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "AUC", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, align: "center" } },
       { text: "KS", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, align: "center" } },
       { text: "Monotone?", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, align: "center" } }],
      [{ text: "Logistic Regression", options: { color: P.TEXT } }, { text: "0.973", options: { color: P.TEXT, align: "center" } }, { text: "0.898", options: { color: P.TEXT, align: "center" } }, { text: "n/a", options: { color: P.MUTED, align: "center" } }],
      [{ text: "XGBoost (unconstrained)", options: { color: P.TEXT } }, { text: "0.993", options: { bold: true, color: P.TEXT, align: "center" } }, { text: "0.935", options: { color: P.TEXT, align: "center" } }, { text: "NO — grid-verified violating", options: { bold: true, color: P.RED, align: "center" } }],
      [{ text: "XGBoost (monotone) ← chosen", options: { bold: true, color: P.NAVY } }, { text: "0.957", options: { bold: true, color: P.NAVY, align: "center" } }, { text: "0.920", options: { color: P.NAVY, align: "center" } }, { text: "YES — grid-verified", options: { bold: true, color: P.GREEN, align: "center" } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [4.7, 2.4, 2.4, 2.4], rowH: [0.5, 0.62, 0.72, 0.72], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.55, w: 11.9, h: 1.5, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.55, w: 0.12, h: 1.5, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText([
      { text: "The headline: ", options: { bold: true, color: P.AMBER } },
      { text: "monotonicity costs ≈ 3.6 AUC points (0.993 → 0.957) — a real, measured price. That price buys a model that is provably re-decidable. The more accurate unconstrained model is empirically non-monotone, so it cannot support the soundness theorem; the chosen model can, and still scores AUC 0.957 / KS 0.92.", options: { color: P.WHITE } },
    ], { x: 1.1, y: 4.55, w: 11.0, h: 1.5, fontFace: "Calibri", fontSize: 13.5, valign: "middle", margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "On synthetic data the three models nearly tie — which is exactly why the trade-off is reported on real data. Reproduce: data/model_comparison.py.");
  }

  // 12 — Soundness theorem -----------------------------------------------------
  {
    const s = contentSlide(pres, "The Soundness Theorem", "Why model-free re-decisioning is sound — not a shortcut");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.7, w: 11.9, h: 1.55, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.7, w: 0.12, h: 1.55, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("Define the re-decidable region R(A): contestations that move only monotone features in the approval direction, captured by the artifact A. Inside R(A), monotone hard-policy predicates and a monotonicity-constrained model make the outcome analytically known — the runtime returns exactly the full-pipeline decision, with no model re-query. Outside R(A), it escalates.", { x: 1.1, y: 1.7, w: 11.0, h: 1.55, fontFace: "Georgia", fontSize: 14.5, italic: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.22 });
    s.addText([
      { text: "Theorem 1 — Soundness on R(A).   ", options: { bold: true, color: P.NAVY } },
      { text: "Theorem 2 — Completeness of escalation.   ", options: { bold: true, color: P.NAVY } },
      { text: "Corollary — no unsound automatic decision is possible.", options: { color: P.TEXT } },
    ], { x: 0.7, y: 3.45, w: 11.9, h: 0.55, fontFace: "Calibri", fontSize: 13.5, margin: 0, lineSpacingMultiple: 1.2 });
    s.addText("Assumptions, stated openly:  A1 derivation completeness · A2 monotone hard predicates · A3 monotone-trained model (grid-verified) · A4 monotone decision rule.", { x: 0.7, y: 4.15, w: 11.9, h: 0.6, fontFace: "Calibri", fontSize: 12.5, color: P.MUTED, margin: 0, lineSpacingMultiple: 1.2 });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.95, w: 11.9, h: 1.1, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.95, w: 0.12, h: 1.1, fill: { color: P.GREEN }, line: { color: P.GREEN } });
    s.addText([
      { text: "Honest boundary.  ", options: { bold: true, color: P.NAVY } },
      { text: "R(A) is a strict subset of all contestations, so escalation is non-trivial. We do not claim to re-decide everything — we claim to re-decide soundly where we can, and to refuse to guess everywhere else. Both halves are measured, not assumed.", options: { color: P.TEXT } },
    ], { x: 1.1, y: 4.95, w: 11.0, h: 1.1, fontFace: "Calibri", fontSize: 13, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "This replaces the earlier informal \"reconstructible from the tree\" phrasing, which was circular if the counterfactual was itself computed by querying the model.");
  }

  // 13 — Implementation (runnable slice) --------------------------------------
  {
    const s = contentSlide(pres, "Implementation — It Runs", "A self-contained vertical slice, runnable from a fresh clone");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.GREEN });
    s.addText("WORKS TODAY (runnable)", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Pydantic artifact schema (v0.1)",
      "/decide → decision + Ed25519-signed artifact, together",
      "Completeness gate + RBI §6 coverage gate (refuse on fail)",
      "Re-decisioning runtime — region test, no model call",
      "Counterfactual witnesses + pre-computed appeal path",
      "FastAPI service + a no-dependency CLI demo",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: P.NAVY, accent: P.AMBER });
    s.addText("HOW TO RUN IT", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "python scripts/demo.py\n", options: { color: P.WHITE } },
      { text: "pytest -q\n", options: { color: P.WHITE } },
      { text: "uvicorn regcontest.service:app\n\n", options: { color: P.WHITE } },
    ], { x: 7.05, y: 2.35, w: 5.4, h: 1.2, fontFace: "Consolas", fontSize: 13, margin: 0, lineSpacingMultiple: 1.3 });
    s.addText([
      { text: "9 / 9 tests pass", options: { bold: true, color: P.AMBER, fontSize: 15 } },
      { text: "  — assembler + soundness suites.\n\n", options: { color: P.ICE } },
      { text: "Zero mandatory ML dependencies: ", options: { color: P.ICE } },
      { text: "the default scorer is a transparent monotone model, so the demo runs anywhere; a real monotone XGBoost is trained optionally and preferred when present.", options: { color: P.ICE } },
    ], { x: 7.05, y: 3.6, w: 5.4, h: 2.3, fontFace: "Calibri", fontSize: 12.5, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "The re-decisioning module (redecision.py) has no model import at all — soundness is structural, visible in the code.");
  }

  // 14 — Results (MEASURED) ----------------------------------------------------
  {
    const s = contentSlide(pres, "Results — Measured on the Vertical Slice", "Real measurements on synthetic data · reproducible · no production-performance claim");
    const rows = [
      [{ text: "Experiment", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "What it asks", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Target", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, align: "center" } },
       { text: "Measured", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, align: "center" } }],
      [{ text: "E1  Overhead", options: { bold: true, color: P.NAVY } }, { text: "Artifact cost over model inference (p95)", options: { color: P.TEXT } }, { text: "< 100 ms", options: { color: P.MUTED, align: "center" } }, { text: "79.8 ms ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E3  Soundness (inside R(A))", options: { bold: true, color: P.NAVY } }, { text: "Agreement with the full-pipeline oracle", options: { color: P.TEXT } }, { text: "100%", options: { color: P.MUTED, align: "center" } }, { text: "100%  (453/453) ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E4  Safety (outside R(A))", options: { bold: true, color: P.NAVY } }, { text: "Unsound automatic decisions", options: { color: P.TEXT } }, { text: "0", options: { color: P.MUTED, align: "center" } }, { text: "0  (654 cases; 478 escalated) ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E5  Compliance", options: { bold: true, color: P.NAVY } }, { text: "RBI §6 clause coverage per artifact", options: { color: P.TEXT } }, { text: "100%", options: { color: P.MUTED, align: "center" } }, { text: "100%  (361/361) ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E6  Recourse", options: { bold: true, color: P.NAVY } }, { text: "Counterfactual actionability vs baseline", options: { color: P.TEXT } }, { text: "CF preferred", options: { color: P.MUTED, align: "center" } }, { text: "design complete — Phase-2", options: { italic: true, color: P.MUTED, align: "center" } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.65, w: 11.9, colW: [3.1, 4.6, 1.7, 2.5], rowH: [0.5, 0.6, 0.6, 0.6, 0.6, 0.6], fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText([
      { text: "Model-free re-decision latency:  ", options: { bold: true, color: P.NAVY } },
      { text: "p95 = 0.95 ms, model_invoked = false", options: { bold: true, color: P.GREEN } },
      { text: "   — the ~14-day loop, collapsed to under a millisecond where the theorem applies.", options: { color: P.TEXT } },
    ], { x: 0.7, y: 5.75, w: 11.9, h: 0.5, fontFace: "Calibri", fontSize: 13, margin: 0 });
    caption(pres, s, "Reproduce end-to-end: regcontest-vertical-slice → eval_results.json. Figures are measurements on synthetic data, not production performance.");
  }

  // 15 — Demonstration ---------------------------------------------------------
  {
    const s = contentSlide(pres, "Demonstration", "Live · scripts/demo.py — the worked example, on the terminal");
    const steps = [
      ["REJECT + artifact", "/decide returns the decision and the signed artifact together; FOIR = 0.61 breaches the 0.50 cap."],
      ["Verify", "signature · completeness · RBI §6 coverage — all pass."],
      ["Contest inside the region → APPROVE", "existing EMI falls below the witness; re-decided from the artifact, no model call, ~1 ms."],
      ["Contest outside the region → ESCALATE", "CIBIL moved the wrong way; the runtime refuses to guess and routes to manual review."],
    ];
    let y = 1.75; const h = 1.0;
    steps.forEach((st, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: i % 2 ? P.WHITE : P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText((i + 1) + ".", { x: 0.95, y, w: 0.6, h, fontFace: "Georgia", fontSize: 20, bold: true, color: P.AMBER, valign: "middle", margin: 0 });
      s.addText(st[0], { x: 1.65, y, w: 5.0, h, fontFace: "Georgia", fontSize: 14.5, bold: true, color: P.NAVY, valign: "middle", margin: 0 });
      s.addText(st[1], { x: 6.75, y, w: 5.7, h, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, valign: "middle", margin: 0, lineSpacingMultiple: 1.15 });
      y += h + 0.12;
    });
    caption(pres, s, "The one line to watch: the re-decisions print model_invoked = false. Soundness is not asserted on the slide — it is visible in the run.");
  }

  // 16 — Limitations & Phase-2 -------------------------------------------------
  {
    const s = contentSlide(pres, "Limitations & Phase-2", "Stated openly — where the boundary is, and where the novelty goes");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.RED });
    s.addText("LIMITATIONS (v1)", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.RED, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "R(A) is a subset → escalation is non-trivial by design",
      "Soundness is conditional on monotonicity (grid-verified, not symbolic)",
      "Synthetic / semi-synthetic data (disclosed; fidelity measured)",
      "PII / DPDP handling deferred to v0.2",
      "Single-node performance only",
      "Not agentic in v1; no regulatory-acceptance claim",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.GREEN });
    s.addText("PHASE-2 (NOVELTY)", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Enlarge the re-decidable region (reduce escalation)",
      "Policy-relevance drift detector",
      "Multi-agent decision flows",
      "Cryptographic (ZKP) verifiability",
      "Second use case beyond personal loans",
      "User study (E7) + real-bank integration",
    ]), { x: 7.05, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "The limitations are the Phase-2 agenda — each one is a scoped, stated next step.");
  }

  // 17 — Conclusion (dark) -----------------------------------------------------
  {
    const s = pres.addSlide(); s.background = { color: P.NAVY_DEEP };
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("CONCLUSION", { x: 1.1, y: 0.55, w: 11, h: 0.5, fontFace: "Calibri", fontSize: 14, bold: true, color: P.AMBER, charSpacing: 6, margin: 0 });
    s.addText("The right to contest has outrun\nthe means to exercise it.", { x: 0.7, y: 1.9, w: 12, h: 1.8, fontFace: "Georgia", fontSize: 36, bold: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.1 });
    s.addText("RegContest supplies the missing means: a decision-time artifact and a re-decisioning runtime — provably sound where it acts, provably cautious where it does not — bound to a real regulation and enforced in code. Phase-1 delivers the mechanism, the theorem, a runnable slice, and measured results.", { x: 0.7, y: 3.95, w: 12, h: 1.6, fontFace: "Calibri", fontSize: 16, color: P.ICE, italic: true, margin: 0, lineSpacingMultiple: 1.3 });
    const takeaways = ["Sound & model-free where it acts", "Cautious & escalating where it cannot", "Bound to RBI §6, enforced in code"];
    const w = 3.9, gap = 0.15, y = 5.7;
    takeaways.forEach((a, i) => {
      const x = 0.7 + i * (w + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.9, fill: { color: P.NAVY }, line: { color: P.AMBER, width: 1 } });
      s.addText(a, { x: x + 0.25, y, w: w - 0.5, h: 0.9, fontFace: "Calibri", fontSize: 12.5, bold: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.1 });
    });
    s.addShape(pres.shapes.LINE, { x: 0.7, y: 6.85, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
    s.addText("Thank you  ·  Questions welcome", { x: 0.7, y: 6.95, w: 8, h: 0.35, fontFace: "Calibri", fontSize: 12, color: P.ICE, margin: 0 });
  }

  // 18 — References ------------------------------------------------------------
  referencesSlide(pres);

  await pres.writeFile({ fileName: OUT });
  console.log("ESA FINAL DECK BUILT ->", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
