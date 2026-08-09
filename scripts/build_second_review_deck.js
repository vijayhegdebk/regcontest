// RegContest — Second Review Deck (pptxgenjs only)
// Run: node scripts/build_second_review_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, SW, initDeck, titleSlide, contentSlide, caption, chip, accentCard, abstractSlide, referencesSlide } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "second_review", "RegContest_Second_Review.pptx");

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Second Review");

  // 1 — Title
  titleSlide(pres, {
    kicker: "REGCONTEST · SECOND REVIEW",
    title: "Detailed Design, First Code,\nFirst Results",
    subtitle: "Detailed algorithm design · candidate contribution · intermediate results — building on the approved operational substrate.",
    footer: "Second Review · Phase-1 · 2026",
  });

  // 1b — Abstract
  abstractSlide(pres,
    "RegContest co-emits a signed contestability artifact with every personal-loan decision and serves a sound, model-free " +
    "re-decision from it over a characterised region (monotone policy + a monotonicity-constrained model), escalating outside. " +
    "Since the First Review the soundness claim has been reformulated from a near-circular statement into two theorems " +
    "(soundness on the region; completeness of escalation). This review presents the detailed algorithm design, the candidate's " +
    "contribution separated into research and engineering, and the first intermediate results (overhead, inside-region soundness, " +
    "RBI §6 coverage). All quantitative figures are targets until measured.");

  // 2 — Since the First Review
  {
    const s = contentSlide(pres, "Since the First Review", "What the panel raised, and where each answer sits today");
    const rows = [
      [{ text: "Open point", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Status now", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Soundness stated informally (risked circularity)", options: { color: P.TEXT } },
       { text: "Reformulated: region-based soundness + proven escalation", options: { color: P.GREEN, bold: true } }],
      [{ text: "Algorithms were high-level", options: { color: P.TEXT } },
       { text: "Detailed: 7 algorithms with invariants & complexity", options: { color: P.TEXT } }],
      [{ text: "No implementation", options: { color: P.TEXT } },
       { text: "Vertical slice: /decide -> signed artifact on synthetic data", options: { color: P.TEXT } }],
      [{ text: "No results", options: { color: P.TEXT } },
       { text: "First intermediate results: E1 overhead, E3a soundness, E5 §6 coverage", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [5.4, 6.5], rowH: [0.5, 0.85, 0.7, 0.8, 0.85], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Scope, regulatory anchor (RBI Digital Lending §6), and the artifact concept remain as approved.");
  }

  // 3 — The corrected soundness story (the key slide)
  {
    const s = contentSlide(pres, "The Corrected Soundness Story", "The single most important change since the First Review");
    // old (retired)
    accentCard(pres, s, { x: 0.7, y: 1.75, w: 5.85, h: 2.0, fill: P.CARD, accent: P.RED });
    s.addText("RETIRED (was near-circular)", { x: 1.0, y: 1.95, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 12, bold: true, color: P.RED, charSpacing: 3, margin: 0 });
    s.addText("“Re-decision is sound because the derivation tree stores the model's response.” If the counterfactual was computed by querying the model, replaying it proves nothing.", { x: 1.0, y: 2.35, w: 5.4, h: 1.3, fontFace: "Calibri", fontSize: 13, color: P.TEXT, italic: true, margin: 0, lineSpacingMultiple: 1.2 });
    // new
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.75, w: 5.85, h: 2.0, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.75, w: 0.1, h: 2.0, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("NOW (region-based)", { x: 7.05, y: 1.95, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 3, margin: 0 });
    s.addText("Define a re-decidable region R(A). Inside it, monotone policy thresholds + a monotonicity-constrained model make the outcome analytically known — no model re-query. Outside it, the runtime escalates.", { x: 7.05, y: 2.35, w: 5.4, h: 1.3, fontFace: "Calibri", fontSize: 13, color: P.ICE, margin: 0, lineSpacingMultiple: 1.2 });
    // two theorems strip
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.05, w: 11.9, h: 1.15, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
    s.addText([
      { text: "Theorem 1 (Soundness on R(A)):  ", options: { bold: true, color: P.NAVY } },
      { text: "inside the region the runtime returns exactly the full-pipeline decision, without invoking the model.\n", options: { color: P.TEXT } },
      { text: "Theorem 2 (Escalation completeness):  ", options: { bold: true, color: P.NAVY } },
      { text: "outside the region the runtime escalates — no unsound automatic decision is possible.", options: { color: P.TEXT } },
    ], { x: 1.0, y: 4.2, w: 11.3, h: 0.9, fontFace: "Calibri", fontSize: 13.5, margin: 0, valign: "middle", lineSpacingMultiple: 1.25 });
    s.addText("Enabler: the scoring model is trained with monotonic constraints on policy-relevant features (income ↑, EMI ↓, CIBIL ↑, tenure ↑).", { x: 0.7, y: 5.4, w: 11.9, h: 0.5, fontFace: "Calibri", fontSize: 13, color: P.NAVY, bold: true, margin: 0 });
    caption(pres, s, "This converts a trivial claim into two defensible theorems — the spine of the research contribution.");
  }

  // 4 — Detailed algorithm design overview
  {
    const s = contentSlide(pres, "Detailed Algorithm Design", "Seven algorithms; two gates enforce correctness");
    const flow = ["Decision\nGeneration", "Causal Tree\n(completeness gate)", "Counterfactuals\n+ Appeal path", "Assembler\n(§6 gate · sign)", "Re-Decisioning\n(region · decide/escalate)"];
    const w = 2.2, h = 1.3, gap = 0.25; const total = flow.length * w + (flow.length - 1) * gap; const startX = (SW - total) / 2; const y = 2.0;
    flow.forEach((t, i) => {
      const x = startX + i * (w + gap);
      const dark = (i === 3 || i === 4);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: dark ? P.NAVY : P.CARD }, line: { color: dark ? P.NAVY : P.LINE, width: 1 } });
      s.addText(t, { x, y, w, h, fontFace: "Calibri", fontSize: 12.5, bold: true, color: dark ? P.WHITE : P.NAVY, align: "center", valign: "middle", margin: 0, lineSpacingMultiple: 1.1 });
      if (i < flow.length - 1) s.addText("→", { x: x + w, y, w: gap, h, fontFace: "Calibri", fontSize: 18, color: P.AMBER, align: "center", valign: "middle", margin: 0 });
    });
    s.addText([
      { text: "Gate 1 — Input-completeness: ", options: { bold: true, color: P.NAVY } },
      { text: "the assembler refuses to emit unless every model/policy feature appears in the derivation tree.\n", options: { color: P.TEXT } },
      { text: "Gate 2 — RBI §6 coverage: ", options: { bold: true, color: P.NAVY } },
      { text: "the assembler refuses to emit unless every required clause maps to a populated, satisfied field.", options: { color: P.TEXT } },
    ], { x: 0.7, y: 3.9, w: 11.9, h: 1.0, fontFace: "Calibri", fontSize: 13.5, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Full design: RegContest-Phase1/second-review/detailed-algorithm-design.md");
  }

  // 5 — Algorithm 6 shown in full
  {
    const s = contentSlide(pres, "Algorithm 6 — Re-Decisioning Runtime", "Why “no model re-query” is true and non-trivial");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.7, w: 11.9, h: 3.5, fill: { color: P.NAVY_DEEP }, line: { color: P.NAVY_DEEP } });
    const code =
"redecide(A, changes):\n" +
"  verify(A);  x' = apply(A.inputs, changes)\n\n" +
"  # (1) region test — is x' inside R(A)?\n" +
"  for f in changes:\n" +
"     if f not in A.F_mu  or  sign(change) != A.mu[f]:  ESCALATE\n\n" +
"  # (2) policy side — recompute monotone hard predicates from stored thresholds\n" +
"  if any HARD clause violated:  return REJECTED        # sound\n\n" +
"  # (3) model side — monotone model => known direction\n" +
"  if monotone_score_clears_cutoff(A, x'):  return APPROVED   # sound, no model\n" +
"  else:                                     ESCALATE";
    s.addText(code, { x: 1.0, y: 1.9, w: 11.3, h: 3.1, fontFace: "Consolas", fontSize: 13.5, color: P.ICE, margin: 0, lineSpacingMultiple: 1.15 });
    s.addText("There is no model import in this module — the absence of a model call is the proof-relevant fact.", { x: 0.7, y: 5.45, w: 11.9, h: 0.5, fontFace: "Calibri", fontSize: 13.5, bold: true, color: P.NAVY, margin: 0 });
    caption(pres, s, "Complexity O(|changes| + clauses); no inference. Tested via property-based tests against a full-pipeline oracle.");
  }

  // 6 — Candidate contribution
  {
    const s = contentSlide(pres, "Contribution of the Candidate", "Research vs engineering, stated honestly");
    accentCard(pres, s, { x: 0.7, y: 1.75, w: 5.85, h: 4.6, fill: P.NAVY, accent: P.AMBER });
    s.addText("RESEARCH (novelty)", { x: 1.05, y: 1.95, w: 5.4, h: 0.4, fontFace: "Calibri", fontSize: 13, bold: true, color: P.AMBER, charSpacing: 3, margin: 0 });
    s.addText([
      { text: "RC1  By-construction contestability artifact as a runtime mechanism.\n\n", options: {} },
      { text: "RC2  Re-decidable-region soundness + escalation completeness.\n\n", options: {} },
      { text: "RC3  Completeness-bearing typed causal derivation tree.\n\n", options: {} },
      { text: "RC4  RBI §6 binding enforced in code at assembly time.", options: {} },
    ], { x: 1.05, y: 2.5, w: 5.3, h: 3.7, fontFace: "Calibri", fontSize: 13.5, color: P.ICE, margin: 0, lineSpacingMultiple: 1.15 });
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.75, w: 5.85, h: 4.6, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
    s.addText("ENGINEERING (reused)", { x: 7.05, y: 1.95, w: 5.4, h: 0.4, fontFace: "Calibri", fontSize: 13, bold: true, color: P.MUTED, charSpacing: 3, margin: 0 });
    s.addText([
      { text: "DiCE-ML — counterfactual generation\n", options: {} },
      { text: "Open Policy Agent (Rego) — policy evaluation\n", options: {} },
      { text: "Ed25519 — artifact signing\n", options: {} },
      { text: "FastAPI / Pydantic — serving path\n", options: {} },
      { text: "XGBoost (monotone) — scoring model\n\n", options: {} },
      { text: "Base papers (GL replication): ", options: { bold: true, color: P.NAVY } },
      { text: "CAS + Sudjianto 2026, reproduced as baselines; RegContest is the measured delta.", options: { color: P.TEXT } },
    ], { x: 7.05, y: 2.5, w: 5.3, h: 3.7, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
  }

  // 7 — Intermediate results
  {
    const s = contentSlide(pres, "Intermediate Results", "Three cheapest, highest-signal experiments — figures are targets until measured");
    const rows = [
      [{ text: "Experiment", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "What it tests", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Result", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "Target", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "E1 — Overhead", options: { color: P.TEXT, bold: true } },
       { text: "Artifact generation cost on the hot path", options: { color: P.TEXT } },
       { text: "‹measure›", options: { color: P.MUTED, italic: true } },
       { text: "< 100 ms p95", options: { color: P.NAVY } }],
      [{ text: "E3a — Soundness", options: { color: P.TEXT, bold: true } },
       { text: "Inside-region agreement vs full-pipeline oracle", options: { color: P.TEXT } },
       { text: "‹measure›", options: { color: P.MUTED, italic: true } },
       { text: "100% (+ 0 unsound)", options: { color: P.NAVY } }],
      [{ text: "E5 — §6 coverage", options: { color: P.TEXT, bold: true } },
       { text: "Every RBI §6 clause maps to a populated field", options: { color: P.TEXT } },
       { text: "‹measure›", options: { color: P.MUTED, italic: true } },
       { text: "100%", options: { color: P.NAVY } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [2.7, 5.3, 1.95, 1.95], rowH: [0.5, 0.85, 0.85, 0.85], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText("Reproducible from a fresh clone via `make eval`; results emitted to CSV; distributions and hardware reported. No target is presented as a measurement.", { x: 0.7, y: 5.0, w: 11.9, h: 0.7, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "E2, E4, E6 (full soundness/escalation at scale, contest latency, recourse quality) are scheduled for the Third Review.");
  }

  // 7b — References
  referencesSlide(pres);

  // 8 — Honest status + ask
  {
    const s = contentSlide(pres, "Status & The Ask", "Toward the 80%-code milestone");
    const cols = [
      { label: "WORKS", color: P.GREEN, items: ["Schema (Pydantic v2)", "/decide → signed artifact", "RBI §6 assembler gate", "Monotone XGBoost + grid-verify"] },
      { label: "IN PROGRESS", color: P.AMBER, items: ["DiCE adapter (monotone)", "Re-decisioning runtime", "E1 / E3a / E5 harness", "Appeal-path composer"] },
      { label: "NEXT (THIRD REVIEW)", color: P.NAVY, items: ["E2 / E4 / E6 + comparison", "Demo + make demo", "arXiv preprint (Month 4)", "Journal draft"] },
    ];
    const w = 3.83, gap = 0.2, y = 1.75, h = 3.6;
    cols.forEach((c, i) => {
      const x = 0.7 + i * (w + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.5, fill: { color: c.color }, line: { color: c.color } });
      s.addText(c.label, { x, y: y + 0.05, w, h: 0.4, fontFace: "Calibri", fontSize: 12, bold: true, color: P.WHITE, align: "center", valign: "middle", charSpacing: 3, margin: 0 });
      s.addText(c.items.map(t => ({ text: "• " + t + "\n", options: {} })), { x: x + 0.25, y: y + 0.7, w: w - 0.5, h: h - 0.9, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.4, valign: "top" });
    });
    s.addText("The ask: endorse the region-based soundness reformulation; confirm intermediate results are on track; flag blind spots before the Third-Review build push.", { x: 0.7, y: 5.6, w: 11.9, h: 0.8, fontFace: "Georgia", fontSize: 15, italic: true, color: P.NAVY, margin: 0, lineSpacingMultiple: 1.2 });
  }

  await pres.writeFile({ fileName: OUT });
  console.log("SECOND REVIEW DECK BUILT ->", OUT);
})().catch(e => { console.error(e); process.exit(1); });
