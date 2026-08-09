# Tier-1 IEEE Submission Roadmap (6 months) — reconciled

> **SUPERSEDED (2026-07-28):** merged into [`../ieee/ROADMAP.md`](../ieee/ROADMAP.md) (Phases 1–7).
> Kept as an archived deep-dive reference. All new work happens in `ieee/` only.

**Source:** user roadmap `d:\RegContest_Tier1_IEEE_Roadmap.md` (kept untouched), reconciled with
the two existing plans. **Position in the plan hierarchy:**

| Horizon | Document | Goal |
|---|---|---|
| 6 weeks | [`paper_9plus_plan.md`](paper_9plus_plan.md) | Fix every named review deficiency; Tier-2 submission |
| **6 months (this doc)** | `tier1_6month_roadmap.md` | One maximal single-paper Tier-1 submission |
| 12–18 months | [`tier1_phd_programme.md`](tier1_phd_programme.md) | 4-paper PhD-grade programme |

The 6-week plan is Months 0–1.5 of this roadmap, executed as-is. Items this roadmap adds on top
are marked **[new]**. Items the source roadmap lists but that belong to the 18-month horizon are
explicitly deferred (§7) rather than silently dropped — a single 6-month paper cannot carry Lean
mechanization, a real pilot, and an AML domain without dying of scope.

**Honesty guardrail:** §8 keeps the source roadmap's staged probability table but annotates it.
70–80% Tier-1 acceptance is a *best-case target*, not an expectation; calibrated single-cycle
estimates are lower and are stated alongside. Targets are never reported as results.

---

## 1. Scope decision: the factored experimental grid

The source roadmap multiplies 4 datasets × 3+ model families × 5 products × component ablations ×
sensitivity × 10 seeds — a combinatorial explosion no 6-month effort (or 12-page paper) can run
and report. Reconciled design — **full depth on a primary spine, breadth one axis at a time**:

- **Primary spine (full grid):** HELOC × monotone XGBoost × 10 seeds × all ablations,
  sensitivity, adversarial distributions, statistics.
- **Dataset breadth:** German Credit, Give Me Some Credit **[new]**, LendingClub — E1–E4
  replication only, on the spine model.
- **Model breadth [new]:** LightGBM (monotone) and CatBoost (monotone) — E1–E4 replication only,
  on the spine dataset. Certified box-bounds/monotone dominance apply per-family; the artifact
  layer is model-agnostic by design, and this is the experiment that *proves* it. CatBoost's
  oblivious trees may interact with bound tightness — measure, don't assume; if constraints are
  unusable there, report that finding.
- **Product breadth:** 3 semi-synthetic product lines (personal loan, card, mortgage-like) from
  the portfolio generator; SME lending only if a defensible public seed dataset exists —
  otherwise named as future work, not faked. Insurance stays in the 18-month programme.

Everything below inherits multi-seed + 95% CIs + effect sizes from the 6-week plan (Phase 4 of
the source roadmap is a standing requirement, not a phase).

## 2. Theory package (source Phase 1 — adopted with dependency fix)

As specified in `paper_9plus_plan.md` §1–2 (C1 leakage-minimal certificates, C2 anchored-coverage
submodularity + greedy, escalation bound, exact monotonicity verifier) **plus**:
- Region-coverage theorem and complexity/memory analysis of lattice construction (also demanded
  by the source roadmap; overlaps `tier1_phd_programme.md` A2.3 — do it here, reuse there).
- Full proofs in appendix; edge cases (ties at τ, boundary lattice points, empty F_μ) and
  assumption-validation subsection (A1–A4 each: how verified, what breaks if violated).
- **Sequencing fix:** the source roadmap puts theory in Month 3, after the Month-2 sensitivity
  study — but greedy-vs-uniform placement *is* the sensitivity study's interesting comparison.
  Resolution: run uniform-lattice sensitivity in Month 2 (5/10/20/40/80 certificates), land C2
  in Month 3, re-run the greedy arm in Month 3. Both arms appear in the paper.

## 3. Experimental additions beyond the 6-week plan

| # | Item | Notes |
|---|---|---|
| X1 **[new]** | **Component-removal ablation:** drop certificates / drift detector / Merkle commitments / regulation gate one at a time; measure latency, escalation, artifact size, and *which guarantee dies* | The last column is the point: this ablation shows each component is load-bearing for a named property, not decoration. Complements (doesn't replace) the parameter ablations already planned |
| X2 | Sensitivity grid: k ∈ {5, 10, 20, 40, 80} certificates × {uniform, greedy} × spine | Escalation, latency, storage, coverage per cell |
| X3 **[new]** | Scalability: 100 → 10,000 simulated concurrent users, Locust + multi-worker deployment; report throughput, CPU, memory, p95/p99, saturation point | Requires C1-style hardening (multi-worker uvicorn + compose). 10k *simulated* users on one host measures the service's saturation curve — report it as that, not as production capacity |
| X4 | Baselines: DiCE, FACE, Actionable Recourse (Ustun et al.), Growing Spheres — via the CARLA harness | Correction to source roadmap: CARLA is the benchmark *harness*, not a method — use it to run the others uniformly. "Existing governance frameworks" are not runnable software; position against them in the table/related work, never in the results section as if executed |
| X5 | Human evaluation (compliance officers, banking architects, loan officers, auditors): understandability, actionability, regulatory usefulness, trust | = E7 with the wider rater pool. **Sequencing fix:** source roadmap starts this in Month 5 with zero recruiting lead time — recruiting is calendar-bound and starts Week 1, sessions run Months 4–5 |
| X6 | Deployment realism: production-like simulated banking workflow (queue, reviewer SLAs, drift seasons) on Docker infrastructure | The real pilot stays in the 18-month programme; this is its honest 6-month proxy and is labeled as simulation throughout |

## 4. Security analysis (source Phase 6 — adopted, extended)

Extends the 6-week plan's threat model (extraction, gaming, drifted promises) with **[new]**
actors and attacks the source roadmap adds:
- **Actors:** malicious customer, insider (artifact-store admin, key custodian), external
  attacker, and the regulator-as-verifier (adversarial *auditor* trying to catch unsound answers
  — the system should *welcome* this one; say so).
- **Attacks:** replay of stale artifacts (mitigation: model-version commitment + drift-closed
  validity windows — already designed, now stated as a replay defense), tampering (Merkle +
  signature verification — the existing E3/E5 checks become the tamper experiments), privacy
  (what personal data the artifact embeds; minimization + retention policy paragraph).
- Each attack gets: capability assumption → what breaks → mitigation → residual risk. Attacks we
  do not defend against are listed as out of scope, not omitted.

## 5. Reproducibility package (source Phase 5 — adopted in full)

Code + **Docker image [new]** + compose file for the load-test topology + configs + eval scripts
+ portfolio/synthetic generators + seeds + `make reproduce`; Zenodo DOI; **Artifact Availability
section [new]** in the paper; artifact-evaluation badge track where the venue runs one.
License check for each dataset before redistribution (HELOC license likely forbids bundling —
ship downloader).

## 6. Paper assembly (source Phases 9–10 — adopted)

Literature per the 6-week plan §3 plus formal-verification and cryptographic-verification strands
(source Phase 9). Writing per the 6-week plan §5 plus **[new]**: a *Threats to Validity* section
(internal: synthetic generator fidelity; external: no production deployment; construct:
contestability measured via proxy criteria + panel) and a *Reproducibility Statement*. Two
internal hostile reviews (guide + one external reader) in Month 6 before submission, run against
the original review's rubric.

## 7. Explicitly deferred to the 18-month programme

Lean/Isabelle mechanization; real pilot / RBI sandbox; AML + insurance domains; journal (J1)
consolidation; contestability-algebra completeness results beyond what §2 needs. Reason: each is
either calendar-bound past 6 months or belongs to a different paper (P2–P4). Deferral is stated
in the paper's future-work section — reviewers reward a named programme.

## 8. Month-by-month (dependency-corrected)

| Month | Work | Source-roadmap delta |
|---|---|---|
| 1 | 6-week plan Phase A: datasets (HELOC, German, GMSC, LendingClub loaders), multi-seed harness, DiCE baseline; **start X5 recruiting + ethics clearance**; Docker/multi-worker hardening starts | Human-study recruiting moved from M5 → M1 (calendar-bound) |
| 2 | X1 component ablations, X2 sensitivity (uniform arm), X3 scalability runs; LightGBM/CatBoost replications; remaining CARLA baselines | — |
| 3 | Theory package §2 (C1, C2, verifier, complexity, proofs); X2 greedy arm re-run; extraction-attack experiment | Sensitivity/greedy dependency fixed |
| 4 | Security analysis §4 + its experiments (replay/tamper harness); X6 workflow simulation; **X5 panel sessions begin** | Panel moved earlier |
| 5 | X5 analysis (power-checked, α, effect sizes); artifact packaging §5; figure/writing pass begins | — |
| 6 | Threats-to-validity + reproducibility statement; bibliography verification; two internal hostile reviews; fix pass; submit | — |

## 9. Calibration (source table kept, annotated)

| Stage | Source target | Calibrated single-cycle estimate |
|---|---|---|
| Current paper | 15% | 10–15% (agrees) |
| + datasets, baselines, statistics | 35–45% | 30–40% |
| + theory, ablations, security | 55–65% | 40–50% |
| + human study, reproducibility, polish | 70–80% | **45–60% first cycle; 70%+ across two cycles with resubmission** |

The gap between target and calibration is reviewer-draw variance and the absence of production
evidence — the two things a 6-month plan cannot buy. Per project policy the paper and all decks
quote the calibrated range, never the target, as the expectation. A first-cycle reject with
strong reviews feeds the 18-month programme's J1/P3; nothing here is wasted on rejection.

## 10. Definition of done

- [ ] Spine: HELOC × monotone-XGBoost full grid (ablations X1–X2, adversarial distributions, 10 seeds, CIs, effect sizes)
- [ ] Breadth: 4 datasets (E1–E4), 3 model families (E1–E4), 3 product lines
- [ ] Theory: C1 + C2 + coverage theorem + complexity analysis + full-proof appendix + assumption-validation subsection
- [ ] Security: 4-actor threat model, replay/tamper experiments run, residual risks listed
- [ ] X3 scalability curve to 10k simulated users with saturation point
- [ ] X5 human study run with pre-registered analysis, power check, Krippendorff's α
- [ ] Docker + DOI + seeds + `make reproduce` + Artifact Availability section
- [ ] Threats to Validity + Reproducibility Statement sections in the paper
- [ ] Two internal hostile reviews passed; every number traceable to a committed run
