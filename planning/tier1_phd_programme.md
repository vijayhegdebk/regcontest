# RegContest Tier-1 / PhD-Grade Research Programme (12–18 months)

> **SUPERSEDED (2026-07-28):** merged into [`../ieee/ROADMAP.md`](../ieee/ROADMAP.md) (Phases
> 8–11 + gates). Kept as an archived deep-dive reference. All new work happens in `ieee/` only.

**Scope:** everything beyond the 6-week conference-paper upgrade in
[`paper_9plus_plan.md`](paper_9plus_plan.md) (referred to below as **Phase 0 / Paper 1**).
A middle horizon — the 6-month single-paper Tier-1 submission — is planned separately in
[`tier1_6month_roadmap.md`](tier1_6month_roadmap.md); if that route is taken, its output replaces
P1 and Months 0–6 below, and P2–P4 shift accordingly.
This document turns the reviewer's "2–3 further papers" verdict into an executable programme:
four papers + a consolidated journal manuscript, organized as four parallel workstreams.

**Honesty guardrail (project policy, applies here doubly):** no plan makes Tier-1 acceptance
"near-certain" — top venues run 10–20% accept rates and reviewer draw is stochastic. What a plan
*can* do is remove every deficiency a hostile expert can name and produce enough independent
contributions that the programme succeeds even if any single submission fails. Calibrated targets
are in §9. Nothing below is a result until it runs; ⚗ marks items that may fail and have fallbacks.

---

## 1. Programme shape: four papers, four workstreams

| Paper | Working title | Venue class | Months | Built from |
|---|---|---|---|---|
| **P1** | RegContest: Contestability-by-Construction (upgraded conference paper) | Tier-2 IEEE now; feeds everything later | 0–2 | Phase 0 plan |
| **P2** | A Contestability Algebra: Certified Re-Decidable Regions Beyond Monotonicity | Theory-adjacent (SaTML / AAAI / FoRC-style) + mechanization artifact | 3–9 | WS-A |
| **P3** | Contestability at Portfolio Scale: Human Study + Large Semi-Synthetic Evaluation | FAccT / AIES / CHI-adjacent or TDSC | 4–12 | WS-B |
| **P4** | Deploying Contestable Credit Decisions: Pilot / Sandbox Measurements | Industrial track (ICSE-SEIP / KDD-ADS) or regulator report | 9–18 | WS-C |
| **J1** | Journal consolidation (12–16 pp, formal appendix) | IEEE TDSC / TTS, or AI & Law | 12–18 | P1–P4 |

Workstreams: **WS-A Theory & Mechanization**, **WS-B Empirics & Humans**, **WS-C Systems &
Deployment**, **WS-D Literature, Writing & Dissemination**. They run in parallel; gates in §8.

---

## 2. WS-A — Theory & Mechanization (Novelty, Technical → 9+)

### A1. Non-monotone generalization (the centerpiece of P2)

Ranked by how well each mechanism preserves the fail-closed, zero-unsound property:

1. **Exact box-bound propagation over tree ensembles (primary, ⚗ feasibility high).**
   For an axis-aligned GBDT, the min/max of each tree over a feature box is computable exactly by
   leaf-reachability traversal; summing per-tree bounds gives *sound* (conservative) ensemble
   bounds over arbitrary boxes — **no monotonicity assumption at all**. This subsumes the current
   monotone construction (which becomes the special case where bounds are tight along rays) and
   removes A3/A4 from the trust base entirely. Deterministic, keeps zero-unsound. Deliverable:
   `regcontest/boxbounds.py` + soundness proof + tightness study vs. monotone certificates.
2. **Direction-conditional (piecewise-monotone) certificates (secondary).** Split known U-shaped
   features (utilization, inquiries) at turning points; certificates carry the segment. Cheaper
   and tighter than (1) where applicable; N3 from Phase 0 graduates here.
3. **Conformal / probabilistic certificates (tertiary, clearly separated).** For non-tree scorers
   (neural), conformal bounds give *high-probability* soundness — a strictly weaker guarantee
   class. P2 must present this as a labeled degradation (fail-closed → fail-closed-w.h.p.), never
   silently. Lipschitz certificates are dropped for GBDTs (piecewise-constant scores make them
   vacuous); revisit only for smooth models.

### A2. The "contestability algebra" (theory note inside P2)

Formalize re-decidable regions as an algebra: ground objects = certified score intervals over
boxes; operations = join/meet of boxes, interval intersection under refinement, anchoring, and
composition under model-version commitment. Target results (⚗ all):
- **Closure/completeness:** which contestation predicates are decidable from a finite certificate
  set; characterize the closure of the algebra.
- **Completeness under weaker assumptions:** replace global monotonicity with per-box certified
  bounds (A1.1) and prove the sound-or-escalate dichotomy in the general algebra; prove or
  *disprove* lattice completeness (a clean impossibility result is equally publishable — say so).
- **Complexity & memory:** lattice construction cost, certificate storage, and query-time
  re-decision complexity as functions of |F|, lattice size k, ensemble size T·d. The reviewer
  asked for exactly this; it is bookkeeping-hard, not idea-hard.

### A3. Mechanized proofs (Lean 4)

- **Formalize the *upgraded* theorem set** (algebra soundness, anchored-coverage/submodularity,
  leakage bound) — not the original Props 1–2 alone; mechanizing what the review called
  "observations" would buy optics, not substance. Props 1–2 fall out as corollaries.
- Toolchain: Lean 4 + mathlib. Skill risk is real (§10); budget a 3–4 week ramp or recruit a
  collaborator with Lean experience. Fallback (⚗): Isabelle if mathlib gaps block; last resort,
  machine-checked proofs of the core lattice lemmas only, disclosed as partial.
- Deliverable: public `regcontest-lean/` artifact, CI-checked, cited from P2 and J1.

**WS-A exit:** P2 submitted with (i) a general certified-bounds construction that removes the
monotonicity assumption, (ii) an algebraic characterization with at least one
completeness-or-impossibility theorem, (iii) a released mechanization, (iv) complexity analysis.

---

## 3. WS-B — Empirics & Humans (Experiments → 9+; the most critical axis)

### B1. Portfolio-scale dataset (≥50k applications, multiple product lines)

Real bank data is gated on WS-C partnerships; do not block on it. Build a **high-fidelity
semi-synthetic portfolio generator** and label it as such everywhere:
- Seed marginals/correlations from public data (HELOC, German, Lending Club accepts+rejects),
  fit copulas per product line (unsecured personal, HELOC-like, card), inject controlled drift
  seasons and adversarial contestation traffic. Target: 50–100k applications, 3 product lines.
- Deliverable: `regcontest/portfolio_gen.py` + data card + generator released with seeds (this is
  itself a citable artifact — no public contestation-traffic benchmark exists).
- If WS-C lands real data, the generator becomes the validation twin, not wasted work.

### B2. E7 expert-panel study, done properly

- **Power analysis first:** define primary outcome (e.g., panel agreement that served contestation
  answers are correct/actionable vs. reason-code control), target effect size from Phase-0 pilot
  panel (n=5–8 acts as the pilot), compute n for 80% power — expect n≈20–40 raters; recruit
  credit-risk/compliance practitioners + finance faculty (guide's and Great Learning network).
- **Inter-rater reliability:** Krippendorff's α (report with CI); pre-registered analysis plan
  (already drafted per Phase-2 docs — execute, don't rewrite).
- University ethics/IRB clearance before first session; consent + anonymization documented.
- Deliverable: the P3 human-study section; materials + anonymized responses in the artifact.

### B3. Ablation suite (full factorial where feasible, ⚗ compute is modest)

Axes: lattice size k × certificate placement (greedy/uniform) × feature regime (monotone /
piecewise / general box-bounds) × drift severity (none/mild/regime-change) × contestation
distribution (random/self-interested/binary-search adversary). Report escalation rate, unsound
count (must stay 0 for deterministic modes), answer latency, and bound tightness per cell, 10
seeds + CIs each. Deliverable: one reproducible `make ablations` target; heatmap figures.

### B4. Baselines: strong and fair

- Public recourse methods via one harness: **DiCE, FACE, Growing Spheres** (CARLA benchmark
  library wraps all three — use it rather than reimplementing). Score on validity, actionability,
  validity-under-drift, verifiability, SLA-attachability — and let baselines win the cells they
  win.
- **"Industrial baseline":** honesty constraint — real vendor adverse-action stacks are not
  publicly runnable. Implement the *documented behavior* (FCRA reason codes + manual-review queue
  simulation with published SLA distributions), label it "industrial-practice proxy," and say
  explicitly no vendor system was run. Never imply otherwise.
- Statistics: CIs + effect sizes (Cliff's δ or Cohen's h for rates) + Holm-corrected tests for
  every claim in P3. A claims-to-evidence table in the appendix (extends the Phase-1
  `claims-status.md` discipline into the paper itself).

### B5. Load testing at realistic concurrency

100–500 concurrent users via existing `scripts/locustfile.py`; requires multi-worker deployment
(uvicorn/gunicorn workers behind nginx or equivalent) — currently single-process, so WS-C item
C1 is a dependency. Traffic mix: decisions + contestations + verifications at ratios from B1
generator. Report p50/p95/p99 vs. concurrency, saturation point, and artifact-signing throughput.

**WS-B exit:** P3 submitted with powered human study (n from power analysis, α reported), 50k+
portfolio evaluation, full ablation grid, three public baselines + labeled industrial proxy, and
effect sizes on every headline claim.

---

## 4. WS-C — Systems & Deployment (Impact → 9+; longest pole, start outreach in week 1)

### C1. Production-grade reference implementation

Harden the vertical slice into an adoptable reference: multi-worker service, key rotation,
artifact store with retention policy, verifier CLI as a standalone `pip install regcontest-verify`,
versioned artifact schema, conformance test suite. This is what "other institutions can adopt"
means concretely — and B5 depends on it. Apache-2.0 or MIT license decision with guide.

### C2. Pilot / regulatory sandbox (⚗ highest-risk item in the programme)

Three tracks in parallel, any one success suffices:
1. **RBI Regulatory Sandbox / fintech route (India):** RBI cohort applications via a fintech
   partner (LOS/LMS vendors are realistic partners — they own the integration point). Guide +
   Great Learning industry network is the door-opener; first outreach emails in week 1.
2. **Bank innovation-lab pilot:** shadow-mode deployment (RegContest co-emits artifacts alongside
   the incumbent stack; no customer-facing change) — dramatically lowers the bank's risk and is
   the realistic ask.
3. **Regulator-adjacent route:** present to a supervisory-tech (suptech) team or a body like the
   CFPB tech office / ECB equivalent as a *verifiability* tool; a written evaluation letter is a
   citable outcome even without deployment.
- **Fallback (must be decided at the Month-9 gate, §8):** high-fidelity production simulation on
  the B1 portfolio with C1 infrastructure at realistic load and drift — an honest, labeled
  substitute; P4 becomes a measurement-under-simulation paper. Weaker, still publishable.

### C3. Operational metrics (only measurable given C2 or the fallback)

Human-review cost reduction (escalations avoided × loaded review cost), time-to-resolution
distributions (auto vs. escalated), drift-event handling latency, verifier adoption friction.
Pre-register the metric definitions *before* the pilot starts so results can't be cherry-picked.

**WS-C exit:** P4 submitted from pilot data (best case) or labeled simulation (fallback);
reference implementation released with conformance suite.

---

## 5. WS-D — Literature, Writing & Dissemination (Literature, Writing → 9+)

- **Related-work expansion to survey depth (~2 pages in J1):** the five strands from Phase 0
  *plus* legal scholarship (Art. 22 debate, US adverse-action doctrine, due-process/contestable-AI
  law literature — Kaminski, Citron & Pasquale), **SR 11-7 and ECB TRIM/model-risk-management
  literature** (positions RegContest inside bank MRM practice, which no recourse paper does), and
  the full recourse survey lineage (Karimi et al. survey onward).
- **Concurrent-systems watch:** standing task — quarterly sweep for 2025–2026 systems claiming
  runtime contestability or decision-time evidence emission; position against the strongest, not
  the weakest. Log kept in `planning/related-systems-watch.md` (create at first sweep).
- **J1 manuscript:** 12–16 pages, formal appendix carrying full proofs + Lean pointers, vector
  figures regenerated at journal quality (`scripts/build_conference_paper_figures.py` extended),
  professional copy-edit pass budgeted before submission.
- Dissemination: arXiv each paper on submission; talk deck per paper (deck tooling already in
  `scripts/build_*_deck.js`); artifact badges wherever offered.

---

## 6. Additional domains (Novelty/generality; feeds P3 and J1)

Two new high-stakes domains, chosen so data actually exists:

| Domain | Contestation flavor | Data path |
|---|---|---|
| **Insurance underwriting** | Applicant contests rating class / declination | Public: Prudential life-underwriting (Kaggle), French motor (freMTPL2); semi-synthetic via B1 generator |
| **AML alert disposition** | *Internal* contestability: analyst/QA contests an alert closure — different stakeholder, same artifact mechanics; strong generality evidence | Synthetic AML: IBM AMLSim, SAML-D — verify licenses before bundling |

Deliverable per domain: feature map with monotone/piecewise/general regime labels, E1–E4
replication, one domain-specific regulation mapping (insurance: rate-filing/actuarial fairness;
AML: BSA/FATF audit trail). Effort ≈ 3 weeks each once B1 harness exists. The AML case also
demonstrates the artifact serving a *non-customer* contestant — worth a subsection in J1.

---

## 7. Timeline (months, parallel; E7 recruiting and C2 outreach start immediately)

```
M0–2   P1 upgrade & submit (Phase 0 plan) ── C2 outreach begins ── E7 pilot panel (n=5–8)
M3–6   A1 box-bounds + A2 algebra ── B1 generator ── B2 power analysis + IRB ── C1 hardening
M6–9   A3 Lean artifact ── B3 ablations + B4 baselines ── B5 load test ── domain #1 (insurance)
M9     ── GATE: pilot secured? (§8) ──
M9–12  P2 submit ── B2 full study runs ── domain #2 (AML) ── C2 pilot shadow-mode (or fallback)
M12–15 P3 submit ── C3 operational metrics ── J1 drafting
M15–18 P4 submit ── J1 submit ── thesis assembly from P1–P4
```

## 8. Decision gates (pre-committed, to prevent sunk-cost drift)

| Gate | When | Question | If NO |
|---|---|---|---|
| G1 | M3 | Box-bound soundness (A1.1) proven + prototype tight enough to be useful (bounds conclusive on ≥50% of monotone-case contestations)? | P2 pivots to piecewise-monotone + algebra-over-monotone only; still publishable |
| G2 | M6 | Lean ramp producing? (core lattice lemma mechanized) | Drop to partial mechanization, disclose; do not let A3 eat WS-A |
| G3 | M9 | Any C2 track has a signed commitment? | Trigger fallback: P4 = simulation-measurement paper; stop pilot outreach spend |
| G4 | M12 | E7 full study n reached? | Report with achieved power, widen CIs, disclose — never pad n post-hoc |

## 9. Calibrated outcomes (what "success" honestly looks like)

- **P1:** Tier-2 accept 75–80% (per Phase-0 plan).
- **P2:** Tier-1/theory-adjacent accept 40–55% first cycle; >70% within two cycles if G1 passes —
  the box-bounds generalization is the single highest-leverage novelty item in the programme.
- **P3:** FAccT/AIES-class 45–60% with the powered human study (the run study is the
  differentiator; most systems papers there have none).
- **P4:** near-certain *somewhere* (industrial tracks value honest pilots/simulations); the value
  is the evidence it feeds J1 and the thesis, not the venue.
- **J1:** Transactions-class 50–65% after P1–P3 exist (the review's stated bar — "real theory or
  real-world validation" — is met on both sides by then).
- **PhD-grade:** with P1 + P2 + P3 published and P4/J1 in pipeline, this meets the standard
  "three publishable contributions + coherent programme" doctoral bar. That claim is defensible;
  "near-certain Tier-1" as a blanket promise is not, and this document deliberately does not make it.

## 10. Resources, risks, and what this costs

- **People:** this is no longer a solo M.Tech-scale effort. Needed: guide as co-author/door-opener
  (pilot outreach, panel recruiting), ideally one collaborator with Lean/mathlib experience
  (A3), and ethics-board engagement (B2). Decide early whether this programme is a PhD enrollment
  (it is shaped like one — P1–P4 map to thesis chapters) or a funded research collaboration.
- **Compute:** modest — largest job is the ablation grid (B3), CPU-parallel, days not weeks.
- **Money:** copy-edit pass, conference travel, possible participant compensation for B2 —
  budget explicitly with the guide; participant payment affects IRB terms.
- **Top three risks:** (1) C2 partnership never lands → G3 fallback exists, P4 degrades gracefully;
  (2) A1 box bounds too loose in practice → G1 pivot preserves P2; (3) calendar — E7 full study
  and pilot are *calendar*-bound, not effort-bound, which is why both start in week 1.

## 11. Definition of done (programme level)

- [ ] P1 accepted (any Tier-2+ venue)
- [ ] A1 general certified-bounds construction proven, implemented, measured against monotone case
- [ ] A2 algebra with ≥1 completeness-or-impossibility theorem; A3 Lean artifact public
- [ ] B1 generator + data card released; B2 powered E7 study run and reported with α and effect sizes
- [ ] B3 full ablation grid + B4 three public baselines + labeled industrial proxy + B5 load curves
- [ ] C1 reference implementation released with conformance suite; C2 pilot **or** declared fallback executed with pre-registered metrics
- [ ] Two additional domains replicated (insurance, AML)
- [ ] J1 submitted; every number in every paper traceable to a committed, seeded run
- [ ] Honesty audit against `claims-status.md` discipline passes on every manuscript
