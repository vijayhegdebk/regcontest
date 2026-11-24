// RegContest — Phase-2 ESA Deck (external-examiner edition) — pptxgenjs only.
// Same style system as the Phase-1 ESA deck (deck_style.js). Self-contained:
// recaps Phase-1 in one slide, then walks the ESA slide-13 Phase-2 mandate
// item by item with MEASURED results from regcontest-vertical-slice/
// (eval_results.json, eval_recourse_results.json — 2026-07-04 run).
// Run: node scripts/build_esa2_deck.js
const pptxgen = require("pptxgenjs");
const path = require("path");
const { PALETTE: P, initDeck, titleSlide, contentSlide, caption, accentCard, referencesSlide } = require("./deck_style");

const OUT = path.join(__dirname, "..", "presentations", "esa2", "RegContest_Phase2_ESA.pptx");

const bullets = (arr) => arr.map((t) => ({ text: (typeof t === "string" ? "•  " + t : t.text) + "\n", options: t.options || {} }));
const th = (t, align) => ({ text: t, options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, ...(align ? { align } : {}) } });

(async () => {
  const pres = initDeck(pptxgen, "RegContest — Phase-2 ESA");

  // 1 — Title -----------------------------------------------------------------
  titleSlide(pres, {
    kicker: "REGCONTEST · PHASE-2 · END-SEMESTER ASSESSMENT",
    title: "Contestability-by-Construction:\nEnlarging the Provable Region",
    subtitle: "Phase-2 delivers every code item the Phase-1 ESA scoped: a 4× larger re-decidable region, a recourse-drift guard, verifiable disclosure, and a second use case — all measured.",
    footer: "Vijay Hegde · SRN: PES2PGE24DS217 · Guide: Dr. Pulkit Dwedi · M.Tech Data Science · PES University + Great Learning · July 2026",
  });

  // 2 — Roadmap ----------------------------------------------------------------
  {
    const s = contentSlide(pres, "What You Will See in 20 Minutes", "Phase-1 in one slide, then the Phase-2 mandate — item by item, each one measured");
    const beats = [
      ["01", "Where Phase-1 left off", "a sound mechanism — with one honest gap: 73% of contestations escalated"],
      ["02", "The Phase-2 mandate", "the six items our own Phase-1 ESA scoped on its final slide"],
      ["03", "The core result", "box certificates enlarge the provable region: mixed-feature escalation 69–82% → 13–28% on real data, still zero unsound observed"],
      ["04", "Trust hardening", "drift guard (stale recourse never replayed) + Merkle selective disclosure"],
      ["05", "Generality", "a second use case (card limit) through the SAME pipeline, plus multi-agent provenance"],
      ["06", "It runs", "34 tests, four-dataset measurements, and a live interactive demo"],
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
    caption(pres, s, "Every quantitative figure in this deck is a real measurement on synthetic data (single-process eval) — never a production-performance claim.");
  }

  // 3 — Phase-1 recap ------------------------------------------------------------
  {
    const s = contentSlide(pres, "Where Phase-1 Left Off", "The mechanism, the theorem, the measurements — and the one honest gap");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.GREEN });
    s.addText("DELIVERED & MEASURED (Phase-1)", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Every decision co-emits a signed contestability artifact (counterfactuals · RBI §6-bound clauses · appeal path · causal tree)",
      "A separate runtime re-decides contestations from the artifact alone — no model call, provably sound inside a region R(A)",
      "Measured: 100% oracle agreement inside R(A) · 0 unsound auto-decisions · 100% §6 coverage · sub-ms re-decision",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addText("THE HONEST GAP WE STATED", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "69–82%", options: { bold: true, color: P.AMBER, fontSize: 34 } },
      { text: "  of random contestations escalated\n\n", options: { color: P.ICE, fontSize: 15 } },
      { text: "Dominance certificates only cover features carrying a declared monotone direction. A contestation touching any other feature is comparable to nothing, so it must escalate. On real credit data that is 49.6–69.8% of mixed-feature contestations. Safe, but narrow.", options: { color: P.ICE, fontSize: 13 } },
    ], { x: 7.05, y: 2.35, w: 5.4, h: 3.5, fontFace: "Georgia", margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "\"R(A) is a strict subset — escalation is non-trivial by design\" (Phase-1 ESA, slide 12). Enlarging R(A) soundly is Phase-2's core problem.");
  }

  // 4 — The Phase-2 mandate --------------------------------------------------------
  {
    const s = contentSlide(pres, "The Phase-2 Mandate", "The six items on the Phase-1 ESA's final slide — and where each stands now");
    const items = [
      ["1", "Enlarge the re-decidable region", "score-certificate lattice + two-sided bounds", "DONE — measured", P.GREEN],
      ["2", "Policy-relevance drift detector", "stale recourse must never be silently honoured", "DONE — tested", P.GREEN],
      ["3", "Multi-agent decision flows", "per-agent provenance inside the artifact", "DONE — scoped honestly", P.GREEN],
      ["4", "Cryptographic (ZKP) verifiability", "Merkle commitment + selective disclosure", "DONE — pre-ZKP step", P.GREEN],
      ["5", "Second use case", "card-limit change through the same pipeline", "DONE — measured", P.GREEN],
      ["6", "User study + bank integration", "E7 protocol pre-registered; no bank deployment", "PROTOCOL / OUT OF SCOPE", P.AMBER],
    ];
    const cols = 2, gap = 0.3, w = (11.9 - (cols - 1) * gap) / cols, h = 1.32; let y0 = 1.6;
    items.forEach((it, i) => {
      const col = i % cols, row = Math.floor(i / cols);
      const x = 0.7 + col * (w + gap); const y = y0 + row * (h + 0.18);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.1, h, fill: { color: it[4] }, line: { color: it[4] } });
      s.addText(it[0], { x: x + 0.18, y: y + 0.1, w: 0.55, h: 0.55, fontFace: "Georgia", fontSize: 20, bold: true, color: P.AMBER, margin: 0 });
      s.addText(it[1], { x: x + 0.75, y: y + 0.12, w: w - 3.0, h: 0.55, fontFace: "Georgia", fontSize: 13.5, bold: true, color: P.NAVY, margin: 0, lineSpacingMultiple: 1.0 });
      s.addText(it[2], { x: x + 0.75, y: y + 0.68, w: w - 1.0, h: 0.55, fontFace: "Calibri", fontSize: 11, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.1 });
      s.addText(it[3], { x: x + w - 2.3, y: y + 0.12, w: 2.15, h: 0.4, fontFace: "Calibri", fontSize: 9.5, bold: true, color: it[4], align: "right", margin: 0 });
    });
    caption(pres, s, "Full item → code → evidence traceability: RegContest-Phase2/PHASE2.md. Nothing on this slide is asserted without a test or a measurement behind it.");
  }

  // 5 — Score certificates (the idea) ------------------------------------------------
  {
    const s = contentSlide(pres, "The Core Idea — Score Certificates", "Turning every generation-time model call into a permanent, reusable bound");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 11.9, h: 1.3, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 0.12, h: 1.3, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("At artifact-generation time — when the model may be called — we score a small lattice of points and sign the results into the artifact. At contest time, monotonicity turns every certificate into a bound on the new score: no model, in either direction.", { x: 1.1, y: 1.65, w: 11.0, h: 1.3, fontFace: "Georgia", fontSize: 15, italic: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    const cards = [
      ["x′ dominates cert c", "score(x′) ≥ score(c)", "If the lower bound clears the approve cutoff → APPROVE, guaranteed."],
      ["cert c dominates x′", "score(x′) ≤ score(c)", "If the upper bound is under the review cutoff → REJECT, guaranteed."],
      ["Bounds pin the band", "review ≤ score(x′) < approve", "→ MANUAL-REVIEW, guaranteed. Adverse moves are now decidable too."],
      ["Bounds don't pin it", "interval spans a cutoff", "→ ESCALATE. Theorem 2 (escalation completeness) is untouched."],
    ];
    const cols = 4, gap = 0.2, w = (11.9 - (cols - 1) * gap) / cols, h = 2.75; let y = 3.2;
    cards.forEach((c, i) => {
      const x = 0.7 + i * (w + gap);
      const accent = i === 3 ? P.AMBER : P.GREEN;
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.12, fill: { color: accent }, line: { color: accent } });
      s.addText(c[0], { x: x + 0.2, y: y + 0.28, w: w - 0.4, h: 0.6, fontFace: "Georgia", fontSize: 13, bold: true, color: P.NAVY, margin: 0, lineSpacingMultiple: 1.05 });
      s.addText(c[1], { x: x + 0.2, y: y + 0.95, w: w - 0.4, h: 0.5, fontFace: "Consolas", fontSize: 11.5, bold: true, color: i === 3 ? P.AMBER : P.GREEN, margin: 0 });
      s.addText(c[2], { x: x + 0.2, y: y + 1.5, w: w - 0.4, h: 1.15, fontFace: "Calibri", fontSize: 11, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.15 });
    });
    caption(pres, s, "The lattice: base point · every counterfactual witness · graded points between them (~10–20 certificates). redecision.py still imports no model — soundness stays structural.");
  }

  // 6 — Region enlargement, measured ---------------------------------------------------
  {
    const s = contentSlide(pres, "Region Enlargement — Measured", "The same 654 random contestations, replayed through both runtimes (E4)");
    const rows = [
      [th("Construction"), th("German", "center"), th("HELOC", "center"), th("Taiwan", "center"), th("Unsound observed", "center")],
      [{ text: "Dominance certificates only", options: { bold: true, color: P.NAVY } },
       { text: "69.2%", options: { bold: true, color: P.RED, align: "center", fontSize: 15 } },
       { text: "75.3%", options: { bold: true, color: P.RED, align: "center", fontSize: 15 } },
       { text: "82.3%", options: { bold: true, color: P.RED, align: "center", fontSize: 15 } },
       { text: "0 ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "Band + box artifact", options: { bold: true, color: P.NAVY } },
       { text: "28.3%", options: { bold: true, color: P.GREEN, align: "center", fontSize: 15 } },
       { text: "12.7%", options: { bold: true, color: P.GREEN, align: "center", fontSize: 15 } },
       { text: "15.1%", options: { bold: true, color: P.GREEN, align: "center", fontSize: 15 } },
       { text: "0 ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [3.9, 1.9, 1.9, 2.1, 2.1], rowH: [0.5, 0.75, 0.75], fontFace: "Calibri", fontSize: 13, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.1, w: 11.9, h: 1.45, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 4.1, w: 0.12, h: 1.45, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText([
      { text: "The headline: ", options: { bold: true, color: P.AMBER } },
      { text: "mixed-feature escalation falls from 69–82% to 13–28% on three real credit datasets — box certificates drop the monotonicity requirement entirely — while no unsound automatic decision was observed in 309,600 tested evaluations. The region grew; the guarantee did not move.", options: { color: P.WHITE } },
    ], { x: 1.1, y: 4.1, w: 11.0, h: 1.45, fontFace: "Calibri", fontSize: 14.5, valign: "middle", margin: 0, lineSpacingMultiple: 1.25 });
    s.addText([
      { text: "Verified two ways:  ", options: { bold: true, color: P.NAVY } },
      { text: "(1) E4 replays every auto-decision against the full-pipeline oracle;  (2) 500 additional randomized multi-feature contestations, including adverse directions, assert redecide == oracle (tests/test_phase2.py).", options: { color: P.TEXT } },
    ], { x: 0.7, y: 5.75, w: 11.9, h: 0.7, fontFace: "Calibri", fontSize: 12.5, margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "Both modes ship in redecision.py; the Phase-1 mode is kept precisely so this comparison stays reproducible (eval_results.json · E4_region_enlargement).");
  }

  // 7 — Drift guard -----------------------------------------------------------------
  {
    const s = contentSlide(pres, "The Drift Guard", "\"Time can invalidate algorithmic recourse\" (Toni et al., FAccT 2025) — operationalised");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.RED });
    s.addText("THE FAILURE IT PREVENTS", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.RED, charSpacing: 2, margin: 0 });
    s.addText("An artifact is a promise: \"reduce your EMI to ₹X and you will be approved.\" If the bank tightens the FOIR cap, retrains the model, or simply waits long enough, that promise can silently rot. Replaying it would honour recourse the current policy no longer supports — the exact failure Toni et al. prove is common.", { x: 1.0, y: 2.35, w: 5.4, h: 2.0, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    s.addText(bullets([
      { text: "policy_bundle_drift — bundle version changed", options: { color: P.TEXT } },
      { text: "clause_threshold_drift — a bound threshold moved", options: { color: P.TEXT } },
      { text: "model_version_drift — scorer replaced since issuance", options: { color: P.TEXT } },
      { text: "counterfactual_expired — validity window passed", options: { color: P.TEXT } },
    ]), { x: 1.0, y: 4.45, w: 5.4, h: 1.5, fontFace: "Calibri", fontSize: 11.5, margin: 0, lineSpacingMultiple: 1.25 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: P.NAVY, accent: P.AMBER });
    s.addText("GRADED, NOT BINARY", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "valid", options: { bold: true, color: P.GREEN, fontSize: 16 } },
      { text: "  — replay freely\n", options: { color: P.ICE } },
      { text: "degraded", options: { bold: true, color: P.AMBER, fontSize: 16 } },
      { text: "  — e.g. counterfactuals expired: artifact still verifies, promises need re-checking\n", options: { color: P.ICE } },
      { text: "stale", options: { bold: true, color: P.RED, fontSize: 16 } },
      { text: "  — the re-decisioning runtime refuses to replay and escalates, with the findings attached\n\n", options: { color: P.ICE } },
      { text: "redecide(artifact, changes, current=deployment)\n", options: { color: P.WHITE, fontSize: 12 } },
      { text: "→ \"artifact is stale under current deployment: ['clause_threshold_drift']\"", options: { color: P.AMBER, fontSize: 12, italic: true } },
    ], { x: 7.05, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 13, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Tested: tightening the FOIR cap to 0.40 blocks replay of a counterfactual issued under 0.50; a 90-day jump degrades expired promises (tests/test_phase2.py §2).");
  }

  // 8 — Multi-agent flow ---------------------------------------------------------------
  {
    const s = contentSlide(pres, "Multi-Agent Decision Flows", "Per-agent provenance in the artifact — scoped honestly");
    const agents = [
      ["agent_intake", "application intake & feature derivation", "consumes raw features · produces FOIR"],
      ["agent_policy", "policy evaluation", "consumes metric inputs · produces bound clauses"],
      ["agent_scoring", "monotone model scoring", "consumes features · produces score + contributions"],
      ["agent_adjudication", "decision rule g", "consumes score + clauses · produces the decision"],
    ];
    const n = agents.length, gap = 0.25, w = (11.9 - (n - 1) * gap) / n, h = 2.1; let y = 1.75;
    agents.forEach((a, i) => {
      const x = 0.7 + i * (w + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.NAVY }, line: { color: P.NAVY } });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.12, fill: { color: P.AMBER }, line: { color: P.AMBER } });
      s.addText(a[0], { x: x + 0.15, y: y + 0.25, w: w - 0.3, h: 0.4, fontFace: "Consolas", fontSize: 12, bold: true, color: P.AMBER, margin: 0 });
      s.addText(a[1], { x: x + 0.15, y: y + 0.7, w: w - 0.3, h: 0.6, fontFace: "Georgia", fontSize: 12, bold: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.05 });
      s.addText(a[2], { x: x + 0.15, y: y + 1.35, w: w - 0.3, h: 0.65, fontFace: "Calibri", fontSize: 10.5, color: P.ICE, margin: 0, lineSpacingMultiple: 1.1 });
    });
    s.addText([
      { text: "What the artifact gains:  ", options: { bold: true, color: P.NAVY } },
      { text: "an agent_trace — who consumed which inputs and produced which outputs, with a trace-completeness check (every feature the decision depends on must be consumed by some agent — the multi-agent analogue of derivation completeness).", options: { color: P.TEXT } },
    ], { x: 0.7, y: 4.15, w: 11.9, h: 0.85, fontFace: "Calibri", fontSize: 13, margin: 0, lineSpacingMultiple: 1.25 });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.1, w: 11.9, h: 1.0, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.1, w: 0.12, h: 1.0, fill: { color: P.GREEN }, line: { color: P.GREEN } });
    s.addText([
      { text: "Honest scoping.  ", options: { bold: true, color: P.NAVY } },
      { text: "Each step is deterministic and the flow's outcome is asserted bit-identical to the single-call pipeline. This demonstrates the provenance abstraction agentic decisioning needs — it is not a claim of autonomous agents.", options: { color: P.TEXT } },
    ], { x: 1.1, y: 5.1, w: 11.0, h: 1.0, fontFace: "Calibri", fontSize: 12.5, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "regcontest/flows.py · artifact field agent_trace · tests assert outcome-identity and trace completeness.");
  }

  // 9 — Cryptographic verifiability ----------------------------------------------------
  {
    const s = contentSlide(pres, "Cryptographic Verifiability", "Prove one field of the artifact to a third party — without revealing the rest");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.NAVY });
    s.addText("HOW IT WORKS", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Every artifact field becomes a leaf in a Merkle tree; the root is signed alongside the artifact (Ed25519)",
      "Disclosure = one field + its inclusion proof + the signed root",
      "A verifier (ombudsman, auditor, court) checks the proof against the root — the other fields stay private",
      "Endpoint: GET /v1/artifacts/{id}/disclose/{field}",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    s.addShape(pres.shapes.RECTANGLE, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addText("TESTED BOTH WAYS", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText([
      { text: "✓  ", options: { bold: true, color: P.GREEN, fontSize: 16 } },
      { text: "Round-trip verifies for every artifact field\n", options: { color: P.ICE } },
      { text: "✗  ", options: { bold: true, color: P.RED, fontSize: 16 } },
      { text: "Forging the disclosed value (\"rejected\" → \"approved\") fails verification\n\n", options: { color: P.ICE } },
      { text: "Honest label: ", options: { bold: true, color: P.AMBER } },
      { text: "this is the pre-ZKP step the Phase-1 plan called \"ZKP-amenable\" — commitment + selective disclosure. Zero-knowledge predicates (\"score ≥ cutoff\" without revealing the score) remain future work, stated as such.", options: { color: P.ICE } },
    ], { x: 7.05, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12.5, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "regcontest/merkle.py · SHA-256 leaves over canonical JSON · signed root in the artifact (v0.2) · tests/test_phase2.py §4.");
  }

  // 10 — Second use case ----------------------------------------------------------------
  {
    const s = contentSlide(pres, "Second Use Case — Same Pipeline", "Generality by manifest, not by copy-paste");
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 11.9, h: 1.15, fill: { color: P.NAVY }, line: { color: P.NAVY } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.65, w: 0.12, h: 1.15, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("Everything use-case-specific now lives in one declarative manifest: features, monotone directions, metrics, hard clauses, cutoffs, evidence catalog. The pipeline — decision, gates, artifact, re-decision — is untouched code, shared by both products.", { x: 1.1, y: 1.65, w: 11.0, h: 1.15, fontFace: "Georgia", fontSize: 14.5, italic: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    const rows = [
      [th(""), th("Personal loan (Phase-1)"), th("Card-limit change (Phase-2)")],
      [{ text: "Hard clause", options: { bold: true, color: P.NAVY } },
       { text: "FOIR ≤ 0.50  (RBI DL §6-derived)", options: { color: P.TEXT } },
       { text: "requested limit ≤ 3.0 × monthly income", options: { color: P.TEXT } }],
      [{ text: "Monotone features", options: { bold: true, color: P.NAVY } },
       { text: "income↑ · EMIs↓ · CIBIL↑ · tenure↑", options: { color: P.TEXT } },
       { text: "income↑ · requested limit↓ · utilization↓ · CIBIL↑ · account age↑", options: { color: P.TEXT } }],
      [{ text: "Demo case", options: { bold: true, color: P.NAVY } },
       { text: "FOIR 0.61 → REJECT → contest → APPROVE (no model)", options: { color: P.TEXT } },
       { text: "₹2.4L limit on ₹50k income (4.8×) → REJECT → reduce to ₹1.08L → APPROVE (no model)", options: { color: P.TEXT } }],
      [{ text: "Soundness check", options: { bold: true, color: P.NAVY } },
       { text: "654 random contestations · 0 unsound", options: { color: P.GREEN, bold: true } },
       { text: "300 randomized oracle checks · 0 unsound", options: { color: P.GREEN, bold: true } }],
    ];
    s.addTable(rows, { x: 0.7, y: 3.05, w: 11.9, colW: [2.5, 4.4, 5.0], rowH: [0.45, 0.62, 0.72, 0.85, 0.62], fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    caption(pres, s, "regcontest/manifests.py · a manifest registry keys artifacts to their manifest version, so the runtime re-evaluates any product's metrics analytically.");
  }

  // 11 — Results (measured) ---------------------------------------------------------------
  {
    const s = contentSlide(pres, "Results — Refreshed Measurements", "Full run of 2026-07-04 · synthetic data · single-process eval · reproducible from a fresh clone");
    const rows = [
      [th("Experiment"), th("What it asks"), th("Target", "center"), th("Measured", "center")],
      [{ text: "E1  Overhead", options: { bold: true, color: P.NAVY } }, { text: "Artifact + certificates cost over inference (p95)", options: { color: P.TEXT } }, { text: "< 100 ms", options: { color: P.MUTED, align: "center" } }, { text: "87.4 ms ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E1b  Per-stage", options: { bold: true, color: P.NAVY } }, { text: "Where the time goes", options: { color: P.TEXT } }, { text: "—", options: { color: P.MUTED, align: "center" } }, { text: "CF search ~54 ms · certificates 7.9 ms · sign 0.2 ms (p50)", options: { color: P.TEXT, align: "center", fontSize: 10.5 } }],
      [{ text: "E2  Re-decision vs re-run", options: { bold: true, color: P.NAVY } }, { text: "Contest served from the artifact alone", options: { color: P.TEXT } }, { text: "no model", options: { color: P.MUTED, align: "center" } }, { text: "0.83 ms p50 · model_invoked = false ✓", options: { bold: true, color: P.GREEN, align: "center", fontSize: 11 } }],
      [{ text: "E3  Soundness (inside)", options: { bold: true, color: P.NAVY } }, { text: "Agreement with the full-pipeline oracle", options: { color: P.TEXT } }, { text: "100%", options: { color: P.MUTED, align: "center" } }, { text: "0 unsound / 309,600 ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "E4  Safety + region", options: { bold: true, color: P.NAVY } }, { text: "Unsound auto-decisions · escalation rate", options: { color: P.TEXT } }, { text: "0 · lower", options: { color: P.MUTED, align: "center" } }, { text: "0 unsound · 69–82% → 13–28% ✓", options: { bold: true, color: P.GREEN, align: "center", fontSize: 11 } }],
      [{ text: "E5  Compliance", options: { bold: true, color: P.NAVY } }, { text: "RBI §6 clause coverage per artifact", options: { color: P.TEXT } }, { text: "100%", options: { color: P.MUTED, align: "center" } }, { text: "100%  (361/361) ✓", options: { bold: true, color: P.GREEN, align: "center" } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.65, w: 11.9, colW: [2.9, 4.3, 1.7, 3.0], rowH: [0.5, 0.58, 0.58, 0.58, 0.58, 0.58, 0.58], fontFace: "Calibri", fontSize: 12, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText([
      { text: "Two honest notes:  ", options: { bold: true, color: P.NAVY } },
      { text: "E1 rose from Phase-1's 79.8 ms because certificate generation was added — still under target, and it is the price that buys the 4× region. E2's raw speed-up over a re-run is modest (this slice's model is fast); the claim that matters is that re-decision needs ", options: { color: P.TEXT } },
      { text: "no model access at all", options: { bold: true, color: P.TEXT } },
      { text: ".", options: { color: P.TEXT } },
    ], { x: 0.7, y: 5.85, w: 11.9, h: 0.85, fontFace: "Calibri", fontSize: 12, margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "34/34 tests pass. Reproduce: make eval · make test → results.json.");
  }

  // 12 — Recourse quality (E6) --------------------------------------------------------------
  {
    const s = contentSlide(pres, "Recourse Quality — E6", "Artifact counterfactuals vs the adverse-action notice a rejected applicant gets today");
    const rows = [
      [th("Mechanical criterion"), th("Post-hoc reason codes (baseline)", "center"), th("RegContest artifact recourse", "center")],
      [{ text: "Names a concrete numeric target", options: { color: P.TEXT } }, { text: "0%", options: { bold: true, color: P.RED, align: "center" } }, { text: "100%", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "Acting on it provably flips the decision (oracle-verified)", options: { color: P.TEXT } }, { text: "0%", options: { bold: true, color: P.RED, align: "center" } }, { text: "100%", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "Concerns a feature the customer can act on", options: { color: P.TEXT } }, { text: "71.5%", options: { color: P.TEXT, align: "center" } }, { text: "100%", options: { bold: true, color: P.GREEN, align: "center" } }],
      [{ text: "Maps to a concrete evidence type + SLA", options: { color: P.TEXT } }, { text: "0%", options: { bold: true, color: P.RED, align: "center" } }, { text: "100%", options: { bold: true, color: P.GREEN, align: "center" } }],
    ];
    s.addTable(rows, { x: 0.7, y: 1.7, w: 11.9, colW: [6.1, 2.9, 2.9], rowH: [0.5, 0.62, 0.72, 0.62, 0.62], fontFace: "Calibri", fontSize: 12.5, border: { pt: 0.5, color: P.LINE }, valign: "middle" });
    s.addText("431 recourse items across 216 rejected artifacts vs 432 baseline reason-code items (top-2 model contributions — what notices carry today). Mean sparsity 1.0 change per recourse in both arms.", { x: 0.7, y: 4.85, w: 11.9, h: 0.55, fontFace: "Calibri", fontSize: 12, color: P.MUTED, margin: 0, lineSpacingMultiple: 1.2 });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.45, w: 11.9, h: 1.0, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 5.45, w: 0.12, h: 1.0, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText([
      { text: "The human half (E7):  ", options: { bold: true, color: P.NAVY } },
      { text: "a within-subject, blinded expert-panel study is pre-registered (design, instrument, analysis, success criterion) but not yet run — no human data is claimed. Protocol: RegContest-Phase2/e7_user_study_protocol.md.", options: { color: P.TEXT } },
    ], { x: 1.1, y: 5.45, w: 11.0, h: 1.0, fontFace: "Calibri", fontSize: 12.5, valign: "middle", margin: 0, lineSpacingMultiple: 1.2 });
    caption(pres, s, "Every criterion is computed, not judged: the flip test replays each recourse through the full-pipeline oracle. Reproduce: make eval-recourse.");
  }

  // 13 — Demonstration ------------------------------------------------------------------------
  {
    const s = contentSlide(pres, "Demonstration", "Live · the interactive walkthrough (RegContest_ESA2_Demo.html) or scripts/demo.py");
    const steps = [
      ["1", "REJECT + artifact v0.2", "FOIR 0.61 breaches the cap; artifact now carries score certificates, cutoffs and a signed Merkle root."],
      ["2", "Contest inside the region → APPROVE", "EMI reduced below the witness — re-decided from the artifact, no model, ~1 ms."],
      ["3", "Adverse change → sound auto-REJECT", "NEW: EMI raised — certificate upper bound stays under the review cutoff, so rejection is provable. Phase-1 escalated this."],
      ["4", "Stale policy → drift ESCALATE", "NEW: FOIR cap tightened to 0.40 after issuance — the runtime refuses to replay the old promise."],
      ["5", "Selective disclosure → verify / forge", "NEW: one field + Merkle proof verifies; a forged value fails."],
      ["6", "Card-limit case → same pipeline", "NEW: 4.8× limit request rejected; counterfactual contest approved — no model."],
    ];
    let y = 1.7; const h = 0.78;
    steps.forEach((st, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y, w: 11.9, h, fill: { color: i % 2 ? P.WHITE : P.CARD }, line: { color: P.LINE, width: 1 } });
      s.addText(st[0] + ".", { x: 0.95, y, w: 0.6, h, fontFace: "Georgia", fontSize: 17, bold: true, color: P.AMBER, valign: "middle", margin: 0 });
      s.addText(st[1], { x: 1.65, y, w: 4.7, h, fontFace: "Georgia", fontSize: 13, bold: true, color: P.NAVY, valign: "middle", margin: 0, lineSpacingMultiple: 1.05 });
      s.addText(st[2], { x: 6.45, y, w: 6.0, h, fontFace: "Calibri", fontSize: 11.5, color: P.TEXT, valign: "middle", margin: 0, lineSpacingMultiple: 1.1 });
      y += h + 0.1;
    });
    caption(pres, s, "The line to watch, on every re-decision: model_invoked = false. The demo also shows the multi-agent trace and both runtimes side by side.");
  }

  // 14 — Limitations & future work ----------------------------------------------------------------
  {
    const s = contentSlide(pres, "Limitations & Future Work", "Stated openly — what Phase-2 did not do, and what remains");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.RED });
    s.addText("STILL TRUE AFTER PHASE-2", { x: 1.0, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.RED, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "13–28% of mixed-feature contestations still escalate — nonzero by design; certificates cannot pin every band",
      "Soundness remains conditional on monotonicity (grid-verified, not symbolic)",
      "Synthetic data (fidelity measured and disclosed); no real-bank deployment",
      "Disclosure is commitment-based, not zero-knowledge — ZK predicates are future work",
      "Load test (100 users / 30 min) scripted but not yet executed — all figures are single-process",
    ]), { x: 1.0, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.35, fill: P.CARD, accent: P.GREEN });
    s.addText("NEXT (BEYOND THE M.TECH)", { x: 7.05, y: 1.9, w: 5.4, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.GREEN, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Run the pre-registered E7 expert-panel study",
      "Zero-knowledge predicates over the Merkle commitment",
      "Certificate-lattice design as a tunable knob: more generation-time model calls ⇄ smaller escalation rate",
      "Full-platform build: OPA/Rego, DiCE, MLflow, WORM store",
      "Journal version: Phase-1 mechanism + Phase-2 region-enlargement theorem extension",
    ]), { x: 7.05, y: 2.35, w: 5.4, h: 3.6, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "The claims audit discipline continues: nothing in this deck is presented as done without a test, a measurement, or an explicit \"not yet\".");
  }

  // 15 — Conclusion (dark) ------------------------------------------------------------------------
  {
    const s = pres.addSlide(); s.background = { color: P.NAVY_DEEP };
    s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: P.AMBER }, line: { color: P.AMBER } });
    s.addText("CONCLUSION", { x: 1.1, y: 0.55, w: 11, h: 0.5, fontFace: "Calibri", fontSize: 14, bold: true, color: P.AMBER, charSpacing: 6, margin: 0 });
    s.addText("Phase-1 proved the mechanism.\nPhase-2 made it wide, durable, and portable.", { x: 0.7, y: 1.9, w: 12, h: 1.8, fontFace: "Georgia", fontSize: 34, bold: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.12 });
    s.addText("The provable region now answers 4× more contestations at the same zero-unsound guarantee; recourse that time invalidates is caught, not replayed; any field of the artifact can be proven to a third party without revealing the rest; and a second banking product runs through the identical pipeline by swapping one manifest.", { x: 0.7, y: 3.95, w: 12, h: 1.6, fontFace: "Calibri", fontSize: 15.5, color: P.ICE, italic: true, margin: 0, lineSpacingMultiple: 1.3 });
    const takeaways = ["Mixed-feature escalation 69–82% → 13–28%", "0 unsound observed / 309,600 evaluations", "Four datasets · Lean-checked · 34 tests"];
    const w = 3.9, gap = 0.15, y = 5.7;
    takeaways.forEach((a, i) => {
      const x = 0.7 + i * (w + gap);
      s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.9, fill: { color: P.NAVY }, line: { color: P.AMBER, width: 1 } });
      s.addText(a, { x: x + 0.25, y, w: w - 0.5, h: 0.9, fontFace: "Calibri", fontSize: 12.5, bold: true, color: P.WHITE, valign: "middle", margin: 0, lineSpacingMultiple: 1.1 });
    });
    s.addShape(pres.shapes.LINE, { x: 0.7, y: 6.85, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
    s.addText("Thank you  ·  Questions welcome", { x: 0.7, y: 6.95, w: 8, h: 0.35, fontFace: "Calibri", fontSize: 12, color: P.ICE, margin: 0 });
  }

  // 16 — References --------------------------------------------------------------------------------
  referencesSlide(pres);

  await pres.writeFile({ fileName: OUT });
  console.log("ESA-2 DECK BUILT ->", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
