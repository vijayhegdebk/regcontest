# Plan: RegContest Paper → 9+ on Every Review Dimension

> **SUPERSEDED (2026-07-28):** merged into [`../ieee/ROADMAP.md`](../ieee/ROADMAP.md) (Phases 1–2,
> 7). Kept as an archived deep-dive reference. All new work happens in `ieee/` only.

**Source review:** hostile-expert review of `conference-paper/regcontest-ieee/main.tex` (2026-07-28).
**Current scores:** Novelty 7, Technical 6, Literature 6, Experiments 4.5, Writing 8, Impact 6 → Overall 6.
**Target:** ≥9 on every axis; Tier-1-credible submission; standalone-contribution grade.

**Honesty guardrail (non-negotiable, per project policy):** nothing in this plan is a result until the
code runs and the numbers exist. Every claim below marked ⚗ is *unproven/unrun* — the paper may only
state it after execution. If a theorem attempt fails, the paper reports the weaker result we actually
have, not the one we wanted.

---

## 0. The core diagnosis

The review says, in one sentence: *the framing is novel but the paper is shallow on all three depth
axes — theory, empirics, adversarial analysis.* Cosmetic fixes move nothing past 7. To reach 9+ the
paper needs **two genuinely new contributions** (not restatements of the architecture) plus a
**real-data, multi-seed, competitively-baselined evaluation**. The strategy is to turn the review's
two biggest attacks into the paper's two new contributions:

| Review attack | Converted into |
|---|---|
| "Signed certificates are a model-extraction oracle" (unexamined hole) | **C1: The contestability–confidentiality trade-off** — first formalization + leakage-minimal certificate design + measured extraction attack |
| "The tunable knob is asserted, never analyzed" (thin theory) | **C2: Certificate placement as an optimization problem** — anchored-coverage lemma, submodularity, greedy guarantee, escalation-rate bound, measured cost–coverage curve |

These are new *algorithmic/theoretical* contributions, which is exactly what the review says the
paper lacks ("the novelty is architectural, not algorithmic").

---

## 1. Novelty: 7 → 9

### N1 — Contribution C1: leakage-minimal certificates (the extraction problem, solved not dodged)

The current design signs raw `(point, score)` pairs. Fix the design itself, then analyze it:

1. **Decision-bound certificates.** Replace signed raw scores with signed *one-bit decision bounds*
   ("s(c) ≥ τ" or "s(c) < τ" at lattice point c). Soundness of the sound-or-escalate dichotomy only
   needs the bit relative to the threshold, never the raw score — the re-decision rule compares
   interval bounds to τ, so quantizing to the bit preserves Theorems 1–2 unchanged.
   *Code:* `regcontest/certificates.py` (~93 lines — small, contained change), `redecision.py`.
2. **Leakage lower bound (⚗ theorem attempt).** Any responder that soundly answers a contestation
   set Q from an artifact alone must reveal, per answered query, at least the decision bit at the
   witnessing lattice points. Therefore decision-bound certificates are *leakage-minimal among
   sound artifact-only responders* — the artifact leaks nothing beyond what the answers themselves
   necessarily leak. If the full lower bound doesn't go through, fall back to the one-directional
   statement (certificates leak ≤ answer transcript), which is provable by simulation argument.
3. **Named problem.** Frame Section as "the contestability–confidentiality frontier": regulation
   compels disclosure; IP protection compels secrecy; RegContest is the first system to place
   itself deliberately on that frontier with a proof of position. A named, motivated, new problem
   is what separates novelty 7 from 9.

### N2 — Contribution C2: certificate placement theory (the knob, analyzed)

1. **Anchored-coverage lemma (⚗).** The decision-time point x* carries an exact score — it is a
   free, universal anchor certificate. Every re-decidable interval is therefore anchored at x*:
   adding certificate c contributes the order-interval [c ∧ x*, c ∨ x*]. Coverage of a certificate
   *set* S is a union of per-certificate sets → the coverage function is **monotone submodular**,
   and greedy placement achieves (1 − 1/e) of optimal coverage under any contestation distribution.
   This is the key step: without anchoring, pair-based coverage is *not* obviously submodular —
   the anchor observation is what makes the theorem true and is itself a novel structural insight.
   If submodularity fails on review, report the lazy-greedy algorithm with an empirical
   near-optimality certificate (greedy vs. exhaustive on small lattices) — honestly labeled.
2. **Escalation-rate bound (⚗).** Under a Lipschitz-along-monotone-rays assumption (constant L,
   estimable from the trained ensemble), expected escalation rate ≤ P(|s(x) − τ| ≤ L·δ·√|F_μ|)
   for lattice spacing δ — i.e., escalation is controlled by boundary mass times lattice
   granularity. Gives reviewers the "expected escalation rate as a function of lattice size"
   they explicitly asked for.
3. **Region geometry.** Characterize R(A) exactly as a union of anchored order-intervals; give the
   coverage-volume expression. Turns "Theorems 1–2 are observations" into a section with actual
   mathematical content: Lemma (anchoring), Theorem (submodularity + greedy bound), Theorem
   (escalation bound), Propositions 1–2 (the old theorems, honestly downgraded in rank).

### N3 — Coverage beyond fully-monotone features (stretch; journal version)

Direction-conditional certificates for piecewise-monotone features (utilization U-curve split at
its turning point into two monotone segments). Quantify: what fraction of realistic contestations
touch only F_μ — measure it on HELOC/German (the reviewer asked for exactly this number). Ship the
measurement in the conference paper; ship the piecewise construction in the journal extension.

**Novelty exit criteria:** two named contributions with at least one non-trivial proof each; the
positioning claim upgraded from "empty cell in a table" to "new named problem + first solution."

---

## 2. Technical Quality: 6 → 9

| # | Item | Kills which criticism | Where |
|---|---|---|---|
| T1 | **Exact monotonicity verification** (⚗): replace grid checks with static per-tree interval propagation over the dumped XGBoost trees. For axis-aligned trees with per-feature constraints this is sound *and complete* — A3 becomes "proven by static analysis of the shipped model," not "verified on a grid." | "A3 is verified, not proven; the entire zero-unsound guarantee is conditional" | new `regcontest/verify_monotone.py` + test in `tests/` |
| T2 | Theory upgrade per §1 (N1.2, N2.1–N2.3) | "Theorems are 3-line consequences; no non-trivial mathematics" | paper §Formal Guarantees |
| T3 | **Threat-model subsection**: (a) extraction — resolved by C1; (b) region gaming — quantify bits/query a binary-searching customer extracts, note the monotone region boundary is precisely what adverse-action law compels disclosing (principled-disclosure argument), add per-account query budget as mitigation; (c) drifted promises — define a signed promise's *validity window* (bound to model-version commitment; drift event closes the window and triggers proactive re-notification), state the legal reading explicitly instead of leaving it hanging | "No gaming analysis, no legal semantics of drifted promises" | new paper §Threat Model |
| T4 | Quantify the silent-escalation coverage limit: report the fraction of features (and of observed contestations) outside F_μ on each real dataset | "Coverage limit implied but never quantified" | eval harness |
| T5 | Review-band semantics: one paragraph + escalation-queue SLA formalization (what the band *means* operationally) | "No analysis of the review band's semantics" | paper §Framework |

**Exit criteria:** zero-unsound claim rests on a proof about the shipped artifact, not a sampling
procedure; every adversarial surface named by the review has either a theorem, a measurement, or an
explicitly-scoped mitigation.

---

## 3. Literature: 6 → 9

Add the five missing strands (≈12–15 new references), each cited *substantively* (positioned
against, not name-dropped):

1. **Model extraction via explanations** — Tramèr et al. (USENIX Sec 2016); Milli et al. (FAT* 2019);
   Aïvodji et al. (2020). Now load-bearing: C1 is positioned against this strand.
2. **Recourse robustness under model shift** — Upadhyay et al., ROAR (NeurIPS 2021); Rawal et al.;
   Pawelczyk et al. Positions the drift detector + validity window.
3. **Counterfactual invalidation** — De Toni et al. (correcting the current mis-attribution to
   F. Toni), plus the temporal-invalidation follow-ons.
4. **Monotone classification & verification** — Daniels & Velikova (2010); COMET (Sivaraman et al.,
   NeurIPS 2020); tree-ensemble verification line. The formal section *leans* on this; cite it and
   state plainly that Props 1–2 are dominance arguments — pre-empting "these are observations" by
   owning it, while pointing at C2 for the new content.
5. **GDPR Art. 22 / adverse-action law** — Wachter–Mittelstadt–Floridi (2017); Selbst & Powles
   (2017); Kaminski (2019); CFPB Circulars 2022-03 & 2023-03.

**Reference hygiene (blocking, zero-tolerance):**
- Verify **every** entry against the actual source (web check, not memory). Known errors to fix:
  A. Sudjianto (not "M."), De Toni et al. (not F. Toni), complete Schmude/cas2025/kurshan2025
  metadata, add years everywhere.
- Prefer archival versions over arXiv/SSRN wherever one exists.
- Add the code-artifact citation (see §6, Zenodo DOI).
- Acceptance check: a script or manual pass that confirms every bib entry has authors+venue+year
  and every claim-bearing citation was opened and read.

**Exit criteria:** no incomplete entries, no misattributions, all five strands present and engaged.

---

## 4. Experiments: 4.5 → 9 (the long pole)

All runs multi-seed from day one: **10 seeds, 95% bootstrap CIs, seeds and configs committed.**
Harness: extend `regcontest-vertical-slice/scripts/eval.py`; new data loaders live beside
`regcontest/synthetic.py`.

| # | Experiment | Answers | Effort |
|---|---|---|---|
| E-R1 | **HELOC (FICO xML) + German Credit** replication of E1–E4. HELOC is a gift: its features are predominantly monotone by design — say so. Realistic AUC (~0.75–0.80) automatically kills "AUC 0.9956 = task too easy." Keep synthetic as the *controlled* condition, now one of three datasets. | "Why not HELOC?" — the first reviewer question | 2–3 days |
| E-R2 | Multi-seed + CIs for every headline rate (E4's 72.9%→17.9% becomes an interval, on three datasets) | "No statistical treatment" | 1 day (harness change) |
| E-R3 | **Competitive baseline: DiCE served post-hoc** (no artifact), scored on the same four criteria *plus* validity-under-drift and verifiability. DiCE legitimately wins cells (numeric target ✓, flip ✓) — publish that table anyway; the honest contrast (DiCE flips invalidate under drift, ours carry signed validity windows) is far more convincing than 100-vs-0. Reuse `regcontest/counterfactual.py`. | "E6 baseline is a strawman by construction" | 2–3 days |
| E-R4 | **Self-interested contestation distribution**: proposals concentrated toward minimal favorable boundary-directed changes, plus a binary-search adversary. Report escalation/soundness under this distribution — the number the review says is "the number that matters." | "Random contestations are not realistic" | 1–2 days |
| E-R5 | **Certificate-count vs. escalation curve**, greedy (C2) vs. uniform lattice, per dataset. This is the paper's own knob — the review says the claim *requires* it. | "Tunable knob asserted, never analyzed" | 1 day (after C2 code) |
| E-R6 | **Extraction attack measurement** (companion to C1): train a surrogate on (a) leaked raw-score certificates, (b) decision-bound certificates, (c) answer transcript only. Report surrogate fidelity; show (b) ≈ (c) ≪ (a). ⚗ — if (b) leaks more than expected, report that honestly; it bounds the claim, not the disclosure. | "Extraction oracle unexamined" | 2–3 days |
| E-R7 | **Run the pre-registered E7 expert panel** (n = 5–8: credit-risk/compliance practitioners or faculty). Small n disclosed as such; a *run* small study beats an unrun pre-registration on every axis. This is the FAccT/AIES blocking item. | "Contestability is a human-facing property and E7 is unrun" | 2–3 weeks calendar (recruiting), ~3 days work |
| E-R8 | Locust 30-min load run (`scripts/locustfile.py`, already written — just execute) + report p95 under load | "No load test, single-process latency" | ½ day |

**Reproducibility:** paper names the artifact (repo + Zenodo DOI + seeds + one-command
`make reproduce`). Target an artifact-evaluation badge where the venue offers one.

**Exit criteria:** 3 datasets × 10 seeds with CIs; a baseline that wins some cells; an adversarial
distribution; the knob curve; the extraction measurement; a run human study. That is a 9. (A 10
would need a production deployment — out of scope, and the paper says so.)

---

## 5. Writing: 8 → 9

- Abstract → ≤150 words: problem, property, two contributions, three headline numbers.
- Restructure around C1/C2: contributions list leads with the two new results, architecture demoted
  to "the system that realizes them."
- Sentence-length pass (nothing over ~30 words), kill "24 tests pass" from the body (→ artifact
  appendix).
- New figures: knob curve with CI bands (E-R5), extraction-fidelity bars (E-R6), cross-dataset E4
  with error bars. Keep the two figures the review praised.
- Bibliography: post-§3 verification pass; move to `IEEEtran.bst` if the toolchain allows
  (TinyTeX at `D:\tmp\texlive\TinyTeX`; do **not** run `tlmgr update --self` — it deletes `bin/`).

---

## 6. Impact: 6 → 9

- **Name the problem** (contestability–confidentiality frontier) — named problems get cited.
- **Artifact release:** clean the vertical slice, Zenodo DOI, seeds, `make reproduce`, data cards
  for HELOC/German (license check: HELOC requires the FICO usage agreement — verify redistribution
  terms *before* bundling data; ship a downloader script if redistribution is disallowed).
- **Policy hook:** one paragraph mapping decision-bound certificates to CFPB adverse-action
  circular requirements — gives law/policy readers a reason to cite.
- **Human evidence:** E-R7 panel converts "engineering demo" into "evaluated socio-technical claim."

---

## 7. Sequencing (≈6 weeks of work; E7 recruiting runs in parallel from day 1)

| Phase | Days | Work | Score movement |
|---|---|---|---|
| **A — Evidence base** | 1–7 | E-R1, E-R2, E-R3, E-R8; start E7 recruiting | Experiments 4.5→~7; the review's "days not months" list, done first exactly because it's cheap |
| **B — New contributions** | 6–18 | C1 design+proofs (N1), C2 lemma+greedy+bound (N2), T1 exact verifier; then E-R5, E-R6 which depend on them | Novelty 7→9, Technical 6→~8.5 |
| **C — Adversarial & semantics** | 15–22 | T3 threat model, E-R4 adversarial distribution, T4 coverage quantification, T5 | Technical →9, Experiments →8.5 |
| **D — Human study & artifact** | 20–30 | E-R7 execution + analysis; artifact packaging + DOI | Experiments →9, Impact →9 |
| **E — The rewrite** | 28–40 | Restructure per §5; lit strands + bib verification (§3); internal red-team review against this plan's exit criteria | Writing →9, Literature →9 |

Dependencies: E-R5/E-R6 block on Phase B. E-R7 calendar time dominates — recruit immediately.
Everything in Phase A is executable today against the existing harness.

## 8. Risk register

| Risk | Likelihood | Mitigation |
|---|---|---|
| Submodularity proof (N2.1) fails | Medium | Fallback: lazy greedy + empirical near-optimality on small lattices, honestly labeled; escalation bound (N2.2) stands alone |
| Leakage lower bound (N1.2) fails | Medium | Fallback: one-directional simulation bound (certificates ≼ answer transcript), still novel and sufficient for the threat model |
| HELOC monotone directions don't hold empirically for some features | Medium | That *is* the T4/N3 measurement — report coverage honestly; it strengthens the paper's honesty profile |
| E7 recruiting stalls | Medium-high | n=5 minimum viable; faculty + practitioner mix; disclose n prominently |
| Escalation reduction shrinks on real data | Possible | Report it. A 72.9%→30% result on HELOC with CIs beats 72.9%→17.9% on synthetic; the guarantee (0 unsound) is the headline, not the magnitude |
| HELOC data license restricts redistribution | Known constraint | Downloader script + data card instead of bundling |

## 9. Definition of done (per-axis exit criteria)

- [ ] Novelty: C1 + C2 in the paper, each with ≥1 proved result or an honestly-labeled fallback
- [ ] Technical: exact monotonicity verifier shipped + threat-model section covering extraction, gaming, drifted promises
- [ ] Literature: 5 strands added; every bib entry source-verified; artifact cited
- [ ] Experiments: 3 datasets × 10 seeds × CIs; DiCE baseline; adversarial distribution; knob curve; extraction measurement; E7 run
- [ ] Writing: ≤150-word abstract; contributions-led structure; new figures with CI bands
- [ ] Impact: DOI'd artifact + `make reproduce`; policy paragraph
- [ ] Honesty audit: re-run `RegContest-Phase1/review-analysis/claims-status.md` discipline over the new draft — every number traced to a committed run

---

**Beyond this plan:** two longer horizons exist. The 6-month single-paper Tier-1 push (this plan
= its Months 0–1.5) is [`tier1_6month_roadmap.md`](tier1_6month_roadmap.md); the 12–18-month
Tier-1 / PhD-grade research programme (non-monotone generalization, contestability algebra + Lean
mechanization, portfolio-scale + powered human study, pilot/sandbox deployment, two extra
domains) is [`tier1_phd_programme.md`](tier1_phd_programme.md). This document is Phase 0 of both.

**Calibration note (kept deliberately):** hitting *measured* 9s from hostile reviewers also depends
on venue and reviewer draw. This plan removes every deficiency the review names and adds the depth
it demands; that is what is in our control. Post-plan realistic posture: Tier-2 accept probability
moves from ~50% to ~75–80%; Tier-1 from ~10–15% to ~35–45% (the remaining gap is deployment
evidence, which no 6-week plan produces).
