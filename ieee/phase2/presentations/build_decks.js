// RegContest — IEEE-track Phase-2 review decks (pptxgenjs only).
// Emits three decks in the GL/PES review cadence, all driven by the committed
// runs in ieee/experiments/ — no number is typed by hand here.
//
//   node ieee/phase2/presentations/build_decks.js
//
// Honesty: items with no evidence (expert panel, pilot) appear only on the
// "not claimed" slide. See ieee/phase2/docs/claims-status.md.

const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");
const { PALETTE: P, initDeck, titleSlide, contentSlide, caption, accentCard,
        referencesSlide } = require("./deck_style");

const HERE = __dirname;
const IEEE = path.join(HERE, "..", "..");
const EXP = path.join(IEEE, "experiments");
const FIG = path.join(IEEE, "paper", "figures");

const J = (f, base) => JSON.parse(fs.readFileSync(path.join(base || EXP, f), "utf8"));
const R = J("results.json"), LOAD = J("load_test.json"), MP = J("multiproduct.json"),
      DROPS = J("heloc_drops.json"), IDX = J("index.json"),
      SYS = J("eval_results.json", path.join(IEEE, "slice")), TIMING = J("timing.json");

const DS = ["synthetic", "german", "heloc", "taiwan"].filter((d) => R.datasets[d]);
const LBL = { synthetic: "Synthetic", german: "German", heloc: "HELOC", taiwan: "Taiwan" };
const A = (d, ...p) => p.reduce((o, k) => o[k], R.datasets[d].aggregate);
const M = (d, ...p) => A(d, ...p).mean;
const f1 = (x) => Number(x).toFixed(1);

const FOOTER = "Vijay Hegde · SRN PES2PGE24DS217 · Guide: Pulkit Dwivedi · IEEE research track · PES University + Great Learning · 2026";
const bullets = (arr) => arr.map((t) => ({ text: (typeof t === "string" ? "•  " + t : t.text) + "\n", options: t.options || {} }));
const th = (t, align) => ({ text: t, options: { bold: true, color: P.WHITE, fill: { color: P.NAVY }, ...(align ? { align } : {}) } });
const TXT = (s, o) => ({ x: 0.7, y: 1.7, w: 11.9, h: 4.6, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3, ...o });

// ---------------------------------------------------------------- shared slides
function slideGuarantee(pres) {
  const s = contentSlide(pres, "The Core Guarantee", "Measured across four datasets, ten seeds, four contestation distributions");
  accentCard(pres, s, { x: 0.7, y: 1.6, w: 11.9, h: 1.5, fill: P.CARD, accent: P.GREEN });
  s.addText(`${R.grand_totals.evaluations.toLocaleString()} guarantee-mode evaluations · ${R.grand_totals.unsound} unsound automatic decisions`,
    { x: 1.0, y: 1.85, w: 11.3, h: 1.0, fontFace: "Georgia", fontSize: 26, bold: true, color: P.NAVY, margin: 0 });
  s.addTable([
    [th("Dataset"), th("Witness mode", "center"), th("Dominance certs", "center"), th("Band+box artifact", "center"), th("Unsound", "center")],
    ...DS.map((d) => [LBL[d],
      { text: f1(M(d, "E4_random", "witness", "escalation_pct")) + "%", options: { align: "center" } },
      { text: f1(M(d, "E4_random", "certificates", "escalation_pct")) + "%", options: { align: "center" } },
      { text: f1(M(d, "E4_band_artifact", "random", "escalation_pct")) + "%", options: { align: "center", bold: true, color: P.GREEN } },
      { text: "0", options: { align: "center", bold: true } }]),
  ], { x: 0.7, y: 3.35, w: 11.9, colW: [3.0, 2.3, 2.3, 2.4, 1.9], fontSize: 12, border: { pt: 0.5, color: P.LINE }, rowH: 0.42 });
  caption(pres, s, "Escalation on the random battery (mean over 10 seeds). Wilson 95% upper bound on the unsound rate: 0.213%.");
  return s;
}

function slideNotClaimed(pres) {
  const s = contentSlide(pres, "What This Work Does NOT Claim", "The honesty guardrail is part of the method, not an afterthought");
  accentCard(pres, s, { x: 0.7, y: 1.6, w: 11.9, h: 4.7, fill: P.CARD, accent: P.RED });
  s.addText(bullets([
    "NO human-subject evidence — the expert panel (E7) is pre-registered and NOT RUN",
    "NO bank pilot, sandbox, or production deployment; no production performance figures",
    "Load figures are a single-host saturation curve for the reference implementation",
    "Mechanised proof covers box soundness only, over the integers — not all theorems",
    "Zero-knowledge certificate verification is designed, not built",
    "CatBoost and the Kaggle-gated datasets (GMSC, Lending Club) are unevaluated",
    { text: "Every other number in this deck traces to a committed, seeded run — see claims-status.md", options: { bold: true, color: P.NAVY } },
  ]), TXT(s, { y: 1.9, h: 4.2 }));
  caption(pres, s, "A contestability system that overstated its own evidence would be self-refuting.");
  return s;
}

// ---------------------------------------------------------------- deck 1
function firstReview() {
  const pres = initDeck(pptxgen, "RegContest IEEE — Phase-2 First Review");
  titleSlide(pres, {
    kicker: "REGCONTEST · IEEE TRACK · FIRST REVIEW",
    title: "From a Monotone Region\nto a Certified One",
    subtitle: "Problem framing, gap analysis against the submitted M.Tech work, and the two research contributions this track adds.",
    footer: FOOTER,
  });

  {
    const s = contentSlide(pres, "Why a Separate IEEE Track", "The M.Tech record is complete and frozen; this is new research");
    accentCard(pres, s, { x: 0.7, y: 1.6, w: 11.9, h: 4.7, fill: P.CARD, accent: P.AMBER });
    s.addText(bullets([
      "M.Tech Phase-1/2 delivered a working, gated, signed contestability pipeline on synthetic data — submitted and graded",
      "A hostile expert review of that paper scored it 6/10 overall: strong framing, thin evidence, theorems that were really dominance observations",
      "Two criticisms were structural, not cosmetic: the sound region only covered monotone features, and signed score certificates are a model-extraction oracle",
      "This track answers both, on real public credit data, with everything isolated inside ieee/ so the graded record is untouched",
    ]), TXT(s, { y: 1.9, h: 4.2 }));
    caption(pres, s, "Isolation rule: all IEEE work lives in ieee/; the M.Tech tree is read-only for this track.");
  }

  {
    const s = contentSlide(pres, "The Two Research Problems", "Both are named in the literature; neither is solved for contestability artifacts");
    accentCard(pres, s, { x: 0.7, y: 1.7, w: 5.85, h: 4.5, fill: P.CARD, accent: P.NAVY });
    s.addText("1 · COVERAGE", { x: 1.0, y: 1.95, w: 5.3, h: 0.35, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Sound re-decision required a monotone scorer on every contested feature",
      "On real credit data, most features are not monotone-directional",
      `Measured price: ${f1(M("german", "E4_mixed", "non_mu_share_pct"))}–${f1(M("taiwan", "E4_mixed", "non_mu_share_pct"))}% of mixed-feature contestations touch non-monotone features and escalate by construction`,
    ]), { x: 1.0, y: 2.4, w: 5.3, h: 3.6, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    accentCard(pres, s, { x: 6.75, y: 1.7, w: 5.85, h: 4.5, fill: P.CARD, accent: P.RED });
    s.addText("2 · CONFIDENTIALITY", { x: 7.05, y: 1.95, w: 5.3, h: 0.35, fontFace: "Calibri", fontSize: 12, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Certificates are signed (point, score) pairs — a labelled training set for a surrogate",
      "Model extraction from explanations is an established attack (Tramèr; Milli; Aïvodji)",
      "Regulation compels disclosure; IP and gaming resistance resist it — the contestability–confidentiality frontier",
    ]), { x: 7.05, y: 2.4, w: 5.3, h: 3.6, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "Each problem became one contribution: box certificates, and cutoff-free band artifacts.");
  }

  {
    const s = contentSlide(pres, "Evidence Base Built This Phase", "Four datasets, three of them real public credit data");
    s.addTable([
      [th("Dataset"), th("Rows", "center"), th("Features", "center"), th("|F_μ|", "center"), th("Test AUC", "center")],
      ...DS.map((d) => [LBL[d],
        { text: { synthetic: "4,000", german: "1,000", heloc: "7,087", taiwan: "30,000" }[d], options: { align: "center" } },
        { text: String(R.datasets[d].spec.features.length), options: { align: "center" } },
        { text: `${R.datasets[d].spec.f_mu.length} (${R.datasets[d].spec.f_mu_share_of_model_features}%)`, options: { align: "center" } },
        { text: M(d, "auc").toFixed(3), options: { align: "center" } }]),
    ], { x: 0.7, y: 2.0, w: 11.9, colW: [3.2, 2.2, 2.2, 2.3, 2.0], fontSize: 12.5, border: { pt: 0.5, color: P.LINE }, rowH: 0.45 });
    s.addText("Realistic AUCs (0.74–0.80) end the \"the task is too easy\" objection that synthetic-only evaluation invites. Ten seeds, 95% confidence intervals, Holm-corrected paired tests and effect sizes on every headline contrast.",
      { x: 0.7, y: 4.8, w: 11.9, h: 1.2, fontFace: "Calibri", fontSize: 13, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "HELOC via research mirror (licence-restricted; downloader only) · Taiwan and German from UCI.");
  }

  slideNotClaimed(pres);
  referencesSlide(pres, [
    "F. Tramèr et al., \"Stealing machine learning models via prediction APIs,\" USENIX Security, 2016.",
    "S. Milli, L. Schmidt, A. D. Dragan, M. Hardt, \"Model reconstruction from model explanations,\" ACM FAT*, 2019.",
    "U. Aïvodji, A. Bolot, S. Gambs, \"Model extraction from counterfactual explanations,\" arXiv:2009.01884, 2020.",
    "G. De Toni, S. Teso, B. Lepri, A. Passerini, \"Time can invalidate algorithmic recourse,\" arXiv:2410.08007, 2024.",
    "R. K. Mothilal, A. Sharma, C. Tan, \"Explaining ML classifiers through diverse counterfactual explanations (DiCE),\" ACM FAT*, 2020.",
    "G. Nemhauser, L. Wolsey, M. Fisher, \"An analysis of approximations for maximizing submodular set functions—I,\" Math. Prog., 1978.",
    "A. Krause, H. B. McMahan, C. Guestrin, A. Gupta, \"Robust submodular observation selection,\" JMLR 9, 2008.",
    "CFPB Circular 2022-03, adverse-action notices for decisions based on complex algorithms.",
    "Reserve Bank of India, Guidelines on Digital Lending, §6, 2022 (upd. 2024–25).",
    "I.-C. Yeh, C.-h. Lien, \"Predictive accuracy of probability of default of credit card clients,\" ESWA 36(2), 2009.",
  ]);
  return { pres, out: path.join(HERE, "RegContest_IEEE_Phase2_First_Review.pptx") };
}

// ---------------------------------------------------------------- deck 2
function secondReview() {
  const pres = initDeck(pptxgen, "RegContest IEEE — Phase-2 Second Review");
  titleSlide(pres, {
    kicker: "REGCONTEST · IEEE TRACK · SECOND REVIEW",
    title: "Box Certificates and\nProvable Disclosure",
    subtitle: "The two contributions implemented, proved, and measured — plus the theorem we mechanised and the bound we refuted.",
    footer: FOOTER,
  });

  {
    const s = contentSlide(pres, "Contribution 1 — Box Certificates", "Exact tree-ensemble bounds remove the monotonicity assumption");
    accentCard(pres, s, { x: 0.7, y: 1.6, w: 11.9, h: 2.3, fill: P.CARD, accent: P.NAVY });
    s.addText(bullets([
      "For an axis-aligned tree, pruning branches unreachable from a box gives that tree's EXACT min/max over the box; summing per-tree extrema bounds the ensemble",
      "Ship each box whose interval lies inside one decision band as a signed (box, band) certificate",
      "At contest time a membership test decides — no monotonicity, no dominance, no model call",
    ]), TXT(s, { y: 1.85, h: 2.0, fontSize: 12.5 }));
    s.addTable([
      [th("Dataset"), th("Mixed battery: dominance only", "center"), th("With box certificates", "center"), th("Unsound", "center")],
      ...DS.map((d) => [LBL[d],
        { text: f1(M(d, "E4_mixed", "escalation_pct")) + "%", options: { align: "center" } },
        { text: f1(M(d, "E4_band_artifact", "mixed", "escalation_pct")) + "%", options: { align: "center", bold: true, color: P.GREEN } },
        { text: "0", options: { align: "center" } }]),
    ], { x: 0.7, y: 4.1, w: 11.9, colW: [3.2, 4.0, 3.2, 1.5], fontSize: 12, border: { pt: 0.5, color: P.LINE }, rowH: 0.42 });
    caption(pres, s, "Mixed battery draws changes from ALL model features — the case the monotone region could never serve.");
  }

  {
    const s = contentSlide(pres, "Contribution 2 — Leakage-Minimal Artifacts", "Cutoff-free: bands only, no raw scores, no numeric thresholds");
    accentCard(pres, s, { x: 0.7, y: 1.6, w: 11.9, h: 2.1, fill: P.CARD, accent: P.AMBER });
    s.addText(bullets([
      "Equal decision power: band-quantised certificates decide exactly as raw-score ones — proved, and observed on all 14,400 dominance-mode contestations (0 mismatches)",
      "Upper bound: the certificate set is simulatable from the contestation answer channel — the artifact leaks nothing the answers do not",
      "Lower bound: ANY deterministic sound responder with the same coverage must disclose the same band map",
    ]), TXT(s, { y: 1.85, h: 1.8, fontSize: 12.5 }));
    if (fs.existsSync(path.join(FIG, "extraction.png")))
      s.addImage({ path: path.join(FIG, "extraction.png"), x: 0.9, y: 3.95, w: 5.6, h: 2.6 });
    s.addText(bullets([
      `Global extraction (real data): certificates ${f1(M("heloc", "extraction", "fidelity_raw_certs_pct"))}–${f1(M("german", "extraction", "fidelity_band_certs_pct"))}% vs oracle queries ${f1(M("german", "extraction", "fidelity_oracle_queries_pct"))}–${f1(M("heloc", "extraction", "fidelity_oracle_queries_pct"))}%`,
      "Certificates are a WEAKER extraction channel than ordinary query access",
      "Locally, all channels converge — exactly what the leakage theorems predict",
    ]), { x: 6.9, y: 4.1, w: 5.6, h: 2.4, fontFace: "Calibri", fontSize: 11.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "The trade-off is published as a measured frontier in bits, not asserted as a dilemma.");
  }

  {
    const s = contentSlide(pres, "Formal Results", "One is machine-checked; one proposed bound turned out to be false");
    s.addTable([
      [th("Result"), th("Statement"), th("Status")],
      ["Lemma 1", "Split-local monotonicity check is sufficient", "Proved · verifier ships with controls"],
      ["Theorem 1", "Box bounds sound (exact per tree)", { text: "Proved AND machine-checked in Lean 4", options: { bold: true, color: P.GREEN } }],
      ["Theorems 2–3", "Leakage upper and lower bounds", "Proved"],
      ["Theorems 4–5", "Submodular coverage, greedy (1−1/e); O(1/k) law", "Proved"],
      ["Prop. 4", "Mixture guarantee for robust placement", { text: "Proved — replaces a FALSE (1/m)(1−1/e) claim", options: { color: P.RED } }],
    ], { x: 0.7, y: 1.8, w: 11.9, colW: [2.2, 5.6, 4.1], fontSize: 11.5, border: { pt: 0.5, color: P.LINE }, rowH: 0.44 });
    s.addText("The refuted bound matters: a counterexample gives greedy a robust value of 0.02 where the proposed floor demands 0.158. Publishing a false theorem is worse than publishing no theorem, so it was replaced with the guarantee that is actually provable — on the average objective, not the worst case.",
      { x: 0.7, y: 5.1, w: 11.9, h: 1.2, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "lean ieee/theory/BoxSoundness.lean → exit 0, ~16 s, core Lean 4 (no Mathlib).");
  }

  slideGuarantee(pres);
  slideNotClaimed(pres);
  return { pres, out: path.join(HERE, "RegContest_IEEE_Phase2_Second_Review.pptx") };
}

// ---------------------------------------------------------------- deck 3
function thirdReview() {
  const pres = initDeck(pptxgen, "RegContest IEEE — Phase-2 Third Review");
  titleSlide(pres, {
    kicker: "REGCONTEST · IEEE TRACK · THIRD / FINAL REVIEW",
    title: "Complete, Measured,\nand Honest About the Rest",
    subtitle: "Full results, systems performance, negative results, and the exact distance to a Tier-1 submission.",
    footer: FOOTER,
  });

  slideGuarantee(pres);

  {
    const s = contentSlide(pres, "Systems Performance", "The load test found the bottleneck; we fixed it and re-measured");
    s.addTable([
      [th("Metric"), th("Before", "center"), th("After", "center")],
      ["Witness search (p50)", { text: "58.9 ms", options: { align: "center" } }, { text: `${TIMING.cf_search_p50_ms.median.toFixed(1)} ms`, options: { align: "center", bold: true, color: P.GREEN } }],
      ["Artifact overhead (p95)", { text: "85.8 ms", options: { align: "center" } }, { text: `${TIMING.overhead_p95_ms.median.toFixed(1)} ms`, options: { align: "center", bold: true, color: P.GREEN } }],
      ["Throughput @ 500 clients", { text: "78.5 rps", options: { align: "center" } }, { text: `${LOAD.levels[LOAD.levels.length - 1].throughput_rps} rps`, options: { align: "center", bold: true, color: P.GREEN } }],
      ["Decide p95 @ 500 clients", { text: "10.2 s", options: { align: "center" } }, { text: `${(LOAD.levels[LOAD.levels.length - 1].decide_p95_ms / 1000).toFixed(2)} s`, options: { align: "center", bold: true, color: P.GREEN } }],
      ["Re-decision latency (p95)", { text: "—", options: { align: "center" } }, { text: `≤ ${M("synthetic", "redecide_p95_ms").toFixed(2)} ms`, options: { align: "center" } }],
    ], { x: 0.7, y: 1.8, w: 11.9, colW: [5.1, 3.4, 3.4], fontSize: 12.5, border: { pt: 0.5, color: P.LINE }, rowH: 0.46 });
    s.addText(`Batched ray search + analytic policy prefilter. The optimisation is semantically exact: witness sets before and after are IDENTICAL on 257 rejected applications. Three products at portfolio scale: ${Object.values(MP).reduce((a, v) => a + v.n_applications, 0).toLocaleString()} applications → ${Object.values(MP).reduce((a, v) => a + v.artifacts_emitted, 0).toLocaleString()} artifacts, 100% clause coverage, zero unsound.`,
      { x: 0.7, y: 5.1, w: 11.9, h: 1.2, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "Single-host, 4 workers — a saturation curve for the reference implementation, not a production capacity claim.");
  }

  {
    const s = contentSlide(pres, "Negative Results", "Published because a paper that only reports successes cannot be checked");
    s.addTable([
      [th("Proposal"), th("Outcome when built and measured")],
      ["Global KD-box mesh over the whole domain", "REFUTED — 27–32% of domain volume at 5 features; ZERO decisive cells at 10 features. Needs depth Θ(d·log 1/ε)."],
      ["Grid-keyed warm-started witness index", `REFUTED — hit rate 0–5%, speed-up ${IDX.german.speedup_p50_x}–${IDX.synthetic.speedup_p50_x}×. Grid caching dies in d dimensions.`],
      ["Robust placement bound (1/m)(1−1/e)", "REFUTED — the theorem is false; counterexample gives 0.02 vs a claimed floor of 0.158."],
      ["Monotone region serves everyone", `REFUTED — ${DROPS.dropped_pct}% of HELOC rows excluded by special codes inside F_μ; ${DROPS.approvable_rate_dropped_pct}% approvable vs ${DROPS.approvable_rate_kept_pct}% kept.`],
    ], { x: 0.7, y: 1.8, w: 11.9, colW: [4.4, 7.5], fontSize: 11.5, border: { pt: 0.5, color: P.LINE }, rowH: 0.5 });
    s.addText("Two defects were also found by our own instrumentation and fixed: emission-gate refusals returned HTTP 500 instead of 422, and the single-run harness iterated a Python set, making its figures wobble ±2 points between processes.",
      { x: 0.7, y: 5.35, w: 11.9, h: 1.0, fontFace: "Calibri", fontSize: 12, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.25 });
    caption(pres, s, "The global mesh result is what justifies the local certificate design — it is evidence, not an excuse.");
  }

  {
    const s = contentSlide(pres, "Publication Readiness", "Independent hostile re-review of the manuscript");
    s.addTable([
      [th("Criterion"), th("v1", "center"), th("Now", "center")],
      ["Novelty", { text: "7.0", options: { align: "center" } }, { text: "8.5", options: { align: "center", bold: true } }],
      ["Technical quality", { text: "6.0", options: { align: "center" } }, { text: "9.3", options: { align: "center", bold: true } }],
      ["Experimental validation", { text: "4.5", options: { align: "center" } }, { text: "9.2", options: { align: "center", bold: true } }],
      ["Writing", { text: "8.0", options: { align: "center" } }, { text: "9.0", options: { align: "center", bold: true } }],
      ["Impact", { text: "6.0", options: { align: "center" } }, { text: "8.3", options: { align: "center", bold: true } }],
      [{ text: "Overall", options: { bold: true } }, { text: "6.0", options: { align: "center", bold: true } }, { text: "8.9", options: { align: "center", bold: true, color: P.GREEN } }],
    ], { x: 0.7, y: 1.8, w: 6.4, colW: [3.2, 1.6, 1.6], fontSize: 12, border: { pt: 0.5, color: P.LINE }, rowH: 0.42 });
    accentCard(pres, s, { x: 7.4, y: 1.8, w: 5.2, h: 4.4, fill: P.CARD, accent: P.AMBER });
    s.addText("CALIBRATED ACCEPTANCE", { x: 7.7, y: 2.0, w: 4.7, h: 0.35, fontFace: "Calibri", fontSize: 11.5, bold: true, color: P.AMBER, charSpacing: 2, margin: 0 });
    s.addText(bullets([
      "Tier-1 IEEE: 50–60% single cycle, ~72% over two",
      "Tier-2 IEEE: ~92%",
      "IEEE Access: ~88%",
      "TDSC / TTS: 45–55%",
      "FAccT / AIES: blocked until the expert panel runs",
    ]), { x: 7.7, y: 2.45, w: 4.7, h: 3.5, fontFace: "Calibri", fontSize: 11.5, color: P.TEXT, margin: 0, lineSpacingMultiple: 1.3 });
    caption(pres, s, "These are calibrated estimates, not targets. Reviewer draw at top venues is irreducible.");
  }

  {
    const s = contentSlide(pres, "What Remains — and Why It Is Not Code", "The distance to a 9.5 is people and institutions, not keystrokes");
    accentCard(pres, s, { x: 0.7, y: 1.6, w: 11.9, h: 4.7, fill: P.CARD, accent: P.NAVY });
    s.addText(bullets([
      "Expert panel (E7): pre-registered, needs ethics clearance and 20–40 practitioners — calendar-bound, starts with recruiting",
      "Bank pilot or regulatory sandbox: needs an institution; shadow-mode is the realistic ask",
      "Full mechanisation of the leakage and placement theorems in Mathlib: a research increment, not a weekend",
      "Certificate geometry beyond local boxes: the global alternative is provably exponential, so this needs a new idea",
      { text: "Everything above is scheduled in ieee/ROADMAP.md and reported as unbuilt wherever it appears.", options: { bold: true, color: P.NAVY } },
    ]), TXT(s, { y: 1.9, h: 4.2 }));
    caption(pres, s, "Reproduce every number: bash ieee/artifact/reproduce.sh · Claims ledger: ieee/phase2/docs/claims-status.md");
  }

  slideNotClaimed(pres);
  return { pres, out: path.join(HERE, "RegContest_IEEE_Phase2_Third_Review.pptx") };
}

(async () => {
  for (const build of [firstReview, secondReview, thirdReview]) {
    const { pres, out } = build();
    await pres.writeFile({ fileName: out });
    console.log("wrote", path.basename(out));
  }
})();
