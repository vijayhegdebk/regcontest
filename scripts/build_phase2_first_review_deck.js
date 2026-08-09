// RegContest — Phase-2 FIRST internal review deck (pptxgenjs only).
// GL/PES expected contents: Phase-1 review · novelty proposal · title & abstract ·
// proposed system (Phase II) · algorithms/techniques · expected outcomes ·
// references · ~40% of Phase-2 code.
// Honesty: expected outcomes are TARGETS here, labelled as such — the measured
// results appear in the second/third review and ESA-2 decks.
// Run: node scripts/build_phase2_first_review_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, initDeck, titleSlide, contentSlide, caption, accentCard, referencesSlide } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "phase2_first_review", "RegContest_Phase2_First_Review.pptx");
const bullets = (arr) => arr.map((t) => ({ text: (typeof t === "string" ? "•  " + t : t.text) + "\n", options: t.options || {} }));
const FOOTER = "Vijay Hegde · SRN: PES2PGE24DS217 · Guide: Dr. Pulkit Dwedi · M.Tech Data Science · PES University + Great Learning · 2026";

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Phase-2 First Review");

  // 1 — Title
  titleSlide(pres, {
    kicker: "REGCONTEST · PHASE-2 · FIRST INTERNAL REVIEW",
    title: "From Sound to Wide:\nThe Phase-2 Novelty Proposal",
    subtitle: "Phase-1 proved a sound, model-free re-decisioning mechanism. Phase-2 proposes to enlarge its provable region with score certificates — and to make the artifact drift-aware, verifiable and portable.",
    footer: FOOTER,
  });

  // 2 — Title & Abstract
  {
    const s = contentSlide(pres, "Title & Abstract", "RegContest: Contestability-by-Construction for Regulated Banking AI — Phase-2");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 11.9, h: 4.5, fill: P.CARD, accent: P.AMBER });
    s.addText("Every banking decision co-emits a signed contestability artifact — counterfactual flip-conditions, RBI-§6-bound policy clauses, an appeal path with SLAs, a causal derivation tree — and a runtime that never calls the model serves provably correct re-decisions inside a characterised region R(A), escalating everywhere else. Phase-1 delivered and measured this mechanism. Phase-2 addresses its one honest gap — 72.9% of random contestations escalate — by carrying score certificates in the artifact: points whose scores the model verified at generation time, which monotonicity turns into two-sided bounds at contest time. Alongside the enlarged region, Phase-2 adds a policy-relevance drift detector, Merkle selective disclosure, multi-agent provenance, and a second banking product through the same manifest-driven pipeline.",
      { x: 1.1, y: 1.95, w: 11.1, h: 4.0, fontFace: "Calibri", fontSize: 14.5, color: P.TEXT, margin: 0, valign: "top", lineSpacingMultiple: 1.35 });
    caption(pres, s, "Same project, same theorem discipline — Phase-2 is scoped by the Phase-1 ESA's own final slide.");
  }

  // 3 — Phase-1 review
  {
    const s = contentSlide(pres, "Phase-1 Review", "What was delivered, measured and honestly flagged at the Phase-1 ESA");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.GREEN });
    s.addText("DELIVERED & MEASURED", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Signed artifact v0.1 co-emitted with every decision; §6 + completeness gates refuse non-compliant artifacts",
      "Model-free re-decisioning runtime (imports no model) — sound inside R(A) by Theorems 1–2",
      "Measured: overhead 79.8 ms p95 (< 100 ms budget) · 453/453 oracle agreement · 0 unsound across 654 random contestations · 100% §6 coverage",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addText("THE GAP PHASE-2 ATTACKS", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "72.9%", options: { bold: true, color: P.AMBER, fontSize: 34 } },
      { text: "  of random contestations escalated\n\n", options: { color: P.ICE, fontSize: 15 } },
      { text: "Phase-1 auto-decides only when the contested inputs dominate a counterfactual witness in the approval direction. Favourable moves without a witness, and every adverse move, go to a human. Safe — but narrow.", options: { color: P.ICE, fontSize: 13 } },
    ], { x: 7.05, y: 2.35, w: 5.4, h: 3.5, fontFace: "Georgia", margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "\"R(A) is a strict subset — escalation is non-trivial by design\" (Phase-1 ESA). Enlarging it soundly is the Phase-2 problem statement.");
  }

  // 4 — Novelty proposal
  {
    const s = contentSlide(pres, "Novelty Proposal — Score Certificates", "Turn every generation-time model call into a permanent, reusable bound");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 11.9, h: 1.35, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 0.12, h: 1.35, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("At artifact-generation time — the only time the model may be called — score a small lattice of points and sign the verified scores into the artifact. At contest time, monotonicity turns every comparable certificate into a bound on the new score: decisions in either direction, still no model call.",
      { x: 1.1, y: 1.65, w: 11.0, h: 1.35, fontFace: "Georgia", fontSize: 15, italic: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    s.addText(bullets([
      { text: "Why it is novel here:  witness domination proves only one-sided, approval-direction changes; two-sided certificate bounds make adverse and multi-feature contestations provably decidable — the region grows, Theorem 2 (escalation completeness) is untouched.", options: { color: P.TEXT, fontSize: 13 } },
      { text: "Supporting novelties:  a graded policy-relevance drift detector (operationalising Toni et al., FAccT 2025) · Merkle selective disclosure (the pre-ZKP step) · per-agent provenance for multi-agent flows · a manifest abstraction carrying a second banking product through the same pipeline.", options: { color: P.TEXT, fontSize: 13 } },
      { text: "What is NOT claimed:  no new counterfactual method, no autonomous agents, no zero-knowledge proofs yet, no bank deployment.", options: { color: P.MUTED, fontSize: 12.5, italic: true } },
    ]), { x: 0.7, y: 3.3, w: 11.9, h: 3.1, fontFace: "Calibri", margin: 0, lineSpacingMultiple: 1.35 });
    caption(pres, s, "The claims-audit discipline continues: every proposed item lands with a test or a measurement, or is reported as not done.");
  }

  // 5 — Proposed system (Phase-2)
  {
    const s = contentSlide(pres, "Proposed System — Phase-2", "The six-item mandate from the Phase-1 ESA final slide, mapped to planned modules");
    const items = [
      ["1", "Enlarge the re-decidable region", "certificates.py — score-certificate lattice; redecision.py gains a certificate mode (Phase-1 witness mode kept for comparison)"],
      ["2", "Policy-relevance drift detector", "drift.py — policy-bundle / clause-threshold / model-version / temporal drift, graded valid · degraded · stale"],
      ["3", "Multi-agent decision flows", "flows.py — typed agent pipeline with per-agent provenance (agent_trace) + trace-completeness check"],
      ["4", "Cryptographic verifiability (pre-ZKP)", "merkle.py — signed Merkle root; disclose one field + inclusion proof via the API"],
      ["5", "Second use case", "manifests.py — declarative manifests; card-limit change through the untouched pipeline"],
      ["6", "User study / bank integration", "E7 protocol to be pre-registered (human study needs participants); bank integration out of scope — stated, not attempted"],
    ];
    let y = 1.6; const h = 0.82;
    items.forEach((it, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: i % 2 ? P.WHITE : P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText(it[0], { x: 0.95, y, w: 0.6, h, fontFace: "Georgia", fontSize: 16, bold: true, color: P.AMBER, valign: "middle", margin: 0 });
      s.addText(it[1], { x: 1.6, y, w: 3.8, h, fontFace: "Georgia", fontSize: 12.5, bold: true, color: P.NAVY, valign: "middle", margin: 0, lineSpacingMultiple: 1.05 });
      s.addText(it[2], { x: 5.5, y, w: 7.0, h, fontFace: "Calibri", fontSize: 11, color: P.TEXT, valign: "middle", margin: 0, lineSpacingMultiple: 1.1 });
      y += h + 0.08;
    });
    caption(pres, s, "Artifact schema goes v0.1 → v0.2 with optional fields only — v0.1 artifacts stay readable (witness-mode fallback).");
  }

  // 6 — Algorithms / techniques
  {
    const s = contentSlide(pres, "Algorithms & Techniques", "The certificate-bound re-decision — the modified core of Algorithm 6");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.6, fill: P.CARD, accent: P.NAVY });
    s.addText("GENERATION TIME (model allowed)", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Build lattice: base point · every counterfactual witness · graded points between them (~10–20)",
      "Score each point with the monotone model; sign (point, score) pairs into the artifact",
      "Carry decision cutoffs (approve / review bands) in the artifact",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.8, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.35 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.6, fill: P.NAVY, accent: P.AMBER });
    s.addText("CONTEST TIME (no model)", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "x′ ⪰ c  ⇒  score(x′) ≥ score(c)\n", options: { color: P.GREEN, fontSize: 13, bold: true, fontFace: "Consolas" } },
      { text: "c ⪰ x′  ⇒  score(x′) ≤ score(c)\n\n", options: { color: P.GREEN, fontSize: 13, bold: true, fontFace: "Consolas" } },
      { text: "Combine all comparable certificates into a bound interval; if it pins the decision band → APPROVE / MANUAL-REVIEW / REJECT, guaranteed. If it spans a cutoff → ESCALATE, exactly as before.\n\n", options: { color: P.ICE, fontSize: 13 } },
      { text: "redecision.py continues to import no model — soundness stays structural, not procedural.", options: { color: P.AMBER, fontSize: 12.5, italic: true } },
    ], { x: 7.05, y: 2.35, w: 5.4, h: 3.8, fontFace: "Calibri", margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Techniques reused with attribution: monotone XGBoost (Chen & Guestrin), analytic monotone counterfactual search (DiCE-style), Ed25519 signing, SHA-256 Merkle trees.");
  }

  // 7 — Expected outcomes (targets!)
  {
    const s = contentSlide(pres, "Expected Outcomes", "Targets to be measured — every number below is a hypothesis until the eval harness says otherwise");
    const rows = [
      [{ text: "Outcome", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }, { text: "Target", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, align: "center" } }, { text: "How it will be verified", options: { bold: true, color: P.WHITE, fill: { color: P.NAVY } } }],
      [{ text: "Escalation rate under certificate mode", options: { color: P.TEXT } }, { text: "materially below 72.9%", options: { align: "center", color: P.TEXT } }, { text: "E4 replayed through both runtimes on the same contestations", options: { color: P.TEXT } }],
      [{ text: "Unsound automatic decisions", options: { color: P.TEXT } }, { text: "exactly 0 (unchanged)", options: { align: "center", color: P.TEXT } }, { text: "every auto-decision checked against the full-pipeline oracle + randomized property tests", options: { color: P.TEXT } }],
      [{ text: "Artifact overhead incl. certificates", options: { color: P.TEXT } }, { text: "p95 < 100 ms", options: { align: "center", color: P.TEXT } }, { text: "E1 re-measured; E1b per-stage breakdown added", options: { color: P.TEXT } }],
      [{ text: "Stale recourse never replayed", options: { color: P.TEXT } }, { text: "drift gate blocks", options: { align: "center", color: P.TEXT } }, { text: "tests: threshold drift blocks replay; expiry degrades", options: { color: P.TEXT } }],
      [{ text: "Second use case, same pipeline", options: { color: P.TEXT } }, { text: "0 pipeline forks", options: { align: "center", color: P.TEXT } }, { text: "card-limit manifest end-to-end + randomized oracle checks", options: { color: P.TEXT } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [4.1, 2.6, 5.2], rowH: 0.62, fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "Stated as targets, per the project's honesty guardrail — no figure on this slide is a result.");
  }

  // 8 — Code status (~40%)
  {
    const s = contentSlide(pres, "Phase-2 Code — First-Review Checkpoint", "≈ 40% of the Phase-2 implementation, on top of the complete Phase-1 slice");
    const items = [
      ["certificates.py — lattice construction + bound evaluation", "IN PROGRESS", P.AMBER],
      ["redecision.py — certificate mode alongside witness mode", "IN PROGRESS", P.AMBER],
      ["Artifact v0.2 schema fields (optional, backward-compatible)", "DONE", P.GREEN],
      ["drift.py — drift detector", "STARTED", P.AMBER],
      ["flows.py · merkle.py · manifests.py", "PLANNED", P.MUTED],
      ["E4 dual-mode evaluation harness extension", "PLANNED", P.MUTED],
    ];
    let y = 1.7; const h = 0.72;
    items.forEach((it, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: i % 2 ? P.WHITE : P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText(it[0], { x: 1.0, y, w: 8.6, h, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, valign: "middle", margin: 0 });
      s.addText(it[1], { x: 9.8, y, w: 2.6, h, fontFace: "Calibri", fontSize: 11, bold: true, color: it[2], align: "right", valign: "middle", margin: 0 });
      y += h + 0.08;
    });
    s.addText([
      { text: "Base intact:  ", options: { bold: true, color: P.NAVY } },
      { text: "the full Phase-1 slice (10 tests) stays green throughout — Phase-2 lands as additive modules plus optional artifact fields.", options: { color: P.TEXT } },
    ], { x: 0.7, y: 6.6, w: 11.9, h: 0.5, fontFace: "Calibri", fontSize: 12.5, margin: 0 });
    caption(pres, s, "Next checkpoint (second review): items 1–2 measured, ~80% of Phase-2 code, intermediate E4 numbers.");
  }

  // 9 — References
  referencesSlide(pres);

  await pres.writeFile({ fileName: OUT });
  console.log("PHASE-2 FIRST REVIEW DECK BUILT ->", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
