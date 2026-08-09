// RegContest — Phase-2 THIRD internal review deck (pptxgenjs only).
// GL/PES expected contents: title & abstract · overall design (Phase I + II) ·
// experimental results · performance evaluation · comparison with existing
// system · references · 100% code + demo · journal paper status.
// Honesty: the journal paper is a completed DRAFT — no publication is claimed.
// Run: node scripts/build_phase2_third_review_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, initDeck, titleSlide, contentSlide, caption, accentCard, referencesSlide } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "phase2_third_review", "RegContest_Phase2_Third_Review.pptx");
const bullets = (arr) => arr.map((t) => ({ text: (typeof t === "string" ? "•  " + t : t.text) + "\n", options: t.options || {} }));
const th = (t, align) => ({ text: t, options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, ...(align ? { align } : {}) } });
const FOOTER = "Vijay Hegde · SRN: PES2PGE24DS217 · Guide: Dr. Pulkit Dwedi · M.Tech Data Science · PES University + Great Learning · 2026";

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Phase-2 Third Review");

  // 1 — Title
  titleSlide(pres, {
    kicker: "REGCONTEST · PHASE-2 · THIRD INTERNAL REVIEW",
    title: "Complete, Measured,\nand Ready for the ESA",
    subtitle: "Overall design across both phases · full experimental results · performance evaluation · comparison with existing systems · 100% code with demo · journal draft.",
    footer: FOOTER,
  });

  // 2 — Title & Abstract
  {
    const s = contentSlide(pres, "Title & Abstract", "RegContest: Contestability-by-Construction for Regulated Banking AI — Phase-2 complete");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 11.9, h: 4.5, fill: P.CARD, accent: P.AMBER });
    s.addText("RegContest makes regulated banking decisions contestable by construction: every decision co-emits a signed contestability artifact, and a runtime that never calls the model serves provably correct re-decisions inside a characterised region, escalating everywhere else. Phase-2 delivered every code item its Phase-1 assessment scoped: score certificates enlarge the provable region — escalation 72.9% → 17.9% on the same 654 random contestations, still zero unsound automatic decisions in both modes; a graded drift detector stops stale recourse from being replayed; any artifact field can be proven to a third party via Merkle selective disclosure; multi-agent provenance is recorded and checked; and a second banking product (card-limit change) runs through the identical pipeline by swapping one manifest. 24 tests pass; recourse quality beats the post-hoc baseline on every mechanical criterion; the journal draft is complete.",
      { x: 1.1, y: 1.95, w: 11.1, h: 4.0, fontFace: "Calibri", fontSize: 14.5, color: P.TEXT, margin: 0, valign: "top", lineSpacingMultiple: 1.35 });
    caption(pres, s, "Every figure in this deck is a real measurement on the disclosed synthetic dataset (single-process eval) — never a production claim.");
  }

  // 3 — Overall design (Phase I + II)
  {
    const s = contentSlide(pres, "Overall Design — Phase-1 + Phase-2", "Two planes: the model may be called only at decision time; contest time runs from the artifact alone");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.6, fill: P.CARD, accent: P.NAVY });
    s.addText("DECISION TIME (model allowed)", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Manifest-driven intake → features (FOIR / limit-multiple) → hard clauses → monotone model → cutoff bands",
      "Assembler: causal derivation tree + completeness gate · counterfactual witnesses · score-certificate lattice (Phase-2) · evidence + RBI §6 gate",
      "Emit: Ed25519-signed artifact v0.2 with signed Merkle root (Phase-2) and optional agent_trace (Phase-2)",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.8, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.6, fill: P.NAVY, accent: P.AMBER });
    s.addText("CONTEST TIME (no model access)", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      { text: "Drift gate (Phase-2): stale artifacts refuse to replay — escalate with findings", options: { color: P.ICE, fontSize: 12 } },
      { text: "Region test: only monotone features may change", options: { color: P.ICE, fontSize: 12 } },
      { text: "Hard clauses re-checked analytically (no model)", options: { color: P.ICE, fontSize: 12 } },
      { text: "Certificate bounds (Phase-2): interval pins the band → APPROVE / REVIEW / REJECT; else ESCALATE. Witness mode kept for v0.1 artifacts", options: { color: P.ICE, fontSize: 12 } },
      { text: "Every response: model_invoked = false", options: { color: P.AMBER, fontSize: 12, bold: true } },
    ]), { x: 7.05, y: 2.35, w: 5.4, h: 3.8, fontFace: "Calibri", margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Soundness assumptions A1–A4 unchanged from Phase-1; Theorem 2 (escalation completeness) preserved under the enlarged region.");
  }

  // 4 — Experimental results
  {
    const s = contentSlide(pres, "Experimental Results", "Full evaluation run · synthetic data · reproducible from a fresh clone (make eval / make test)");
    const rows = [
      [th("Experiment"), th("What it asks"), th("Target", "center"), th("Measured", "center")],
      [{ text: "E1  Overhead", options: { bold: true, color: P.NAVY } }, { text: "Artifact + certificate cost over inference (p95)", options: { color: P.TEXT } }, { text: "< 100 ms", options: { color: P.MUTED, align: "center" } }, { text: "87.4 ms ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E2  Re-decision vs re-run", options: { bold: true, color: P.NAVY } }, { text: "Contest served from the artifact alone", options: { color: P.TEXT } }, { text: "no model", options: { color: P.MUTED, align: "center" } }, { text: "0.83 ms p50 · model_invoked = false ✓", options: { bold: true, color: P.GREEN, align: "center", fontSize: 11 } }],
      [{ text: "E3  Soundness (inside)", options: { bold: true, color: P.NAVY } }, { text: "Agreement with the full-pipeline oracle", options: { color: P.TEXT } }, { text: "100%", options: { color: P.MUTED, align: "center" } }, { text: "100% (453/453) ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E4  Safety + region", options: { bold: true, color: P.NAVY } }, { text: "Unsound auto-decisions · escalation rate", options: { color: P.TEXT } }, { text: "0 · lower", options: { color: P.MUTED, align: "center" } }, { text: "0 unsound · 72.9% → 17.9% ✓", options: { bold: true, color: P.GREEN, align: "center", fontSize: 11 } }],
      [{ text: "E5  Compliance", options: { bold: true, color: P.NAVY } }, { text: "RBI §6 clause coverage per artifact", options: { color: P.TEXT } }, { text: "100%", options: { color: P.MUTED, align: "center" } }, { text: "100% (361/361) ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E6  Recourse quality", options: { bold: true, color: P.NAVY } }, { text: "Artifact recourse vs post-hoc reason codes", options: { color: P.TEXT } }, { text: "dominate", options: { color: P.MUTED, align: "center" } }, { text: "100/100/100/100% vs 0/0/71.5/0% ✓", options: { bold: true, color: P.GREEN, align: "center", fontSize: 10.5 } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.65, w: 11.9, colW: [2.9, 4.3, 1.7, 3.0], rowH: 0.62, fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "E6: 431 recourse items across 216 rejected artifacts; every criterion computed, flip test oracle-verified. E7 (human study): protocol pre-registered, not run — no human data claimed.");
  }

  // 5 — Performance evaluation
  {
    const s = contentSlide(pres, "Performance Evaluation", "Where the milliseconds go, and what re-decision independence actually buys");
    const rows = [
      [th("Stage (E1b, p50)"), th("ms", "center"), th("Note")],
      [{ text: "Counterfactual search", options: { color: P.TEXT } }, { text: "54.0", options: { align: "center", bold: true, color: P.NAVY } }, { text: "dominates — caching is the first optimisation target", options: { color: P.TEXT } }],
      [{ text: "Certificate lattice (Phase-2)", options: { color: P.TEXT } }, { text: "7.9", options: { align: "center", bold: true, color: P.NAVY } }, { text: "the price of the 4× region — buys escalation 72.9% → 17.9%", options: { color: P.TEXT } }],
      [{ text: "Model inference", options: { color: P.TEXT } }, { text: "0.92", options: { align: "center", color: P.TEXT } }, { text: "monotone XGBoost (AUC 0.9956, grid-verified)", options: { color: P.TEXT } }],
      [{ text: "Signing (Ed25519)", options: { color: P.TEXT } }, { text: "0.17", options: { align: "center", color: P.TEXT } }, { text: "negligible", options: { color: P.TEXT } }],
      [{ text: "All other governance stages", options: { color: P.TEXT } }, { text: "< 0.03", options: { align: "center", color: P.TEXT } }, { text: "features, policy, derivation tree, evidence, §6 mapping", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.65, w: 11.9, colW: [3.6, 1.4, 6.9], rowH: 0.56, fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.15, w: 11.9, h: 1.25, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.15, w: 0.12, h: 1.25, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText([
      { text: "Two honest notes:  ", options: { bold: true, color: P.AMBER } },
      { text: "E2's raw speed-up over a full re-run is modest (1.2× — this slice's model is fast); the property that matters is that re-decision needs no model access at all. And all figures are single-process: the 100-user/30-min load test is scripted (make load) but has not been executed.", options: { color: P.WHITE } },
    ], { x: 1.1, y: 5.15, w: 11.0, h: 1.25, fontFace: "Calibri", fontSize: 13, valign: "middle", margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "Re-decision latency: 0.83 ms p50 / 0.99 ms p95, no model call — contest-time serving is independent of model availability and licensing.");
  }

  // 6 — Comparison with existing systems
  {
    const s = contentSlide(pres, "Comparison with Existing Systems", "The empty cell RegContest fills — and the measured E6 head-to-head");
    const rows = [
      [th("Approach"), th("For whom"), th("What it lacks for contestability")],
      [{ text: "Bank-side governance (Sudjianto 2026; MI9)", options: { color: P.TEXT } }, { text: "institution", options: { align: "center", color: P.TEXT } }, { text: "no customer artifact, no re-decision", options: { color: P.TEXT } }],
      [{ text: "Policy Cards (2025)", options: { color: P.TEXT } }, { text: "institution", options: { align: "center", color: P.TEXT } }, { text: "static; unbound to specific decisions", options: { color: P.TEXT } }],
      [{ text: "CAS post-hoc scoring (2025)", options: { color: P.TEXT } }, { text: "auditor", options: { align: "center", color: P.TEXT } }, { text: "rates contestability; does not enact it", options: { color: P.TEXT } }],
      [{ text: "Adverse-action reason codes (status quo)", options: { color: P.TEXT } }, { text: "customer", options: { align: "center", color: P.TEXT } }, { text: "no target, no verified flip, no SLA — see E6 below", options: { color: P.TEXT } }],
      [{ text: "RegContest (this work)", options: { bold: true, color: P.NAVY } }, { text: "customer + institution", options: { align: "center", bold: true, color: P.NAVY, fontSize: 11 } }, { text: "by-construction artifact · sound model-free re-decision · RBI §6 in code · drift-guarded · selectively disclosable", options: { bold: true, color: P.NAVY, fontSize: 11 } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.65, w: 11.9, colW: [4.4, 2.2, 5.3], rowH: 0.6, fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText([
      { text: "Measured head-to-head (E6), artifact recourse vs post-hoc reason codes:  ", options: { bold: true, color: P.NAVY } },
      { text: "concrete numeric target 100% vs 0% · oracle-verified decision flip 100% vs 0% · customer-actionable feature 100% vs 71.5% · evidence type + SLA 100% vs 0% (431 vs 432 items, mean sparsity 1.0 both arms).", options: { color: P.TEXT } },
    ], { x: 0.7, y: 5.35, w: 11.9, h: 1.1, fontFace: "Calibri", fontSize: 12.5, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "Every E6 criterion is computed, not judged — the flip test replays each recourse through the full-pipeline oracle (make eval-recourse).");
  }

  // 7 — 100% code + demo
  {
    const s = contentSlide(pres, "100% Code — Demonstration", "24/24 tests green · live demo: scripts/demo.py or the interactive RegContest_ESA2_Demo.html");
    const steps = [
      ["1", "REJECT + artifact v0.2", "FOIR 0.61 breaches the cap; artifact carries certificates, cutoffs, signed Merkle root"],
      ["2", "In-region contest → APPROVE", "re-decided from the artifact, no model, ~1 ms"],
      ["3", "Adverse change → sound auto-REJECT", "certificate upper bound stays under the review cutoff — Phase-1 escalated this"],
      ["4", "Stale policy → drift ESCALATE", "FOIR cap tightened after issuance; the runtime refuses to replay the old promise"],
      ["5", "Selective disclosure", "one field + Merkle proof verifies; a forged value fails"],
      ["6", "Card-limit case + agent trace", "second product, same pipeline; per-agent provenance, outcome bit-identical"],
    ];
    let y = 1.7; const h = 0.7;
    steps.forEach((st, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: i % 2 ? P.WHITE : P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText(st[0] + ".", { x: 0.95, y, w: 0.6, h, fontFace: "Georgia", fontSize: 15, bold: true, color: P.AMBER, valign: "middle", margin: 0 });
      s.addText(st[1], { x: 1.65, y, w: 4.6, h, fontFace: "Georgia", fontSize: 12.5, bold: true, color: P.NAVY, valign: "middle", margin: 0 });
      s.addText(st[2], { x: 6.35, y, w: 6.1, h, fontFace: "Calibri", fontSize: 11.5, color: P.TEXT, valign: "middle", margin: 0 });
      y += h + 0.08;
    });
    caption(pres, s, "Suite: 10 Phase-1 + 14 Phase-2 tests, incl. 800 randomized oracle checks across both use cases. Reproduce: make test · make demo · make eval.");
  }

  // 8 — Journal paper status
  {
    const s = contentSlide(pres, "Journal Paper — Status", "Stated honestly: the draft is complete; no acceptance or publication is claimed");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.GREEN });
    s.addText("DONE", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Full journal version drafted (IEEEtran): mechanism + formal results + certificate-based region enlargement + complete evaluation E1–E6",
      "Phase-1 draft version maintained separately for the record",
      "Both Overleaf-ready; all numbers traced to the eval harness — no fabricated results",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: P.WHITE, accent: P.AMBER });
    s.addText("NEXT (POST-REVIEW)", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      { text: "Target venues: FAccT / AIES / ICAIF (workshop or short track first)", options: { fontSize: 12.5, color: P.TEXT } },
      { text: "arXiv preprint to establish the timestamp", options: { fontSize: 12.5, color: P.TEXT } },
      { text: "Anonymisation pass for double-blind submission", options: { fontSize: 12.5, color: P.TEXT } },
      { text: "Publication proof to follow submission — presented as pending, per the programme requirement", options: { fontSize: 12.5, color: P.MUTED, italic: true } },
    ]), { x: 7.05, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", margin: 0, lineSpacingMultiple: 1.35 });
    caption(pres, s, "The claims-audit discipline applies to the paper too: draft ≠ submitted ≠ accepted — this slide says exactly which one is true.");
  }

  // 9 — References
  referencesSlide(pres);

  await pres.writeFile({ fileName: OUT });
  console.log("PHASE-2 THIRD REVIEW DECK BUILT ->", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
