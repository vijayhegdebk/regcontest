// RegContest — Phase-2 SECOND internal review deck (pptxgenjs only).
// GL/PES expected contents: title & abstract · modified algorithm design ·
// contribution of the candidate · results obtained (intermediate) ·
// references · ~80% of Phase-2 code.
// All numbers on the results slide are real measurements (eval run, synthetic data).
// Run: node scripts/build_phase2_second_review_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, initDeck, titleSlide, contentSlide, caption, accentCard, referencesSlide } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "phase2_second_review", "RegContest_Phase2_Second_Review.pptx");
const bullets = (arr) => arr.map((t) => ({ text: (typeof t === "string" ? "•  " + t : t.text) + "\n", options: t.options || {} }));
const th = (t, align) => ({ text: t, options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, ...(align ? { align } : {}) } });
const FOOTER = "Vijay Hegde · SRN: PES2PGE24DS217 · Guide: Dr. Pulkit Dwedi · M.Tech Data Science · PES University + Great Learning · 2026";

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Phase-2 Second Review");

  // 1 — Title
  titleSlide(pres, {
    kicker: "REGCONTEST · PHASE-2 · SECOND INTERNAL REVIEW",
    title: "The Region Grew.\nThe Guarantee Did Not Move.",
    subtitle: "Modified algorithm design (certificate bounds in place of witness domination), the candidate's contribution, and first measured Phase-2 results.",
    footer: FOOTER,
  });

  // 2 — Title & Abstract
  {
    const s = contentSlide(pres, "Title & Abstract", "RegContest: Contestability-by-Construction for Regulated Banking AI — Phase-2");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 11.9, h: 4.5, fill: P.CARD, accent: P.AMBER });
    s.addText("Phase-1's re-decisioning runtime answers contestations from a signed artifact without calling the model, provably soundly inside a region R(A) — but that region covered only witness-dominating, approval-direction changes, so 72.9% of random contestations escalated. Phase-2 replaces the witness test with a score-certificate lattice: points scored and signed at generation time whose two-sided monotonicity bounds let the runtime decide approve, manual-review or reject — in either direction of change — whenever the bounds pin the decision band. The escalation-completeness theorem is preserved; the region is strictly enlarged; first measurements below. The artifact additionally gains a policy-relevance drift detector and a signed Merkle commitment, with multi-agent provenance and the second use case completing next.",
      { x: 1.1, y: 1.95, w: 11.1, h: 4.0, fontFace: "Calibri", fontSize: 14.5, color: P.TEXT, margin: 0, valign: "top", lineSpacingMultiple: 1.35 });
    caption(pres, s, "All quantitative figures in this deck are real measurements on the disclosed synthetic dataset — none are targets.");
  }

  // 3 — Modified algorithm design (core)
  {
    const s = contentSlide(pres, "Modified Algorithm Design", "Algorithm 6 rewired: witness domination → two-sided certificate bounds");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.6, fill: P.CARD, accent: P.RED });
    s.addText("PHASE-1 (kept as mode=\"witness\")", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.RED, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Region test: only monotone features, approval direction only",
      "Auto-APPROVE iff x′ dominates a verified counterfactual witness",
      "Everything else — favourable-without-witness, any adverse move — escalates",
      "One-sided: can never prove a rejection or a review band",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.8, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.6, fill: P.NAVY, accent: P.GREEN });
    s.addText("PHASE-2 (mode=\"certificates\", default)", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "Every comparable certificate c bounds the contested score:\n", options: { color: P.ICE, fontSize: 12.5 } },
      { text: "x′ ⪰ c ⇒ s(x′) ≥ s(c)     c ⪰ x′ ⇒ s(x′) ≤ s(c)\n\n", options: { color: P.GREEN, fontSize: 12.5, bold: true, fontFace: "Consolas" } },
      { text: "Bounds pin the band → APPROVE / MANUAL-REVIEW / REJECT, guaranteed — adverse directions now decidable. Interval spans a cutoff → ESCALATE, so Theorem 2 (escalation completeness) is preserved verbatim while R(A) strictly grows.\n\n", options: { color: P.ICE, fontSize: 12.5 } },
      { text: "Artifact v0.2: + score_certificates · decision_cutoffs · merkle_root · agent_trace (optional fields; v0.1 stays readable, falls back to witness mode).", options: { color: P.AMBER, fontSize: 11.5, italic: true } },
    ], { x: 7.05, y: 2.35, w: 5.4, h: 3.8, fontFace: "Calibri", margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Model calls still happen only at generation time — redecision.py imports no model, in both modes.");
  }

  // 4 — Modified design: drift guard
  {
    const s = contentSlide(pres, "Modified Design — The Drift Guard", "\"Time can invalidate algorithmic recourse\" (Toni et al., FAccT 2025), operationalised as a gate");
    s.addText(bullets([
      { text: "The failure prevented:  an artifact promises \"reduce your EMI to ₹X and you will be approved\". If the FOIR cap tightens, the model is retrained, or the validity window lapses, replaying that promise would honour recourse the current policy no longer supports.", options: { color: P.TEXT, fontSize: 13 } },
      { text: "Four detectors in drift.py:  policy_bundle_drift · clause_threshold_drift · model_version_drift · counterfactual_expired.", options: { color: P.TEXT, fontSize: 13 } },
      { text: "Graded, not binary:  valid → replay freely · degraded → artifact verifies, promises need re-checking · stale → the runtime refuses to replay and escalates with findings attached.", options: { color: P.TEXT, fontSize: 13 } },
      { text: "Wired in as a gate ahead of the region test:  redecide(artifact, changes, current=deployment).", options: { color: P.TEXT, fontSize: 13, fontFace: "Consolas" } },
    ]), { x: 0.7, y: 1.8, w: 11.9, h: 3.6, fontFace: "Calibri", margin: 0, lineSpacingMultiple: 1.4 });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.5, w: 11.9, h: 1.0, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.5, w: 0.12, h: 1.0, fill: { color: P.GREEN }, line: { color: P.GREEN } });
    s.addText([
      { text: "Already tested:  ", options: { bold: true, color: P.NAVY } },
      { text: "tightening the FOIR cap to 0.40 blocks replay of a counterfactual issued under 0.50; a 90-day jump degrades expired promises (tests/test_phase2.py §2).", options: { color: P.TEXT } },
    ], { x: 1.1, y: 5.5, w: 11.0, h: 1.0, fontFace: "Calibri", fontSize: 12.5, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "Merkle selective disclosure (merkle.py) is implemented alongside — round-trip verification + forgery rejection under test.");
  }

  // 5 — Contribution of the candidate
  {
    const s = contentSlide(pres, "Contribution of the Candidate", "What is original in this work — and what is deliberately reused, with attribution");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 7.4, h: 4.6, fill: P.CARD, accent: P.GREEN });
    s.addText("ORIGINAL CONTRIBUTIONS", { x: 1.0, y: 1.9, w: 6.9, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "The contestability artifact as a runtime mechanism, with regulation binding enforced as an emission gate (Phase-1)",
      "The re-decidable-region formalism and soundness/escalation theorems (Phase-1)",
      "The score-certificate lattice and its two-sided-bound re-decision rule — the Phase-2 region enlargement (this review's core)",
      "Graded drift semantics for recourse validity; the manifest abstraction making the pipeline product-agnostic",
      "All code, tests and evaluation harnesses in the reference implementation",
    ]), { x: 1.0, y: 2.35, w: 6.9, h: 3.8, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35 });
    accentCard(pres, s, { x: 8.3, y: 1.7, w: 4.3, h: 4.6, fill: P.WHITE, accent: P.MUTED });
    s.addText("REUSED, WITH CITATION", { x: 8.6, y: 1.9, w: 3.8, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.MUTED, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      { text: "Counterfactual recourse framing (Wachter; Ustun; DiCE)", options: { fontSize: 11.5, color: P.TEXT } },
      { text: "Monotone-constrained XGBoost (Chen & Guestrin)", options: { fontSize: 11.5, color: P.TEXT } },
      { text: "Drift motivation (Toni et al. 2025)", options: { fontSize: 11.5, color: P.TEXT } },
      { text: "Ed25519 / SHA-256 primitives (cryptography lib)", options: { fontSize: 11.5, color: P.TEXT } },
      { text: "Governance context (Sudjianto et al.; MI9)", options: { fontSize: 11.5, color: P.TEXT } },
    ]), { x: 8.6, y: 2.35, w: 3.8, h: 3.8, fontFace: "Calibri", margin: 0, lineSpacingMultiple: 1.35 });
    caption(pres, s, "The novelty is the mechanism and its guarantee — not the reused explanation components.");
  }

  // 6 — Intermediate results (measured)
  {
    const s = contentSlide(pres, "Intermediate Results — Measured", "Same 654 random contestations replayed through both runtime modes (E4)");
    const rows = [
      [th("Runtime mode"), th("Auto-decided", "center"), th("Escalated", "center"), th("Escalation rate", "center"), th("Unsound", "center")],
      [{ text: "Phase-1 (witness domination)", options: { bold: true, color: P.NAVY } },
       { text: "177", options: { color: P.TEXT, align: "center" } }, { text: "477", options: { color: P.TEXT, align: "center" } },
       { text: "72.9%", options: { bold: true, color: P.RED, align: "center", fontSize: 15 } },
       { text: "0 ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "Phase-2 (certificate bounds)", options: { bold: true, color: P.NAVY } },
       { text: "537", options: { bold: true, color: P.TEXT, align: "center" } }, { text: "117", options: { color: P.TEXT, align: "center" } },
       { text: "17.9%", options: { bold: true, color: P.GREEN, align: "center", fontSize: 15 } },
       { text: "0 ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [4.3, 1.9, 1.9, 2.0, 1.8], rowH: [0.5, 0.75, 0.75], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.1, w: 11.9, h: 1.3, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.1, w: 0.12, h: 1.3, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText([
      { text: "Escalation −55.1 points at unchanged zero-unsound. ", options: { bold: true, color: P.AMBER } },
      { text: "Overhead including certificate generation: 87.4 ms p95 — up from Phase-1's 79.8 ms, still inside the 100 ms budget; certificates cost 7.9 ms p50 (E1b).", options: { color: P.WHITE } },
    ], { x: 1.1, y: 4.1, w: 11.0, h: 1.3, fontFace: "Calibri", fontSize: 14, valign: "middle", margin: 0, lineSpacingMultiple: 1.25 });
    s.addText([
      { text: "Verification:  ", options: { bold: true, color: P.NAVY } },
      { text: "every auto-decision replayed against the full-pipeline oracle; randomized multi-feature and adverse-direction property tests assert redecide == oracle. Synthetic data, single-process eval — disclosed methodology, no production claim.", options: { color: P.TEXT } },
    ], { x: 0.7, y: 5.6, w: 11.9, h: 0.85, fontFace: "Calibri", fontSize: 12.5, margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "Remaining to measure: E6 recourse-quality comparison vs the post-hoc baseline; full 24-test suite completion.");
  }

  // 7 — Code status (~80%)
  {
    const s = contentSlide(pres, "Phase-2 Code — Second-Review Checkpoint", "≈ 80% of the Phase-2 implementation; Phase-1 slice remains green");
    const items = [
      ["certificates.py + redecision.py certificate mode + artifact v0.2", "DONE — measured (E4)", P.GREEN],
      ["drift.py — graded drift detector, wired into redecide()", "DONE — tested", P.GREEN],
      ["merkle.py — selective disclosure + disclose API", "DONE — tested", P.GREEN],
      ["manifests.py — second use case (card-limit) end-to-end", "DONE — oracle checks running", P.GREEN],
      ["flows.py — multi-agent trace + completeness check", "IN PROGRESS", P.AMBER],
      ["E6 recourse-quality harness (vs post-hoc reason codes)", "IN PROGRESS", P.AMBER],
      ["E7 user-study protocol pre-registration", "DRAFTING", P.MUTED],
    ];
    let y = 1.7; const h = 0.64;
    items.forEach((it, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: i % 2 ? P.WHITE : P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText(it[0], { x: 1.0, y, w: 8.2, h, fontFace: "Calibri", fontSize: 12, color: P.TEXT, valign: "middle", margin: 0 });
      s.addText(it[1], { x: 9.2, y, w: 3.2, h, fontFace: "Calibri", fontSize: 10.5, bold: true, color: it[2], align: "right", valign: "middle", margin: 0 });
      y += h + 0.07;
    });
    caption(pres, s, "Next checkpoint (third review): 100% code + demo, full experimental results incl. E6, comparison with existing systems, journal draft status.");
  }

  // 8 — References
  referencesSlide(pres);

  await pres.writeFile({ fileName: OUT });
  console.log("PHASE-2 SECOND REVIEW DECK BUILT ->", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
