# IEEE Track — Unified Roadmap (single source of truth)

**This document merges and supersedes** the three planning docs
(`planning/paper_9plus_plan.md`, `planning/tier1_6month_roadmap.md`,
`planning/tier1_phd_programme.md`), which remain as archived deep-dive references. When this
file and an archived doc disagree, **this file wins.**

## Version history

| Ver | Date | Change |
|---|---|---|
| v1.0 | 2026-07-28 | Initial merge of the three planning horizons into 11 phases; `ieee/` isolation rules; track-check rule in repo `CLAUDE.md`. |
| v1.1 | 2026-07-29 | **Phases 0–7 executed.** Fork + venv (30 tests green); German + HELOC loaders; 10-seed × 3-dataset harness → `experiments/results.json` (0 unsound / 142,200 evals); C1 band certificates + C2 placement + exact monotonicity verifier; threat-model experiments (drift 3600/3600, tamper 900/900); DiCE baseline; E7 pre-registration (NOT run); Docker + `reproduce.sh`; paper v2 compiled (7 pp, `paper/main.pdf`); re-review `REVIEW_V2.md`: overall 6→8, Tier-1 30–40%. |
| v1.2 | 2026-07-29 | Integrity incident logged: externally produced `RegContest_Final_9.7plus.pdf` reviewed and **rejected as fabricated** (untraceable results, nonexistent third manifest, regressed bibliography). Standing rule reaffirmed: no number leaves this repo unless produced by a committed, seeded run. That file must never be submitted. |
| v2.0 | 2026-07-29 | **Phase 7H (Tier-1 Hardening) added** — program targeting Tier-1 P(accept) 80%; Phases 8–11 rescoped (box-bounds generalization pulled forward from P2). Calibration table updated. |
| v3.0 | 2026-07-29 | **Phase 7H executed** (machine-executable tracks): A1 cutoff-free band artifacts through the real runtime; B2 box-bounds shipped as per-feature slab certificates — mixed-battery escalation ~70%→~29% (German smoke) at 0 unsound, breaking the non-monotone coverage floor; A2 powered greedy now dominates uniform; A3 local extraction; A4 LightGBM full E4; A5 HELOC drop analysis (32.2% dropped, 44.5% vs 49.4% approvable, dominant trigger is the favourable −7 "no recent inquiry" code); A7 regimes; A8 Wilson+Holm stats; C-1 Taiwan (4th dataset); C-2 overdraft manifest live (3 products, 0 unsound); C-3 coverage 80% (redecision 82%, assembler 100%). User's 9.5+ plan absorbed: its IBP item ≙ B2 (done for trees); DRO placement → robust-greedy arm implemented and measured; MI leakage frontier → derivable from sensitivity data (bits = k·log₂3). **Not executed, not claimable:** ZK-SNARKs, Lean/Coq mechanization (skill/toolchain-bound → P2), real underwriting engines & production data (institution-bound → P4), E7 study & 90% single-cycle acceptance (humans/variance). B1 recruiting + A6 remain the human-gated path to the 80% two-cycle estimate; 9.5+/90% single-cycle stays a target, never an expectation. |

| v3.1 | 2026-07-29 | **Phase 7H results committed.** Paper v3 (`paper/main.pdf`, 7 pp): 4 datasets × 10 seeds, **309,600 evaluations / 0 unsound**; box certificates cut mixed-feature escalation 69–82% → 13–28%; band+box artifact answers 74–93% of realistic contestations; greedy now dominates uniform at every k; leakage lower bound proved (Thm. 3); extraction measured globally *and locally*; 3 products at portfolio scale (8,342 artifacts, 100% coverage, 0 unsound); load curve at 25/100/500 concurrency on 4 workers (**found + fixed a real 500-vs-422 gate-refusal bug**); coverage 80%; 32 tests green. Re-review: `REVIEW_V3.md`. |

| v4.0 | 2026-07-29 | **"9.2+ upgrade plan" evaluated and partially executed.** Of its four items: **(1) Lean proofs — BUILT & VERIFIED** (`theory/BoxSoundness.lean`, Lean 4.32.2 core, compiles exit 0; proves tree + **ensemble** box soundness + band corollary over ℤ — not the claimed "412 lines / all four theorems"). **(2) Global KD-box mesh — BUILT, REFUTED**: 27–32% domain volume decided at d=5, **zero decisive cells at d=10, depth 8**; the claimed "k ≤ 2d+4, 100% coverage" is impossible (needs depth Θ(d·log 1/ε)). Published as a negative result justifying the local design. **(3) Latency — REAL FIX, DIFFERENT MECHANISM**: the proposed grid witness-index fails (0–5% hit rate, ~1.0× speedup); batched ray search + analytic policy prefilter instead gives witness search 58.9→8.4 ms p50, overhead p95 85.8→22.3 ms, 500-client decide p95 **10.2 s→3.79 s**, throughput 78.5→122.5 rps, with **witnesses provably identical** (0/257 differ). Not the claimed 142 ms/71.8×. **(4) Robust placement bound — REFUTED**: the proposed (1/m)(1−1/e) floor is **false** (counterexample: greedy gets 0.02, floor demands 0.158); replaced with a proved mixture guarantee (Prop. 4). Also fixed: harness set-iteration nondeterminism (±2 pts between processes). Paper v4 = 8 pp. |

| v4.1 | 2026-07-29 | **IEEE Phase-2 deliverable package created** at `ieee/phase2/`: technical report (.docx), three review decks (first/second/third), runnable implementation notebook, claims ledger, and viva Q&A. All builders read from committed runs — no hand-typed numbers; a missing run fails the build. Notebook verified end-to-end (box path decided 12/15 non-monotone contestations, 12/12 oracle agreement). |

---

## ⚠ Isolation rules (read before doing anything)

The repo now has **two tracks** that must never contaminate each other:

| Track | What it is | Where it lives | Status |
|---|---|---|---|
| **M.Tech thesis** | Phase-1/2 ESA submissions, reports, decks, the original vertical slice, conference paper v1 | Everywhere *except* `ieee/` | **FROZEN for IEEE work** — submitted/graded academic record; do not modify |
| **IEEE track** | Everything in this roadmap | `ieee/` only | Active |

Rules:
1. **All IEEE work happens inside `ieee/`.** New code, data loaders, experiments, results, paper
   sources, figures — everything.
2. **Never edit files outside `ieee/` for IEEE purposes.** The existing
   `regcontest-vertical-slice/`, `conference-paper/`, `paper/`, `RegContest-Phase*/`,
   `presentations/`, and `scripts/` are the M.Tech record and stay as-is.
3. **Phase 0 forks the code:** copy `regcontest-vertical-slice/` → `ieee/slice/` and evolve the
   fork. Reading from the originals is fine; writing to them is not.
4. **Every enhancement prompt gets a track check.** If a request doesn't explicitly say which
   track it targets, Claude asks "M.Tech thesis or IEEE track?" before touching any file
   (enforced via the repo `CLAUDE.md`).

Planned layout as phases execute:

```
ieee/
  ROADMAP.md          ← this file
  slice/              ← Phase-0 fork of regcontest-vertical-slice/
  data/               ← dataset downloaders + data cards (no redistributed licensed data)
  experiments/        ← eval configs, seeds, committed result JSONs per phase
  paper/              ← IEEE LaTeX source (fresh copy of conference-paper source as seed)
  theory/             ← proofs, notes, (later) Lean artifact
  study/              ← E7 human-study materials, pre-registration, anonymized responses
  artifact/           ← Docker, make reproduce, release packaging
```

**Honesty guardrail (inherited, non-negotiable):** targets are never reported as results; ⚗ marks
unproven/unrun items; every number in any manuscript traces to a committed, seeded run; failed
theorem attempts are reported as the weaker result actually obtained.

---

## Roadmap at a glance

Phases 1–7 = the **6-month Tier-1 conference push** (one maximal paper, "P1+").
Phases 8–11 = the **extended programme** (theory paper P2, scale/human paper P3, deployment
paper P4, journal J1) for the PhD-grade horizon. Gates G1–G4 prevent sunk-cost drift.

| Phase | Name | When | Status / Output |
|---|---|---|---|
| 0 | Fork & foundation | Week 1 | ✅ DONE (v1.1) — fork, venv, 30 tests green |
| 1 | Evidence base | Month 1 | ✅ DONE — German + HELOC, 10 seeds + CIs, DiCE (GMSC/LC gated, disclosed) |
| 2 | New contributions (theory core) | Months 2–3 | ✅ DONE — C1 + C2 + exact verifier + extraction experiment |
| 3 | Breadth & ablations | Months 2–3 | ✅ DONE except load test — ablations, sensitivity grid, adversary, LightGBM (AUC+verify only) |
| 4 | Security & adversarial | Month 4 | ✅ DONE — threat model with measured drift/tamper rows |
| 5 | Human evaluation | Months 4–5 | ◐ Pre-registered (`study/PREREGISTRATION.md`); **study NOT run** |
| 6 | Reproducibility artifact | Month 5 | ✅ DONE — Docker, `reproduce.sh`, data card, seeds (DOI pending) |
| 7 | Paper assembly | Month 6 | ✅ DONE — `paper/main.pdf` v2 (7 pp); re-review 8/10, Tier-1 30–40% |
| **7H** | **Tier-1 hardening (v2.0)** | **next 8–10 weeks** | **Target: Tier-1 P(accept) → 80%; see §Phase 7H** |
| 8 | Theory paper P2 | Months 7–12 | Rescoped: contestability algebra + Lean (box bounds moved into 7H) |
| 9 | Scale & domains P3 | Months 9–14 | 50k+ portfolio, insurance + AML, extended E7 |
| 10 | Deployment P4 | Months 9–18 | Pilot/sandbox or labeled simulation + ops metrics |
| 11 | Journal J1 | Months 12–18 | 12–16 pp consolidation |

---

## Phase 0 — Fork & foundation (Week 1)

- Copy `regcontest-vertical-slice/` → `ieee/slice/`; fresh venv; `make test` green on the fork.
- Seed `ieee/paper/` from `conference-paper/regcontest-ieee/` (copy, never move).
- **Start the two calendar-bound clocks immediately:** (a) human-study recruiting + university
  ethics/IRB process (compliance officers, banking architects, loan officers, auditors, faculty);
  (b) pilot/sandbox outreach via guide + Great Learning network (three tracks: fintech/RBI
  sandbox, bank innovation-lab shadow mode, regulator/suptech evaluation letter).
- Exit: fork runs independently; both clocks started; nothing outside `ieee/` modified.

## Phase 1 — Evidence base (Month 1)

Kills the review's "days not months" list first, on the fork:
- Dataset loaders in `ieee/slice/`: **HELOC, German Credit, Give Me Some Credit, LendingClub**
  (downloader scripts + data cards; license check before any bundling — HELOC likely
  download-only). Synthetic stays as the controlled condition.
- Multi-seed harness: **10 seeds, 95% bootstrap CIs, effect sizes** — standing requirement for
  every experiment in every later phase, not a one-off.
- Replicate E1–E4 on all datasets (realistic AUC ends the "task too easy" objection).
- **Competitive baseline: DiCE post-hoc**, scored on shared criteria *plus* validity-under-drift
  and verifiability; publish the cells DiCE wins.
- Basic load run (existing locustfile) while the multi-worker build lands in Phase 3.
- Exit: cross-dataset E4 table with CIs; DiCE comparison table; committed result JSONs in
  `ieee/experiments/`.

## Phase 2 — New contributions: theory core (Months 2–3)

The two contributions that move Novelty from "architectural" to "algorithmic":
- **C1 — Leakage-minimal certificates:** replace signed raw scores with signed one-bit decision
  bounds (soundness theorems unchanged); ⚗ prove leakage-minimality among sound artifact-only
  responders (fallback: one-directional simulation bound). Frames the new named problem: the
  **contestability–confidentiality frontier**.
- **C2 — Certificate placement theory:** ⚗ anchored-coverage lemma (decision point = free anchor
  ⇒ coverage is monotone submodular ⇒ greedy is (1−1/e)-optimal); ⚗ escalation-rate bound in
  lattice spacing; exact region-geometry characterization; complexity & memory analysis of
  lattice construction.
- **Exact monotonicity verification:** static per-tree interval propagation over the dumped
  ensemble replaces grid checks — A3 becomes proven, not sampled (`ieee/slice/` module + tests).
- Full proofs appendix; edge cases (ties at τ, boundary points, empty F_μ); assumption-validation
  subsection.
- Extraction-attack experiment: surrogate fidelity from (raw-score certs) vs (decision-bit certs)
  vs (answers only) — the empirical companion to C1.
- **Gate G1:** if submodularity fails → lazy greedy + empirical near-optimality, honestly
  labeled; if the leakage lower bound fails → simulation bound. Both fallbacks publishable.
- Exit: theorem set drafted with proofs or labeled fallbacks; verifier shipped; extraction
  numbers committed.

## Phase 3 — Breadth & ablations (Months 2–3, parallel with Phase 2)

**Factored grid — full depth on one spine, breadth one axis at a time** (never the full cross
product): spine = HELOC × monotone XGBoost × 10 seeds.
- **Model breadth:** LightGBM (monotone), CatBoost (monotone) — E1–E4 on the spine dataset;
  measure bound-tightness interactions (oblivious trees), report surprises as findings.
- **Product breadth:** 3 semi-synthetic product lines (personal loan, card, mortgage-like); SME
  only with a defensible public seed, else named future work.
- **Component-removal ablation:** drop certificates / drift detector / Merkle commitments /
  regulation gate one at a time; report latency, escalation, artifact size, and *which named
  guarantee dies* — proves each component load-bearing.
- **Sensitivity grid:** k ∈ {5, 10, 20, 40, 80} certificates × {uniform, greedy-after-C2};
  escalation, latency, storage, coverage. (Uniform arm may run before C2 lands; greedy arm
  re-runs after.)
- **Adversarial contestation distributions:** self-interested boundary-directed proposals +
  binary-search adversary; escalation/soundness under both.
- **Coverage quantification:** fraction of features and observed contestations outside F_μ per
  real dataset (the silently-escalated mass, measured).
- **Scalability:** multi-worker deployment (uvicorn workers, Docker compose), 100 → 10,000
  simulated concurrent users; throughput, CPU, memory, p95/p99, saturation point — reported as a
  single-host saturation curve, not production capacity.
- Exit: ablation/sensitivity/scalability figures with CI bands; committed configs + seeds.

## Phase 4 — Security & adversarial analysis (Month 4)

- **Threat model, four actors:** malicious customer, insider (artifact-store admin / key
  custodian), external attacker, regulator-as-adversarial-verifier (the actor the system should
  welcome — say so).
- **Attacks analyzed, each with capability → breakage → mitigation → residual risk:** model
  extraction (resolved by C1 + measured in Phase 2), region gaming (bits-per-query of a
  binary-searching customer; query budgets; monotone-boundary disclosure is what the law compels
  anyway — principled-disclosure argument), replay of stale artifacts (model-version commitment +
  drift-closed validity windows), tampering (Merkle + signature checks become the tamper
  experiments), privacy (data minimization + retention paragraph).
- Drifted-promise semantics: signed promise validity window bound to model-version commitment;
  drift event closes the window and triggers re-notification; explicit legal reading (ECOA/FCRA
  adverse-action, GDPR Art. 22).
- Out-of-scope attacks listed, not omitted.
- Exit: threat-model section drafted; replay/tamper harness run; residual-risk table done.

## Phase 5 — Human evaluation (sessions Months 4–5; recruiting since Week 1)

- Pilot panel (n=5–8) early → effect-size estimate → **power analysis** → target n (expect
  20–40) → full sessions.
- Raters: compliance officers, banking architects, loan officers, auditors (+ finance faculty).
- Measures: understandability, actionability, regulatory usefulness, trust — vs. reason-code
  control; pre-registered analysis; **Krippendorff's α** with CI; effect sizes.
- **Gate G4:** if target n unreached, report achieved power with wider CIs — never pad post-hoc.
- Exit: study run and analyzed; materials + anonymized data in `ieee/study/`.

## Phase 6 — Reproducibility artifact (Month 5)

- `ieee/artifact/`: Docker image + compose (including the load-test topology), configs, eval
  scripts, generators, seeds, one-command `make reproduce`.
- Zenodo DOI; Artifact Availability section; artifact-evaluation badge track where offered.
- License-clean data handling (downloaders, not redistribution).
- Exit: clean-machine reproduction of every paper number from the artifact alone.

## Phase 7 — Paper assembly & Tier-1 submission (Month 6)

- Literature: five missing strands (extraction-via-explanations, ROAR-style recourse robustness,
  counterfactual invalidation, monotone classification/verification, GDPR Art. 22 + CFPB
  circulars) **plus** formal-verification, cryptographic-verification, SR 11-7/ECB model-risk
  strands. Every entry source-verified; known errors fixed (A. Sudjianto not "M."; De Toni et
  al. not "F. Toni"); archival versions preferred; artifact cited.
- Writing: ≤150-word abstract; contributions-led structure (C1, C2 first, system second);
  **Threats to Validity** + **Reproducibility Statement** sections; sentence-length pass; test
  counts out of the body; new figures (knob curve with CIs, extraction bars, cross-dataset E4
  with error bars) alongside the two figures reviewers praised.
- **Two internal hostile reviews** (guide + one external) against the original review's rubric;
  fix pass; submit.
- Exit: submitted. Venue shortlist decided with guide (S&P/ICDE-class vs. SaTML/TDSC-adjacent).

## Phase 7H — Tier-1 Hardening Program (v2.0; target: P(accept) 80%)

The re-review (`REVIEW_V2.md` + the full rubric review) put Tier-1 at 30–40% and named
exactly what kills the paper there: **(K1)** a reviewer demands human or deployment evidence,
**(K2)** a reviewer catches the cutoff-leakage gap in Thm.~3, **(K3)** a reviewer wants deeper
theory. It also listed six required revisions (R1–R6). This phase neutralizes all nine, in
three tracks. Nothing here is claimable until its run is committed — the v1.2 incident is the
permanent reminder of why.

### Track A — close every caught gap (days 1–10; all code exists)

| # | Item | Kills | Work |
|---|---|---|---|
| A1 | **Cutoff-free band artifacts.** Band certificates need only band labels + dominance — the numeric `decision_cutoffs` field is required only by raw-score mode. Ship a pure-band artifact variant that omits numeric cutoffs entirely; restate Thm.~3 over the full artifact contents (now airtight: the artifact literally contains nothing but points, bands, and signatures). Keep raw-score mode as an internal/audit variant. | K2, R1 | `redecision.py` band path + `placement.py`; re-run E4/band-equiv batteries |
| A2 | **Greedy rerun, properly powered:** placement sample ≥10× (120+ contests/artifact); report both curves; if greedy then beats uniform at all k, the (1−1/e) story completes; if not, the distribution-shift finding stands with a fair trial | R2 | harness param + rerun |
| A3 | **Local extraction metric:** surrogate fidelity measured on perturbation neighborhoods of the leaked artifacts (the attacker's actual objective), alongside the global metric | R3 | `eval_ieee.py` extraction block |
| A4 | **Full E4 under LightGBM** (not just AUC+verify) — or soften "replicates" in the text | R4 | wire `ModelW` through `run_seed` for lgbm |
| A5 | **HELOC dropped-population analysis:** characterize the 32% special-code rows (score distribution, label base rate, which F_mu features triggered the drop); add fairness paragraph | R5 | notebook cell + paper §Threats |
| A6 | Bibliography venue completion (two thin preprints), SSRN entry verification, co-author name/affiliation confirmation **(requires the guide — human dependency, start now)** | R6 | manual |
| A7 | **Cutoff-regime ablation:** rerun E4 headline under 3 cutoff constructions (45/35, 55/40, 65/50 percentiles) to answer "the decision task is constructed" with sensitivity evidence | review §4 | harness param sweep |
| A8 | Statistical upgrade: Holm-corrected paired tests + effect sizes (Cliff's δ) on witness-vs-cert and uniform-vs-greedy; Wilson intervals on all zero-numerator unsound rates | review §4 | scipy, small |

### Track B — the three killers (weeks 1–10, parallel)

- **B1 — Human evidence (K1a).** Execute E7 per `study/PREREGISTRATION.md`: pilot panel n=5–8
  (weeks 1–4) → effect size → powered main study (target n≈34, weeks 5–10). Ethics clearance
  and recruiting are calendar-bound and CANNOT be produced by computation — this item gates the
  80% target and needs the guide's network starting immediately.
- **B2 — Deeper theory (K3).** Pull the **exact tree-ensemble box-bounds generalization**
  forward from P2 into the Tier-1 paper: per-tree interval propagation over feature boxes gives
  sound score bounds with NO monotonicity assumption — subsumes A3, extends the region to
  non-monotone features (directly attacking the measured ~50% mixed-battery coverage limit),
  and upgrades Props. 1–2 into corollaries of a general theorem. Add the **leakage lower bound**
  as a theorem (formal responder model replacing the current Remark). Success criterion (gate
  G-7H, week 6): box bounds conclusive on ≥50% of contests that certificates already decide;
  if the bounds are too loose, publish the tightness study honestly and keep monotone scope.
- **B3 — Deployment-grade evidence (K1b).** (i) Multi-worker service (uvicorn workers behind
  compose) + Locust 100→10,000 simulated users; report throughput/p95/p99/saturation as a
  single-host curve. (ii) Production-like workflow simulation (queue, reviewer SLAs, drift
  seasons) on a 25k semi-synthetic portfolio. (iii) Pilot outreach continues (shadow-mode ask);
  a signed pilot or regulator evaluation letter is the single biggest single-item probability
  mover — but is NOT assumed in the calibration below.

### Track C — evidence breadth (weeks 2–5)

- **C-1:** Add **UCI Taiwan credit-card default** (30k rows, freely downloadable — no Kaggle
  gate) as a fourth dataset; replicate E1–E4. Kills "only two real datasets," adds scale.
- **C-2:** 5,000-application synthetic corpus + third manifest (overdraft facility) through the
  full system pipeline — makes the multi-product claim three-deep **with real runs** (and
  legitimizes, with true numbers, what the fabricated PDF pretended).
- **C-3:** Statement-coverage measurement (`pytest --cov`) of the re-decisioning core, reported
  honestly whatever it is.

### Sequencing & gates

```
Wk 1–2  A1–A8 (code items) ── B1 ethics+recruiting starts ── B3(i) load rig ── C-1 loader
Wk 3–6  B2 box bounds + leakage theorem ── C-2 corpus+manifest ── B1 pilot panel
Wk 6    GATE G-7H: box-bounds tightness ≥50%?  no → keep monotone scope, publish tightness study
Wk 7–10 B1 main study runs ── B3(ii) workflow sim ── integrate; internal hostile review vs. this rubric
Wk 10+  Submit (venue window permitting); B1 analysis merges in camera-ready or revision cycle
```

### Calibration (honesty guardrail: target ≠ expectation)

| Scenario | Tier-1 single cycle | Tier-1 across two cycles |
|---|---|---|
| Today (v1.1 paper) | 30–40% | ~55% |
| + Track A only | 40–50% | ~65% |
| + A + B2 + B3(i,ii) + C | 50–60% | ~75% |
| + B1 human study run | **60–70%** | **~80–85%** |
| + signed pilot letter (B3-iii) | 70–75% | ~85–90% |

**The 80% figure is reachable as a two-cycle estimate with the human study run, or approached
single-cycle only if the pilot letter also lands.** No plan makes a single Tier-1 submission
80% certain — top venues sit at 10–20% base rates and reviewer draw is irreducible. This
program removes every named objection; the residual is variance, not deficiency. All decks and
papers quote the calibrated column, never the target.

## Phase 8 — Theory paper P2 (Months 7–12) — rescoped in v2.0

- **Box-bound generalization moved into Phase 7H (B2)** — it now hardens the Tier-1 paper.
  P2 keeps: (2) direction-conditional certificates for piecewise-monotone features; (3)
  conformal certificates for smooth models — high-probability soundness, presented as a
  labeled weaker guarantee class, never silently; plus the full algebraic development below.
- **Contestability algebra:** certified intervals over boxes with join/meet/anchoring/composition;
  ⚗ closure + completeness-or-impossibility results (an impossibility theorem is equally
  publishable).
- **Lean 4 mechanization** of the *upgraded* theorem set (not the original observations);
  3–4-week ramp or a Lean collaborator; fallback: partial mechanization, disclosed.
- **Gates:** G1′ (Month 9): box bounds conclusive on ≥50% of monotone-case contestations, else
  P2 pivots to piecewise + algebra-over-monotone. G2 (Month 9): core lemma mechanized, else
  partial.
- Exit: P2 submitted (SaTML/AAAI/theory-adjacent); `ieee/theory/` Lean artifact public.

## Phase 9 — Scale & domains P3 (Months 9–14)

- **Portfolio generator:** ≥50k applications, 3 product lines, copulas seeded from public data,
  drift seasons, adversarial traffic; released with data card (itself citable — no public
  contestation-traffic benchmark exists).
- **Domains:** insurance underwriting (Prudential/freMTPL2 seeds) and AML alert disposition
  (AMLSim/SAML-D; the *internal-contestant* case — analyst contests an alert closure); per
  domain: feature-regime map, E1–E4, one regulation mapping.
- **Baselines extended:** FACE, Growing Spheres, Actionable Recourse via the CARLA harness
  (CARLA is the harness, not a method); industrial-practice proxy (documented reason-code +
  review-queue behavior), labeled as a proxy, no vendor system implied.
- Full-scale E7 results (from Phase 5, extended if reviewer feedback demands).
- Exit: P3 submitted (FAccT/AIES/TDSC-class).

## Phase 10 — Deployment P4 (Months 9–18)

- Reference implementation hardening (from Phase 3/6 base): key rotation, retention policy,
  standalone `pip install`-able verifier, conformance suite; license decision with guide.
- Pilot tracks (running since Week 1): fintech/RBI sandbox, shadow-mode bank pilot, regulator
  evaluation letter. **Gate G3 (Month 9): no signed commitment → declared fallback** =
  pre-registered high-fidelity simulation on the Phase-9 portfolio at realistic load/drift.
- Operational metrics pre-registered before the pilot starts: human-review cost reduction,
  time-to-resolution, drift-handling latency, verifier adoption friction.
- Exit: P4 submitted (ICSE-SEIP/KDD-ADS/industrial track) from pilot or labeled simulation.

## Phase 11 — Journal J1 (Months 12–18)

- 12–16 pp consolidation of P1–P4; survey-depth related work (~2 pp) adding legal scholarship
  and SR 11-7/ECB TRIM model-risk literature; full formal appendix + Lean pointers;
  journal-quality vector figures; professional copy-edit before submission.
- Target: IEEE TDSC/TTS or AI & Law. Quarterly concurrent-systems sweep
  (`ieee/paper/related-systems-watch.md`) keeps positioning against the strongest 2025–2026
  systems current.
- Exit: J1 submitted; thesis chapters (if PhD route confirmed) map to P1–P4.

---

## Calibration (targets vs. expectations — quote only the calibrated column)

| Milestone | Aspirational target | Calibrated estimate |
|---|---|---|
| P1+ at Tier-1, first cycle | 80% (v2.0 target) | **superseded by the Phase-7H table**: 30–40% today → 60–70% single-cycle with 7H + run E7; ~80–85% across two cycles; pilot letter adds ~10 pts |
| P2 theory venue | — | 40–55% first cycle; >70% over two if G1′ passes |
| P3 FAccT/AIES-class | — | 45–60% (the run human study is the differentiator) |
| J1 Transactions-class | — | 50–65% once P1–P3 exist |
| PhD-grade programme | — | Defensible with P1–P3 published + P4/J1 in pipeline |

The target–calibration gap is reviewer variance and absence of production evidence; a strong
first-cycle reject feeds J1/P3 — nothing is wasted on rejection.

## Top risks

1. **Pilot never lands** → G3 fallback (labeled simulation); P4 degrades gracefully.
2. **Box bounds too loose** (Phase 8) → G1′ pivot preserves P2.
3. **Calendar-bound items** (human study, pilot) → both clocks start Week 1, by design.
4. **Headline shrinks on real data** → report it; zero-unsound is the headline, not the magnitude.
5. **Scope creep across tracks** → isolation rules above; track check on every prompt.

## Programme definition of done

- [ ] `ieee/` self-contained; zero modifications to M.Tech-track files
- [ ] Phases 1–7 complete; P1+ submitted to a Tier-1 IEEE venue
- [ ] C1 + C2 with proofs or labeled fallbacks; exact verifier; extraction measured
- [ ] 4 datasets, 3 model families, component + sensitivity ablations, 10k-user curve — all CI'd
- [ ] 4-actor threat model with run attack experiments
- [ ] Powered human study with α and effect sizes
- [ ] Docker + DOI + `make reproduce`; clean-machine reproduction verified
- [ ] Extended horizon: P2, P3, P4, J1 each submitted per gates
- [ ] Honesty audit passes on every manuscript (claims-status discipline)
