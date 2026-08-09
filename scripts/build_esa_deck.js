// RegContest — Phase-1 ESA Deck (pptxgenjs only)
// NOTE: Per GL guidelines the ESA must use the Olympus ESA PPT template.
// This deck supplies finished CONTENT to transfer into that template (or to use if no template is mandated for the slide body).
// Run: node scripts/build_esa_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, SW, initDeck, titleSlide, contentSlide, caption, accentCard } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "esa", "RegContest_Phase1_ESA.pptx");

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Phase-1 ESA");

  // 1 — Title
  titleSlide(pres, {
    kicker: "REGCONTEST · PHASE-1 ESA",
    title: "Contestability-by-Construction\nfor Regulated Banking AI",
    subtitle: "A decision-time artifact with provably sound, model-free re-decisioning. M.Tech Data Science · PES + Great Learning.",
    footer: "Phase-1 External Review · Candidate / Guide / HoD · 2026",
  });

  // 2 — Problem & gap
  {
    const s = contentSlide(pres, "Problem & Research Gap", "Contestable in law, not in mechanism");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 3.7, fill: P.CARD, accent: P.RED });
    s.addText("The problem", { x: 1.0, y: 1.9, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.NAVY, margin: 0 });
    s.addText("An AI rejects a loan in seconds; the customer waits ~14 days through a manual grievance loop in which even the bank cannot readily reconstruct why. RBI DL §6, EU AI Act Art. 86, and FCRA assert a right to contest — but specify no mechanism.", { x: 1.0, y: 2.35, w: 5.4, h: 3.0, fontFace: "Calibri", fontSize: 13.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 3.7, fill: P.NAVY, accent: P.AMBER });
    s.addText("The gap", { x: 7.05, y: 1.9, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.AMBER, margin: 0 });
    s.addText("Bank-side governance (Sudjianto 2026, MI9) audits decisions for the bank. Contestability work (CAS, Toni) measures contestability post-hoc. None enacts, by construction at decision time, a customer-side, regulation-bound artifact that supports a sound re-decision.", { x: 7.05, y: 2.35, w: 5.4, h: 3.0, fontFace: "Calibri", fontSize: 13.5, color: P.ICE, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "The 14-day figure is industry-context motivation, not a measured result of this work.");
  }

  // 3 — Base papers & replication
  {
    const s = contentSlide(pres, "Base Papers & Replication", "How RegContest fits the GL Phase-1 model");
    const rows = [
      [{ text: "Designated base work", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "What it does", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } },
       { text: "RegContest delta", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "CAS (arXiv:2506.01662)", options: { bold: true, color: P.NAVY } },
       { text: "Scores contestability post-hoc across 8 properties", options: { color: P.TEXT } },
       { text: "Reproduced as a baseline; RegContest enacts contestability at decision time + adds soundness", options: { color: P.TEXT } }],
      [{ text: "Sudjianto et al. 2026", options: { bold: true, color: P.NAVY } },
       { text: "Bank-side runtime governance for agentic AI", options: { color: P.TEXT } },
       { text: "Adds the customer-side artifact the framework presupposes but does not generate", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [3.2, 4.2, 4.5], rowH: [0.5, 1.3, 1.3], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Phase-1 replicates the baselines; Phase-2 is the novelty extension.");
  }

  // 4 — Contribution
  {
    const s = contentSlide(pres, "Contribution", "Research led; engineering reused");
    const items = [
      ["RC1", "By-construction contestability artifact as a runtime mechanism"],
      ["RC2", "Re-decidable-region soundness + escalation completeness"],
      ["RC3", "Completeness-bearing typed causal derivation tree"],
      ["RC4", "RBI §6 binding enforced in code at assembly time"],
    ];
    let y = 1.75; const h = 0.92;
    items.forEach((it) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 1.15, h, fill: { color: P.NAVY }, line: { color: P.NAVY } });
      s.addText(it[0], { x: 0.7, y, w: 1.15, h, fontFace: "Georgia", fontSize: 18, bold: true, color: P.AMBER, align: "center", valign: "middle", margin: 0 });
      s.addText(it[1], { x: 2.1, y, w: 10.2, h, fontFace: "Calibri", fontSize: 15, color: P.TEXT, valign: "middle", margin: 0 });
      y += h + 0.12;
    });
    caption(pres, s, "Reused (not claimed novel): DiCE · OPA/Rego · Ed25519 · FastAPI · XGBoost.");
  }

  // 5 — Soundness theorem
  {
    const s = contentSlide(pres, "The Soundness Theorem", "Replacing the earlier informal statement");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.7, w: 11.9, h: 1.5, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.7, w: 0.12, h: 1.5, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("Inside the re-decidable region R(A), monotone policy predicates and a monotonicity-constrained model make the outcome analytically known — the runtime returns exactly the full-pipeline decision, with no model re-query. Outside R(A), it escalates.", { x: 1.1, y: 1.7, w: 11.0, h: 1.5, fontFace: "Georgia", fontSize: 17, italic: true, color: P.WHITE, margin: 0, valign: "middle", lineSpacingMultiple: 1.25 });
    s.addText([
      { text: "Theorem 1 — Soundness on R(A).  ", options: { bold: true, color: P.NAVY } },
      { text: "Theorem 2 — Completeness of escalation.  ", options: { bold: true, color: P.NAVY } },
      { text: "Corollary — no unsound automatic decision is possible.", options: { color: P.TEXT } },
    ], { x: 0.7, y: 3.45, w: 11.9, h: 0.7, fontFace: "Calibri", fontSize: 14, margin: 0, lineSpacingMultiple: 1.3 });
    s.addText("Assumptions (stated): A1 derivation completeness · A2 monotone hard predicates · A3 monotone-trained model (grid-verified) · A4 monotone decision rule.", { x: 0.7, y: 4.25, w: 11.9, h: 0.7, fontFace: "Calibri", fontSize: 13, color: P.MUTED, margin: 0, lineSpacingMultiple: 1.25 });
    s.addText("Honest boundary: R(A) is a subset of all contestations, so escalation is non-trivial and is measured, not assumed.", { x: 0.7, y: 5.05, w: 11.9, h: 0.5, fontFace: "Calibri", fontSize: 13, color: P.NAVY, bold: true, margin: 0 });
  }

  // 6 — Results
  {
    const s = contentSlide(pres, "Results", "On disclosed synthetic data — figures are targets until measured");
    const rows = [
      [{ text: "Question", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Metric", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Target", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Result", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "E1 Overhead", options: { color: P.TEXT } }, { text: "non-model p95", options: { color: P.TEXT } }, { text: "< 100 ms", options: { color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "E3 Soundness (inside R(A))", options: { color: P.TEXT } }, { text: "agreement w/ oracle", options: { color: P.TEXT } }, { text: "100%", options: { color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "E4 Safety (outside R(A))", options: { color: P.TEXT } }, { text: "unsound auto-decisions", options: { color: P.TEXT } }, { text: "0", options: { color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "E5 Compliance", options: { color: P.TEXT } }, { text: "RBI §6 coverage", options: { color: P.TEXT } }, { text: "100%", options: { color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
      [{ text: "E6 Recourse", options: { color: P.TEXT } }, { text: "actionability vs baseline", options: { color: P.TEXT } }, { text: "CF preferred", options: { color: P.NAVY } }, { text: "‹measure›", options: { italic: true, color: P.MUTED } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [4.2, 3.5, 2.2, 2.0], rowH: 0.62, fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Reproducible via make eval; CSV-backed; methodology cross-checked on German/Home Credit. No production-performance claim.");
  }

  // 7 — Demo
  {
    const s = contentSlide(pres, "Demonstration", "Code walkthrough + live demo");
    const steps = [
      ["REJECT + artifact", "/decide returns decision + signed artifact together."],
      ["Verify", "signature · completeness · §6 coverage all pass."],
      ["Inside-region → APPROVE", "re-decided from the artifact, no model call (live latency)."],
      ["Outside-region → ESCALATE", "runtime refuses to guess; routes to manual review."],
      ["Audit + compliance", "append-only store; weekly §6 coverage report."],
    ];
    let y = 1.75; const h = 0.85;
    steps.forEach((st, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: i % 2 ? P.WHITE : P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText((i + 1) + ".", { x: 0.9, y, w: 0.6, h, fontFace: "Georgia", fontSize: 16, bold: true, color: P.AMBER, valign: "middle", margin: 0 });
      s.addText(st[0], { x: 1.6, y, w: 4.4, h, fontFace: "Georgia", fontSize: 14, bold: true, color: P.NAVY, valign: "middle", margin: 0 });
      s.addText(st[1], { x: 6.1, y, w: 6.3, h, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, valign: "middle", margin: 0 });
      y += h + 0.1;
    });
    caption(pres, s, "Walkthrough highlights redecision/runtime.py — note the absence of any model import.");
  }

  // 8 — Limitations & Phase-2
  {
    const s = contentSlide(pres, "Limitations & Phase-2", "Stated openly");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.4, fill: P.CARD, accent: P.RED });
    s.addText("Limitations (v1)", { x: 1.0, y: 1.9, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.NAVY, margin: 0 });
    s.addText([
      "Region is a subset → escalation non-trivial",
      "Soundness conditional on monotonicity (grid-verified, not symbolic)",
      "Synthetic data (disclosed; cross-checked)",
      "PII/DPDP handling deferred to v0.2",
      "Single-node performance only",
      "Not agentic in v1; no regulatory-acceptance claim",
    ].map(t => ({ text: "• " + t + "\n", options: {} })), { x: 1.0, y: 2.4, w: 5.4, h: 3.5, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.4, fill: P.CARD, accent: P.GREEN });
    s.addText("Phase-2 (novelty)", { x: 7.05, y: 1.9, w: 5.4, h: 0.4, fontFace: "Georgia", fontSize: 16, bold: true, color: P.NAVY, margin: 0 });
    s.addText([
      "Enlarge the re-decidable region (reduce escalation)",
      "Policy-relevance drift detector",
      "Multi-agent decision flows",
      "Cryptographic (ZKP) verifiability",
      "Second use case (beyond personal loan)",
      "User study (E7) + real-bank integration",
    ].map(t => ({ text: "• " + t + "\n", options: {} })), { x: 7.05, y: 2.4, w: 5.4, h: 3.5, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35 });
  }

  // 9 — Close (dark)
  {
    const s = pres.addSlide(); s.background = { color: P.NAVY_DEEP };
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("CONCLUSION", { x: 1.1, y: 0.55, w: 11, h: 0.5, fontFace: "Calibri", fontSize: 14, bold: true, color: P.AMBER, charSpacing: 6, margin: 0 });
    s.addText("The right to contest has outrun\nthe means to exercise it.", { x: 0.7, y: 2.0, w: 12, h: 1.8, fontFace: "Georgia", fontSize: 36, bold: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.1 });
    s.addText("RegContest supplies the missing means: a decision-time artifact and a re-decisioning runtime — provably sound where it acts, provably cautious where it does not — bound to a real regulation and enforced in code. Phase-1 establishes the mechanism and the proof.", { x: 0.7, y: 4.0, w: 12, h: 1.7, fontFace: "Calibri", fontSize: 16, color: P.ICE, italic: true, margin: 0, lineSpacingMultiple: 1.3 });
    s.addShape(pres.shapes.LINE, { x: 0.7, y: 6.7, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
    s.addText("Thank you  ·  Questions welcome", { x: 0.7, y: 6.8, w: 8, h: 0.35, fontFace: "Calibri", fontSize: 12, color: P.ICE, margin: 0 });
  }

  await pres.writeFile({ fileName: OUT });
  console.log("ESA DECK BUILT ->", OUT);
})().catch(e => { console.error(e); process.exit(1); });
