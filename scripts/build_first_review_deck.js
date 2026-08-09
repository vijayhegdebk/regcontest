// RegContest — First Review Deck (REBUILT, corrected) — pptxgenjs only.
// Faithful to the original "Operational Substrate" deck, with two corrections:
//   (1) Slide 7 soundness reformulated as region-based (no circular wording).
//   (2) Training pipeline notes the monotonic-constraint prerequisite.
// Written to a NEW filename to preserve the original. Run: node scripts/build_first_review_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, SW, initDeck, titleSlide, contentSlide, caption, accentCard, abstractSlide, referencesSlide } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "first_review", "RegContest_First_Review_Corrected.pptx");

(async () => {
  const pres = initDeck(pptxgen, "RegContest — First Review (Corrected)");

  // 1 — Title
  titleSlide(pres, {
    kicker: "REGCONTEST · FIRST REVIEW",
    title: "The Operational Substrate",
    subtitle: "Data sources, pipelines, tech stack, evaluation — how the contestability framework actually gets built.",
    footer: "First Review · Building on what was approved at the zeroth review · 2026",
  });

  // 1b — Abstract
  abstractSlide(pres,
    "Banking AI decisions are contestable in law (RBI Digital Lending §6, EU AI Act Art. 86, US FCRA) but not in mechanism. " +
    "RegContest co-emits, with every personal-loan decision, a signed contestability artifact — minimal counterfactuals, " +
    "regulation-bound policy clauses, a pre-computed appeal path, and a causal derivation tree. A re-decisioning runtime then " +
    "serves a re-decision from the artifact alone, without re-invoking the model, with soundness proven over a re-decidable " +
    "region (monotone policy + a monotonicity-constrained model) and provable escalation outside it. This review presents the " +
    "operational substrate: data, pipelines, architecture, algorithms, tech stack, evaluation design, and the first code.");

  // 2 — Since the Zeroth Review
  {
    const s = contentSlide(pres, "Since the Zeroth Review", "What the panel asked for, and where each answer sits today");
    const rows = [
      [{ text: "Open point raised", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Status today", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "What is the data source?", options: { bold: true, color: P.NAVY } }, { text: "Synthetic Indian retail credit dataset (designed; generator in progress)", options: { color: P.TEXT } }],
      [{ text: "Training pipeline?", options: { bold: true, color: P.NAVY } }, { text: "Offline pipeline specified end-to-end; MLflow registry chosen", options: { color: P.TEXT } }],
      [{ text: "Serving pipeline (decision time)?", options: { bold: true, color: P.NAVY } }, { text: "Hot-path architecture locked; latency budget allocated per stage", options: { color: P.TEXT } }],
      [{ text: "Re-decisioning pipeline?", options: { bold: true, color: P.NAVY } }, { text: "Deterministic flow defined; soundness reformulated (region-based)", options: { color: P.GREEN, bold: true } }],
      [{ text: "Tech stack?", options: { bold: true, color: P.NAVY } }, { text: "Python · FastAPI · OPA · DiCE · XGBoost (monotone) · MLflow", options: { color: P.TEXT } }],
      [{ text: "How will you evaluate it?", options: { bold: true, color: P.NAVY } }, { text: "Three metric families: latency, soundness, contestation outcomes", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.65, w: 11.9, colW: [4.4, 7.5], rowH: [0.5, 0.62, 0.62, 0.62, 0.62, 0.62, 0.62], fontFace: "Calibri", fontSize: 12.5, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Scope, regulatory anchor (RBI Digital Lending §6), and the contestability-artifact concept remain as approved.");
  }

  // 3 — The Operational Picture
  {
    const s = contentSlide(pres, "The Operational Picture", "Two pipelines, one runtime, one re-decisioning loop");
    const lanes = [
      { label: "OFFLINE — training / model preparation", items: ["Synthetic data", "Feature eng.", "Train/test split", "XGBoost (monotone)", "MLflow → pinned"] },
      { label: "ONLINE — decision serving (hot path, <250ms p95)", items: ["Ingress", "Manifest", "Model", "Policy (OPA)", "DiCE", "Tree+appeal", "Sign+persist"] },
      { label: "RE-DECISIONING LOOP — when customer contests (no model re-query)", items: ["Evidence", "Region test", "Re-eval policy", "Use derivation", "Decide | ESCALATE"] },
    ];
    let y = 1.7;
    lanes.forEach((lane) => {
      s.addText(lane.label, { x: 0.7, y, w: 11.9, h: 0.3, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 1, margin: 0 });
      const n = lane.items.length, gap = 0.16, w = (11.9 - (n - 1) * gap) / n, by = y + 0.34, h = 0.82;
      lane.items.forEach((t, i) => {
        const x = 0.7 + i * (w + gap);
        const dark = lane.label.startsWith("RE-DECISION");
        s.addShape(pres.shapes.RECTANGLE, { x, y: by, w, h, fill: { color: dark ? P.NAVY : P.CARD }, line: { color: dark ? P.NAVY : P.LINE, width: 1 } });
        s.addText(t, { x, y: by, w, h, fontFace: "Calibri", fontSize: 10.5, bold: true, color: dark ? P.WHITE : P.NAVY, align: "center", valign: "middle", margin: 0, lineSpacingMultiple: 1.05 });
      });
      y = by + h + 0.34;
    });
    caption(pres, s, "Output of each decision: decision · contestability artifact · audit event.");
  }

  // 4 — Data Source
  {
    const s = contentSlide(pres, "Data Source", "Synthetic Indian retail credit — built around RBI norms, not borrowed from US data");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.5, fill: P.CARD, accent: P.AMBER });
    s.addText("WHY SYNTHETIC", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 3, margin: 0 });
    s.addText([
      "No bank grants student access to retail loan books",
      "Finacle data carries IP and DPDP constraints",
      "Public sets (Lending Club, Kaggle) are US-centric — CIBIL ≠ FICO",
      "Indian retail credit has its own distributions (formal/informal, joint apps, EMI culture)",
    ].map(t => ({ text: "→ " + t + "\n", options: {} })), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35 });
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.7, w: 5.85, h: 4.5, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addText("HOW WE MAKE IT REALISTIC", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 3, margin: 0 });
    s.addText([
      "CIBIL: calibrated to published 2024 distribution (mean ~720)",
      "FOIR: constrained to RBI norm for unsecured lending (cap 0.50)",
      "Income: ₹25k–₹2.25L/month",
      "Employment tenure: bimodal (formal vs informal)",
      "Every variable defended by reference to RBI norms / Finacle schemas",
    ].map(t => ({ text: "→ " + t + "\n", options: {} })), { x: 7.05, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 13, color: P.ICE, margin: 0, lineSpacingMultiple: 1.35 });
    caption(pres, s, "Disclosed generative process — a methodology, not fabricated evidence. Cross-checked on German/Home Credit.");
  }

  // 5 — Training Pipeline (with monotone-constraint correction)
  {
    const s = contentSlide(pres, "Training Pipeline (Offline)", "From synthetic data to a pinned, registered, monotone model — reproducible on any laptop");
    const steps = [
      ["01", "Synthetic data generation", "generate_dataset.py → 10k applications (seeded). Outputs parquet + feature_schema.json + seed.", "Python · NumPy · Pandas"],
      ["02", "Feature engineering", "FOIR = (existing + proposed EMI)/income; joint_foir; cibil_band; employment_band. Schema versioned.", "Pandas · feature_engine"],
      ["03", "Train / test split", "Stratified 80/20 on outcome; deterministic split_indices.json for reproducibility.", "scikit-learn"],
      ["04", "Model training (MONOTONE)", "XGBoost with monotone_constraints on income↑, EMI↓, CIBIL↑, tenure↑ — enables the soundness theorem. Grid-verified.", "XGBoost 2.x"],
      ["05", "Model registration", "Logged to local MLflow with metrics + feature schema. Version string binds into manifests.", "MLflow · joblib"],
    ];
    let y = 1.7; const h = 0.92;
    steps.forEach((st) => {
      const hot = st[1].includes("MONOTONE");
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: hot ? "FBEFD9" : P.CARD }, line: { color: hot ? P.AMBER : P.LINE, width: 1 } });
      s.addText(st[0], { x: 0.85, y, w: 0.8, h, fontFace: "Georgia", fontSize: 18, bold: true, color: P.AMBER, valign: "middle", margin: 0 });
      s.addText(st[1], { x: 1.7, y: y + 0.1, w: 3.6, h: h - 0.2, fontFace: "Georgia", fontSize: 13.5, bold: true, color: P.NAVY, valign: "middle", margin: 0 });
      s.addText(st[2], { x: 5.4, y: y + 0.1, w: 5.4, h: h - 0.2, fontFace: "Calibri", fontSize: 11.5, color: P.TEXT, valign: "middle", margin: 0, lineSpacingMultiple: 1.1 });
      s.addText(st[3], { x: 10.9, y: y + 0.1, w: 1.6, h: h - 0.2, fontFace: "Consolas", fontSize: 9.5, color: P.MUTED, valign: "middle", margin: 0 });
      y += h + 0.1;
    });
  }

  // 6 — Serving Pipeline (latency budgets)
  {
    const s = contentSlide(pres, "Serving Pipeline (Online)", "Hot path · target <250ms p95 end-to-end · RegContest overhead alone <100ms");
    const rows = [
      [{ text: "Stage", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "What happens", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "p95 budget", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      ...[["API ingress", "Auth, validation, idempotency", "5 ms"], ["Manifest resolve", "Bind model + policies", "2 ms"], ["Model inference", "Monotone XGBoost prediction", "140 ms"], ["Policy evaluation", "Bound clauses (OPA/Rego)", "10 ms"], ["CF generation", "DiCE genetic search (cached)", "40 ms"], ["Causal + appeal", "Tree + appeal path", "12 ms"], ["Artifact assembly", "Validate, sign, persist", "8 ms"]].map(r => ([{ text: r[0], options: { color: P.TEXT, bold: true } }, { text: r[1], options: { color: P.TEXT } }, { text: r[2], options: { color: P.MUTED } }])),
      [{ text: "RegContest overhead", options: { bold: true, color: P.NAVY } }, { text: "Everything except model inference", options: { color: P.NAVY } }, { text: "≈ 77 ms", options: { bold: true, color: P.NAVY } }],
      [{ text: "End-to-end", options: { bold: true, color: P.NAVY } }, { text: "Including model", options: { color: P.NAVY } }, { text: "≈ 217 ms", options: { bold: true, color: P.NAVY } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.65, w: 11.9, colW: [3.0, 6.4, 2.5], rowH: 0.44, fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Numbers are budgets, not measurements. Validated under Locust load in the evaluation phase.");
  }

  // 7 — Re-Decisioning Pipeline — CORRECTED SOUNDNESS
  {
    const s = contentSlide(pres, "Re-Decisioning Pipeline", "How a contestation is processed — and why it is sound without re-invoking the model");
    const steps = [["1", "Load + verify artifact"], ["2", "Region test (is x' in R(A)?)"], ["3", "Re-eval monotone policy"], ["4", "Monotone model: cutoff?"], ["5", "Decide | ESCALATE"]];
    const n = steps.length, gap = 0.2, w = (11.9 - (n - 1) * gap) / n, y = 1.7, h = 1.0;
    steps.forEach((st, i) => {
      const x = 0.7 + i * (w + gap);
      const dark = i === 4;
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: dark ? P.NAVY : P.CARD }, line: { color: dark ? P.NAVY : P.LINE, width: 1 } });
      s.addText(st[0], { x: x + 0.1, y: y + 0.08, w: 0.5, h: 0.4, fontFace: "Georgia", fontSize: 15, bold: true, color: P.AMBER, margin: 0 });
      s.addText(st[1], { x: x + 0.1, y: y + 0.42, w: w - 0.2, h: h - 0.5, fontFace: "Calibri", fontSize: 11.5, bold: true, color: dark ? P.WHITE : P.NAVY, margin: 0, lineSpacingMultiple: 1.1 });
    });
    // Soundness panel — CORRECTED (region-based, not circular)
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 3.0, w: 11.9, h: 3.1, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 3.0, w: 0.12, h: 3.1, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("SOUNDNESS — THE FORMAL CONTRIBUTION (region-based)", { x: 1.1, y: 3.15, w: 11.3, h: 0.4, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText("Define the re-decidable region R(A): contestations that move only monotone, approval-direction features captured by the artifact. Inside R(A), the monotone hard policy predicates and a monotonicity-constrained model make the outcome analytically known — so the re-decision equals the full-pipeline decision without re-invoking the model. Outside R(A), the runtime escalates.", { x: 1.1, y: 3.6, w: 11.2, h: 1.5, fontFace: "Georgia", fontSize: 15, italic: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.25 });
    s.addText([
      { text: "Theorem 1 — Soundness on R(A).   ", options: { bold: true, color: P.AMBER } },
      { text: "Theorem 2 — Completeness of escalation.   ", options: { bold: true, color: P.AMBER } },
      { text: "Corollary — no unsound automatic decision is possible.", options: { color: P.ICE } },
    ], { x: 1.1, y: 5.25, w: 11.2, h: 0.7, fontFace: "Calibri", fontSize: 13, margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "Replaces the earlier “reconstructible from the tree” phrasing, which was circular if the counterfactual was computed by querying the model.");
  }

  // 8 — Tech Stack
  {
    const s = contentSlide(pres, "Tech Stack — Decisions Made", "Every choice is the boring choice. Novelty lives in the contribution, not the stack.");
    const cells = [
      ["Language", "Python 3.11"], ["HTTP", "FastAPI"], ["Schema", "Pydantic v2"], ["Credit model", "XGBoost 2.x (monotone)"],
      ["Counterfactuals", "DiCE-ML (genetic)"], ["Policy engine", "Open Policy Agent (Rego)"], ["Registry", "MLflow (local)"], ["Artifact store", "Content-addressed → S3"],
      ["Decision index", "PostgreSQL 16"], ["Signing", "Ed25519"], ["Testing", "pytest + hypothesis"], ["Orchestration", "Docker Compose"],
    ];
    const cols = 4, gap = 0.18, w = (11.9 - (cols - 1) * gap) / cols, h = 1.1; let y = 1.8;
    cells.forEach((c, i) => {
      const col = i % cols, row = Math.floor(i / cols);
      const x = 0.7 + col * (w + gap); const yy = y + row * (h + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y: yy, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText(c[0].toUpperCase(), { x: x + 0.2, y: yy + 0.18, w: w - 0.4, h: 0.3, fontFace: "Calibri", fontSize: 10, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
      s.addText(c[1], { x: x + 0.2, y: yy + 0.5, w: w - 0.4, h: 0.5, fontFace: "Consolas", fontSize: 13, bold: true, color: P.NAVY, margin: 0, valign: "top" });
    });
    caption(pres, s, "Default principle: every dependency installs via pip / apt without account creation or licensing.");
  }

  // 9 — Evaluation Infrastructure
  {
    const s = contentSlide(pres, "Evaluation Infrastructure", "Three metric families · each maps to one experiment in the paper");
    const fams = [
      ["01 · LATENCY", "Does artifact overhead stay within budget under load?", "Locust: 100 users, 30-min run. p50/p95/p99 per stage.", "Overhead p95 < 100 ms; e2e < 250 ms; no memory growth."],
      ["02 · SOUNDNESS", "Does region re-decisioning match a full re-query — and escalate elsewhere?", "Contestations inside R(A) vs full-pipeline oracle; out-of-region perturbations checked.", "100% agreement inside R(A); 0 unsound auto-decisions outside."],
      ["03 · OUTCOMES", "What share of contestations overturn, uphold, or escalate?", "Simulate appeal-path options; compare against CAS baseline (post-hoc).", "Overturn in plausible range; escalation measured; ~1s vs days."],
    ];
    let y = 1.7; const h = 1.55;
    fams.forEach((f) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 0.1, h, fill: { color: P.AMBER }, line: { color: P.AMBER } });
      s.addText(f[0], { x: 0.95, y: y + 0.15, w: 2.6, h: h - 0.3, fontFace: "Georgia", fontSize: 14, bold: true, color: P.NAVY, valign: "middle", margin: 0 });
      s.addText(f[1], { x: 3.6, y: y + 0.15, w: 3.3, h: h - 0.3, fontFace: "Calibri", fontSize: 11.5, italic: true, color: P.TEXT, valign: "middle", margin: 0, lineSpacingMultiple: 1.15 });
      s.addText(f[2], { x: 7.0, y: y + 0.15, w: 3.0, h: h - 0.3, fontFace: "Calibri", fontSize: 11, color: P.TEXT, valign: "middle", margin: 0, lineSpacingMultiple: 1.15 });
      s.addText(f[3], { x: 10.1, y: y + 0.15, w: 2.4, h: h - 0.3, fontFace: "Calibri", fontSize: 11, bold: true, color: P.GREEN, valign: "middle", margin: 0, lineSpacingMultiple: 1.15 });
      y += h + 0.12;
    });
    caption(pres, s, "Targets, not measurements. Reproducible from any clone via make eval. E3 and E4 reported together.");
  }

  // 10 — Current Status (honest split)
  {
    const s = contentSlide(pres, "Current Status — Honest Split", "What works, what's in progress, what's planned");
    const cols = [
      { label: "WORKS TODAY", color: P.GREEN, items: ["Framing & literature positioning", "Architecture (HTML + draw.io)", "Artifact schema v0.1", "RBI §6 mapping (end-to-end)", "24-week plan + premortem", "Zeroth deck", "Workspace UI mock", "Repo scaffolding"] },
      { label: "IN PROGRESS", color: P.AMBER, items: ["Synthetic dataset generator", "Schema lock + Pydantic", "code/ subtree layout", "Personal-loan policy bundle", "Monotone model training", "/decide vertical slice"] },
      { label: "PLANNED (BUILD/EVAL)", color: P.NAVY, items: ["DiCE counterfactuals", "Causal tree builder", "Re-decisioning runtime", "Soundness proof sketch", "Locust + soundness eval", "arXiv preprint @ Month 4", "Workshop paper"] },
    ];
    const w = 3.83, gap = 0.2, y = 1.7, h = 4.6;
    cols.forEach((c, i) => {
      const x = 0.7 + i * (w + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.5, fill: { color: c.color }, line: { color: c.color } });
      s.addText(c.label, { x, y: y + 0.05, w, h: 0.4, fontFace: "Calibri", fontSize: 12, bold: true, color: P.WHITE, align: "center", valign: "middle", charSpacing: 2, margin: 0 });
      s.addText(c.items.map(t => ({ text: "• " + t + "\n", options: {} })), { x: x + 0.25, y: y + 0.7, w: w - 0.5, h: h - 0.9, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35, valign: "top" });
    });
  }

  // 10b — Expected Outcomes
  {
    const s = contentSlide(pres, "Expected Outcomes", "What Phase-1 will deliver — figures are targets, not results");
    const rows = [
      [{ text: "Outcome", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Target / definition of done", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Artifact-generation overhead", options: { color: P.TEXT } }, { text: "< 100 ms p95 over model inference (E1)", options: { color: P.TEXT } }],
      [{ text: "Sound model-free re-decision", options: { color: P.TEXT } }, { text: "100% agreement inside R(A); 0 unsound auto-decisions (E3+E4)", options: { color: P.TEXT } }],
      [{ text: "Regulatory coverage", options: { color: P.TEXT } }, { text: "100% RBI §6 clause→field coverage (E5)", options: { color: P.TEXT } }],
      [{ text: "Actionable recourse", options: { color: P.TEXT } }, { text: "Counterfactuals preferred over post-hoc baseline (E6)", options: { color: P.TEXT } }],
      [{ text: "Reproducibility", options: { color: P.TEXT } }, { text: "End-to-end demo from a fresh clone; soundness theorem + proof sketch", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [4.2, 7.7], rowH: [0.5, 0.7, 0.85, 0.7, 0.7, 0.85], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "These are hypotheses/success criteria to be tested in the evaluation phase, not measurements.");
  }

  // 10c — Implementation (30% vertical slice)
  {
    const s = contentSlide(pres, "Implementation — 30% Vertical Slice", "Code already running from a fresh clone (regcontest-vertical-slice/)");
    accentCard(pres, s, { x: 0.7, y: 1.75, w: 5.85, h: 4.4, fill: P.CARD, accent: P.GREEN });
    s.addText("WORKS TODAY (runnable)", { x: 1.0, y: 1.95, w: 5.4, h: 0.4, fontFace: "Calibri", fontSize: 12, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText([
      "Pydantic artifact schema (v0.1)",
      "/decide -> signed (Ed25519) artifact",
      "Completeness gate + RBI §6 gate (refuse on fail)",
      "Re-decisioning runtime (region test; no model call)",
      "Counterfactual witnesses + appeal path",
      "FastAPI service + CLI demo",
    ].map(t => ({ text: "• " + t + "\n", options: {} })), { x: 1.0, y: 2.4, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.75, w: 5.85, h: 4.4, fill: P.NAVY, accent: P.AMBER });
    s.addText("VALIDATED", { x: 7.05, y: 1.95, w: 5.4, h: 0.4, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "9/9 tests pass", options: { bold: true, color: P.WHITE } },
      { text: " — incl. 400 random contestations with ", options: {} },
      { text: "0 unsound auto-decisions.\n\n", options: { bold: true, color: P.AMBER } },
      { text: "Real monotone XGBoost trained: ", options: { color: P.ICE } },
      { text: "AUC 0.9956, monotonicity grid-verified.\n\n", options: { bold: true, color: P.WHITE } },
      { text: "Inside-region re-decision: ", options: { color: P.ICE } },
      { text: "APPROVED in ~0.5 ms, model_invoked = false.", options: { bold: true, color: P.WHITE } },
    ], { x: 7.05, y: 2.4, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 13, color: P.ICE, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Run: python scripts/demo.py · pytest -q · uvicorn regcontest.service:app. Full build (DiCE/OPA/Postgres) follows.");
  }

  // 10d — References
  referencesSlide(pres);

  // 11 — The Ask (dark)
  {
    const s = pres.addSlide(); s.background = { color: P.NAVY_DEEP };
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("THE ASK", { x: 1.1, y: 0.55, w: 11, h: 0.5, fontFace: "Calibri", fontSize: 14, bold: true, color: P.AMBER, charSpacing: 6, margin: 0 });
    s.addText("Operational substrate is locked.\nReady to enter the build phase.", { x: 0.7, y: 2.0, w: 12, h: 1.8, fontFace: "Georgia", fontSize: 36, bold: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.1 });
    s.addText("Every operational question from the zeroth call has a concrete answer — data, training, serving, re-decisioning, stack, and evaluation — all specified before code begins, with the soundness claim now made precise.", { x: 0.7, y: 4.0, w: 12, h: 1.4, fontFace: "Calibri", fontSize: 16, color: P.ICE, italic: true, margin: 0, lineSpacingMultiple: 1.3 });
    const asks = ["Endorse the stack & the region-based soundness", "Approve build-phase entry", "Surface remaining blind spots"];
    const w = 3.9, gap = 0.15, y = 5.85;
    asks.forEach((a, i) => {
      const x = 0.7 + i * (w + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.95, fill: { color: P.NAVY }, line: { color: P.AMBER, width: 1 } });
      s.addText(a, { x: x + 0.25, y, w: w - 0.5, h: 0.95, fontFace: "Calibri", fontSize: 12.5, bold: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.1 });
    });
    s.addShape(pres.shapes.LINE, { x: 0.7, y: 7.05, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
    s.addText("Thank you  ·  Questions welcome", { x: 0.7, y: 7.15, w: 8, h: 0.35, fontFace: "Calibri", fontSize: 12, color: P.ICE, margin: 0 });
  }

  await pres.writeFile({ fileName: OUT });
  console.log("FIRST REVIEW DECK (CORRECTED) BUILT ->", OUT);
})().catch(e => { console.error(e); process.exit(1); });
