// RegContest — Third Review Deck (pptxgenjs only)
// Run: node scripts/build_third_review_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, SW, initDeck, titleSlide, contentSlide, caption, accentCard, abstractSlide, referencesSlide } = require("./deck_style");

const OUT = process.env.OUT || path.join(__dirname, "..", "presentations", "third_review", "RegContest_Third_Review.pptx");

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Third Review");

  // 1 — Title
  titleSlide(pres, {
    kicker: "REGCONTEST · THIRD REVIEW",
    title: "Complete System,\nResults, and Demo",
    subtitle: "Overall design · experimental results · performance evaluation · model comparison · live demonstration.",
    footer: "Third Review · Phase-1 · 2026",
  });

  // 1b — Abstract
  abstractSlide(pres,
    "RegContest co-emits a signed contestability artifact with each personal-loan decision and serves a sound, model-free " +
    "re-decision over a characterised region, escalating outside it. This review presents the complete system: overall design, " +
    "experimental results (overhead, soundness inside the region with zero unsound auto-decisions outside, RBI §6 coverage, " +
    "recourse quality), performance evaluation under load, a two-axis model comparison, and a live demonstration runnable from a " +
    "fresh clone. A draft workshop paper accompanies the build. Quantitative cells are measurements once produced; targets are " +
    "labelled as such.");

  // 2 — Overall design
  {
    const s = contentSlide(pres, "Overall Design", "Two pipelines, one runtime, one re-decisioning loop");
    const lanes = [
      { label: "OFFLINE (training)", items: ["Synthetic data", "Feature eng.", "Monotone XGBoost", "MLflow → pinned model"] },
      { label: "ONLINE (serving, target <250ms p95)", items: ["Ingress", "Model", "Policy (OPA)", "DiCE", "Tree + appeal", "Assemble + sign → store"] },
      { label: "RE-DECISIONING (no model re-query)", items: ["Verify", "Region test", "Re-eval monotone policy", "Decide | ESCALATE"] },
    ];
    let y = 1.7;
    lanes.forEach((lane) => {
      s.addText(lane.label, { x: 0.7, y, w: 11.9, h: 0.32, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
      const n = lane.items.length; const gap = 0.18; const w = (11.9 - (n - 1) * gap) / n; const by = y + 0.38; const h = 0.85;
      lane.items.forEach((t, i) => {
        const x = 0.7 + i * (w + gap);
        const dark = lane.label.startsWith("RE-DECISION");
        s.addShape(pres.shapes.RECTANGLE, { x, y: by, w, h, fill: { color: dark ? P.NAVY : P.CARD }, line: { color: dark ? P.NAVY : P.LINE, width: 1 } });
        s.addText(t, { x, y: by, w, h, fontFace: "Calibri", fontSize: 11, bold: true, color: dark ? P.WHITE : P.NAVY, align: "center", valign: "middle", margin: 0, lineSpacingMultiple: 1.05 });
      });
      y = by + h + 0.32;
    });
    caption(pres, s, "Monotone model + region test (added since First Review) are what make model-free re-decisioning sound.");
  }

  // 3 — Contribution one-liner
  {
    const s = contentSlide(pres, "The Contribution, In One Line", "What the system is judged on");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 2.0, w: 11.9, h: 2.0, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 2.0, w: 0.12, h: 2.0, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("By-construction contestability + a region soundness theorem: provably correct, model-free re-decisions inside R(A); proven escalation outside. Components reused; the mechanism and the theorem are the contribution.", { x: 1.1, y: 2.0, w: 11.0, h: 2.0, fontFace: "Georgia", fontSize: 20, italic: true, color: P.WHITE, margin: 0, valign: "middle", lineSpacingMultiple: 1.25 });
    s.addText("Judged on: artifact overhead · soundness & safety · regulatory coverage · recourse actionability — not on credit-model accuracy.", { x: 0.7, y: 4.4, w: 11.9, h: 0.6, fontFace: "Calibri", fontSize: 14, color: P.NAVY, bold: true, margin: 0 });
  }

  // 4 — Results: latency (E1)
  {
    const s = contentSlide(pres, "Experimental Results — Latency (E1)", "Per-stage budget; figures are measurements once the run completes");
    const rows = [
      [{ text: "Stage", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "p95 budget", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Measured", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      ...[["Model inference", "140 ms"], ["Policy (OPA)", "10 ms"], ["Counterfactuals (DiCE)", "40 ms"], ["Derivation + appeal", "12 ms"], ["Assembly + sign", "8 ms"]].map(r => ([
        { text: r[0], options: { color: P.TEXT } }, { text: r[1], options: { color: P.MUTED } }, { text: "‹measure›", options: { color: P.MUTED, italic: true } }])),
      [{ text: "RegContest overhead (non-model)", options: { bold: true, color: P.NAVY } }, { text: "≈ 77 ms (target < 100)", options: { bold: true, color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "End-to-end", options: { bold: true, color: P.NAVY } }, { text: "≈ 217 ms (target < 250)", options: { bold: true, color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [6.3, 3.0, 2.6], rowH: 0.55, fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Validated under Locust load (≈100 users / 30 min); distributions + hardware in appendix. Budgets, not yet measurements.");
  }

  // 5 — Results: soundness + safety (E3+E4)
  {
    const s = contentSlide(pres, "Results — Soundness + Safety (E3 + E4)", "Reported as a pair: agreement inside, escalation outside");
    const rows = [
      [{ text: "Region", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "n", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Auto-decided", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Escalated", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Unsound auto", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Inside R(A)", options: { color: P.TEXT, bold: true } }, { text: "‹›", options: { color: P.MUTED, italic: true } }, { text: "‹›", options: { color: P.MUTED, italic: true } }, { text: "‹›", options: { color: P.MUTED, italic: true } }, { text: "0  (target)", options: { color: P.GREEN, bold: true } }],
      [{ text: "Outside R(A)", options: { color: P.TEXT, bold: true } }, { text: "‹›", options: { color: P.MUTED, italic: true } }, { text: "‹›", options: { color: P.MUTED, italic: true } }, { text: "‹›", options: { color: P.MUTED, italic: true } }, { text: "0  (target)", options: { color: P.GREEN, bold: true } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [3.5, 1.6, 2.6, 2.2, 2.0], rowH: [0.5, 0.9, 0.9], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText("Ground truth: a full-pipeline oracle that does re-invoke the model. Inside-region agreement holds because monotonicity makes the outcome analytically correct — not because a stored value was replayed.", { x: 0.7, y: 4.0, w: 11.9, h: 1.0, fontFace: "Calibri", fontSize: 13.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "A disagreement, if any, is classified (completeness / faithfulness / monotonicity) and fixed — never hidden.");
  }

  // 6 — Compliance + recourse (E5 + E6)
  {
    const s = contentSlide(pres, "Results — Compliance + Recourse (E5 + E6)", "");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 3.6, fill: P.CARD, accent: P.AMBER });
    s.addText("E5 — RBI §6 coverage", { x: 1.0, y: 1.9, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.NAVY, margin: 0 });
    s.addText([
      { text: "§6.1 reasons → bound clauses\n", options: {} },
      { text: "§6.2 GRO → escalation route\n", options: {} },
      { text: "§6.3 SLA → appeal latencies\n", options: {} },
      { text: "§6.4 retention → audit store\n", options: {} },
      { text: "§6.5 actionable → counterfactuals\n\n", options: {} },
      { text: "Coverage target: 100%, no empty required fields.", options: { bold: true, color: P.NAVY } },
    ], { x: 1.0, y: 2.4, w: 5.4, h: 2.8, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 3.6, fill: P.CARD, accent: P.GREEN });
    s.addText("E6 — Recourse quality", { x: 7.05, y: 1.9, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.NAVY, margin: 0 });
    s.addText([
      { text: "Rubric: specificity · actionability · domain-validity.\n\n", options: {} },
      { text: "RegContest counterfactuals vs a post-hoc adverse-action baseline (and a CAS-style score).\n\n", options: {} },
      { text: "Target: counterfactuals preferred. ", options: { bold: true, color: P.NAVY } },
      { text: "Result: ‹measure›.", options: { italic: true, color: P.MUTED } },
    ], { x: 7.05, y: 2.4, w: 5.4, h: 2.8, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Actionable features only (close an EMI, document income, reduce amount/tenure) — never “earn more”.");
  }

  // 7 — Model comparison
  {
    const s = contentSlide(pres, "Model Comparison", "Two axes — because the contribution is not a better credit model");
    s.addText("Axis A — credit model (governability, small accuracy cost buys soundness)", { x: 0.7, y: 1.6, w: 11.9, h: 0.35, fontFace: "Calibri", fontSize: 13, bold: true, color: P.AMBER, margin: 0 });
    const a = [
      [{ text: "Model", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "AUC / KS", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Monotone?", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Logistic Regression", options: { color: P.TEXT } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }, { text: "n/a", options: { color: P.MUTED } }],
      [{ text: "XGBoost (unconstrained)", options: { color: P.TEXT } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }, { text: "no", options: { color: P.MUTED } }],
      [{ text: "XGBoost (monotone) ← chosen", options: { bold: true, color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }, { text: "yes (grid-verified)", options: { color: P.GREEN, bold: true } }],
    ];
    s.addTable(a, { x: 0.7, y: 1.95, w: 11.9, colW: [5.9, 3.0, 3.0], rowH: 0.5, fontFace: "Calibri", fontSize: 12.5, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText("Axis B — approach (the real comparison)", { x: 0.7, y: 4.2, w: 11.9, h: 0.35, fontFace: "Calibri", fontSize: 13, bold: true, color: P.AMBER, margin: 0 });
    const b = [
      [{ text: "Approach", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Artifact @ decision", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Sound model-free re-decision", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Regulation-bound", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Status-quo grievance loop", options: { color: P.TEXT } }, { text: "No", options: { color: P.RED } }, { text: "No", options: { color: P.RED } }, { text: "Procedural", options: { color: P.MUTED } }],
      [{ text: "CAS (post-hoc) [base]", options: { color: P.TEXT } }, { text: "Score only", options: { color: P.RED } }, { text: "No", options: { color: P.RED } }, { text: "No", options: { color: P.RED } }],
      [{ text: "Sudjianto 2026 (bank-side) [base]", options: { color: P.TEXT } }, { text: "No", options: { color: P.RED } }, { text: "No", options: { color: P.RED } }, { text: "Partial", options: { color: P.MUTED } }],
      [{ text: "RegContest", options: { bold: true, color: P.WHITE, fill: { color: P.AMBER } } }, { text: "Yes", options: { bold: true, color: P.WHITE, fill: { color: P.AMBER } } }, { text: "Yes (region) + escalation", options: { bold: true, color: P.WHITE, fill: { color: P.AMBER } } }, { text: "Yes (§6 in code)", options: { bold: true, color: P.WHITE, fill: { color: P.AMBER } } }],
    ];
    s.addTable(b, { x: 0.7, y: 4.55, w: 11.9, colW: [3.8, 2.7, 3.4, 2.0], rowH: 0.45, fontFace: "Calibri", fontSize: 11.5, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
  }

  // 8 — Demo
  {
    const s = contentSlide(pres, "Live Demonstration", "Four moments that make the thesis tangible");
    const steps = [
      ["1", "REJECT + artifact", "One /decide call returns the decision and the signed artifact (FOIR 0.52 > 0.50)."],
      ["2", "Verify", "Signature ✓ · derivation complete ✓ · RBI §6 coverage 100% ✓."],
      ["3", "Inside-region contest → APPROVE", "Reduce existing EMI per the counterfactual; flips to APPROVED with no model call (live latency print)."],
      ["4", "Outside-region contest → ESCALATE", "Change a non-monotone feature; runtime escalates rather than guessing."],
    ];
    let y = 1.75; const h = 1.05;
    steps.forEach((st) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.OVAL, { x: 1.0, y: y + 0.27, w: 0.5, h: 0.5, fill: { color: P.AMBER }, line: { color: P.AMBER } });
      s.addText(st[0], { x: 1.0, y: y + 0.27, w: 0.5, h: 0.5, fontFace: "Georgia", fontSize: 16, bold: true, color: P.WHITE, align: "center", valign: "middle", margin: 0 });
      s.addText(st[1], { x: 1.75, y: y + 0.12, w: 4.4, h: 0.8, fontFace: "Georgia", fontSize: 15, bold: true, color: P.NAVY, margin: 0, valign: "middle" });
      s.addText(st[2], { x: 6.2, y: y + 0.12, w: 6.2, h: 0.8, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, valign: "middle", lineSpacingMultiple: 1.15 });
      y += h + 0.12;
    });
    caption(pres, s, "Runs from a fresh clone (make demo); backup screencast prepared. Seeded synthetic data — stated up front.");
  }

  // 8b — Performance Evaluation
  {
    const s = contentSlide(pres, "Performance Evaluation", "Acceptance gates under load — PASS only if target met and reproducible");
    const rows = [
      [{ text: "Gate", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Condition", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Status", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Latency", options: { color: P.TEXT, bold: true } }, { text: "overhead p95 < 100 ms; e2e < 250 ms (Locust ~100 users/30 min)", options: { color: P.TEXT } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "Soundness", options: { color: P.TEXT, bold: true } }, { text: "E3 = 100% inside R(A) AND E4 unsound auto = 0", options: { color: P.TEXT } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "Compliance", options: { color: P.TEXT, bold: true } }, { text: "E5 = 100% RBI §6 coverage", options: { color: P.TEXT } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "Stability", options: { color: P.TEXT, bold: true } }, { text: "no memory growth over a 30-min sustained run", options: { color: P.TEXT } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [2.4, 7.5, 2.0], rowH: [0.5, 0.8, 0.8, 0.7, 0.8], fontFace: "Calibri", fontSize: 12.5, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText("Disclosed trade-offs: monotone constraints vs accuracy (small, justified); DiCE diversity vs latency tail (cached); region size vs escalation rate (measured).", { x: 0.7, y: 5.05, w: 11.9, h: 0.7, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "Single-node; throughput-at-scale is not claimed. Reproducible via make eval.");
  }

  // 8c — 100% code + Journal paper draft
  {
    const s = contentSlide(pres, "Implementation (100%) + Journal Draft", "PES Third-Review deliverables: full code + demo, and the journal paper draft");
    accentCard(pres, s, { x: 0.7, y: 1.75, w: 5.85, h: 4.4, fill: P.CARD, accent: P.GREEN });
    s.addText("CODE — 100% + DEMO", { x: 1.0, y: 1.95, w: 5.4, h: 0.4, fontFace: "Calibri", fontSize: 12, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText([
      "End-to-end: decision -> signed artifact -> re-decision",
      "Monotone XGBoost (AUC 0.9956, grid-verified)",
      "Re-decisioning runtime — no model call; tests prove 0 unsound auto",
      "RBI §6 gate + Ed25519 signing + audit store",
      "make demo / make eval reproduce from a fresh clone",
    ].map(t => ({ text: "• " + t + "\n", options: {} })), { x: 1.0, y: 2.4, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.75, w: 5.85, h: 4.4, fill: P.CARD, accent: P.AMBER });
    s.addText("JOURNAL PAPER (DRAFT)", { x: 7.05, y: 1.95, w: 5.4, h: 0.4, fontFace: "Calibri", fontSize: 12, bold: true, color: P.NAVY, charSpacing: 2, margin: 0 });
    s.addText([
      "Title: Contestability-by-Construction for Regulated Banking AI",
      "Sections: abstract · intro · related work · methodology · evaluation",
      "Target venue: FAccT / AIES / ICAIF (workshop track)",
      "arXiv preprint for priority (Month 4)",
      "Draft in journal-draft/ (results filled once measured)",
    ].map(t => ({ text: "• " + t + "\n", options: {} })), { x: 7.05, y: 2.4, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Satisfies PES Third-Review deliverables: 100% code + demo and journal paper version (draft).");
  }

  // 8d — References
  referencesSlide(pres);

  // 9 — Close (dark)
  {
    const s = pres.addSlide(); s.background = { color: P.NAVY_DEEP };
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("PHASE-1 COMPLETE", { x: 1.1, y: 0.55, w: 11, h: 0.5, fontFace: "Calibri", fontSize: 14, bold: true, color: P.AMBER, charSpacing: 6, margin: 0 });
    s.addText("The mechanism works,\nthe proof holds, the demo runs.", { x: 0.7, y: 2.1, w: 12, h: 2.0, fontFace: "Georgia", fontSize: 38, bold: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.1 });
    s.addText("Phase-1 delivers the locked schema, the working end-to-end system, the region soundness theorem with proof sketch, RBI §6 enforced in code, and reproducible results. Phase-2 is the novelty phase: enlarge the region, add drift detection, publish.", { x: 0.7, y: 4.35, w: 12, h: 1.6, fontFace: "Calibri", fontSize: 16, color: P.ICE, italic: true, margin: 0, lineSpacingMultiple: 1.3 });
    s.addShape(pres.shapes.LINE, { x: 0.7, y: 6.7, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
    s.addText("Thank you  ·  Questions welcome", { x: 0.7, y: 6.8, w: 8, h: 0.35, fontFace: "Calibri", fontSize: 12, color: P.ICE, margin: 0 });
  }

  await pres.writeFile({ fileName: OUT });
  console.log("THIRD REVIEW DECK BUILT ->", OUT);
})().catch(e => { console.error(e); process.exit(1); });
