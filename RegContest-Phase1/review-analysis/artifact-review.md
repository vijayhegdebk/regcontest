# Artifact Review Report — RegContest Phase-1

**Reviewer roles:** M.Tech Supervisor · PES Reviewer · Great Learning Reviewer · Thesis Examiner · Research Architect
**Date of review:** 2026-06-06
**Scope:** every artifact currently present in the repository, reviewed against the uploaded PES + Great Learning guidelines and against internal consistency.

> Method: each artifact is summarised (purpose), mined (key information), then checked for overlaps, contradictions, weaknesses, missing content, and the reviewer concerns it would attract. Nothing below assumes content that is not present in the repository.

---

## A. Inventory of reviewed artifacts

| # | Artifact | Path | Type |
|---|---|---|---|
| 1 | PES M.Tech WE Project Guidelines | `guidelines/PES MTech WE Project Guidelines.docx.pdf` | Governing requirement |
| 2 | GL Individual Project Process | `guidelines/Brief Explanation…docx` | Governing requirement |
| 3 | Project Brief | `planning/project_brief.md` | Scope source-of-truth |
| 4 | 24-Week Plan | `planning/24_week_plan.md` | Plan |
| 5 | Premortem | `planning/premortem.md` | Risk register |
| 6 | Phase-1 Submission Plan | `planning/phase1_submission_plan.md` | Design + critique (authored in prior session) |
| 7 | Related Work | `paper/references/related_work.md` | Literature source-of-truth |
| 8 | Artifact Schema v0.1 | `design/schemas/contestability_artifact_v0_1.md` | Design spec |
| 9 | RBI §6 Mapping | `design/regulatory/rbi_dl_section_6_mapping.md` | Regulatory mapping |
| 10 | Architecture | `design/architecture/RegContest_Architecture.{html,drawio}` | Design figure |
| 11 | Zeroth Review Deck | `presentations/zeroth_review/…pdf/pptx` | Review artifact (delivered) |
| 12 | First Review Deck | `presentations/first_review/…pdf/pptx` | Review artifact |
| 13 | Workspace UI (portal) | `portal/*.jsx` | Demonstration mock (in progress) |

---

## B. Per-artifact review

### 1. PES M.Tech WE Project Guidelines (governing)
**Purpose.** Defines minimum degree requirements, evaluation weightages (400 marks: 240 internal + 160 external/viva), the four Phase-1 reviews (Zeroth/First/Second/Third) with explicit per-review deliverables, the 50%-internal gate, mandatory demonstration, weekly guide meetings, and the publication requirement.
**Key information extracted.** Phase-1 review deliverable table (the binding rubric); demo is mandatory; report must be guide + HoD signed; if <50% internal, cannot submit; publication in peer-reviewed venue required.
**Weakness for this project.** The rubric assumes incremental code delivery (30→80→100%) across reviews; a design-heavy, theory-bearing project like RegContest must map its non-code research output (the theorem) onto a rubric that does not explicitly reward it.
**Reviewer concern this creates.** "Where is your 30%/80%/100% code at each review?" — must be pre-empted (see compliance matrix).

### 2. GL Individual Project Process (governing)
**Purpose.** Operational cadence: internal reviews every alternate week, a mandatory guidance call between reviews, ESA by two GL panel members, ESA PPT (Olympus template) + code walkthrough/demo, Overleaf-maintained report.
**Key information extracted.** **Critical line:** "In the first Phase, the student works on the chosen *base paper* and by the end of Phase 1… should at least be able to completely/partially *replicate* the same/similar results as that of the chosen base paper." Phase-2 is the novelty phase.
**Weakness for this project.** RegContest is a *synthesis with an original theorem*, not a single-base-paper replication. The process model does not natively fit.
**Reviewer concern.** "What is your base paper, and have you replicated its results?" — must be answered by designating base works (see gap analysis and compliance matrix).
**Contradiction with project framing.** The brief/plan treat novelty as present in Phase-1 (the theorem); the GL process expects novelty in Phase-2. This is a *framing* mismatch to manage, not a defect.

### 3. Project Brief (scope source-of-truth)
**Purpose.** One-page canonical statement: problem, gap, core claim, four-part artifact, v1 scope, v2 vision, non-goals, working name.
**Key information.** v1 = one use case (personal loan), one regulation (RBI DL §6), sub-100ms overhead target, formal soundness statement, OSS, workshop paper, internal UI, second mock manifest.
**Strength.** Exceptionally clear scope boundaries and explicit non-goals (not a new XAI technique; not a human-reviewer replacement; not a regulatory-authority claim).
**Weakness.** States the soundness theorem in the **circular form** (re-decision "consistent with what M would have returned… without re-invoking M") without characterising the region over which this is non-trivially true.
**Reviewer concern.** Circularity (the existential critique — see §C).

### 4. 24-Week Plan
**Purpose.** Four gated phases, effort budget (600h), decision rules, scope guards.
**Strength.** Gates are explicit and falsifiable; scope-creep guard names v2 deferrals.
**Weakness.** The plan's "Phase 1" (weeks 1–4) is *internal* naming and collides with PES "Phase-1" (the whole semester). Risk of terminology confusion in reviews.
**Missing.** No explicit mapping from the four *internal* phases to the four *PES reviews* (Zeroth/First/Second/Third). (Now supplied in `phase1_submission_plan.md §10.17` and the compliance matrix here.)

### 5. Premortem
**Purpose.** Ten failure modes + mitigations; Sunday review ritual.
**Strength.** Failure mode #5 ("committee doesn't accept artifact as research") and #2 ("agentic collapses into LLM-with-prompts") directly anticipate the two hardest reviewer attacks.
**Weakness.** Mitigation for #5 is "have a soundness theorem ready" — but the theorem as stated is circular, so the mitigation is currently *unfulfilled*. The premortem does not flag the circularity itself.

### 6. Phase-1 Submission Plan (authored prior session)
**Purpose.** Full Phase-1 design + aggressive committee critique + the de-circularisation (monotone) fix + reviewer simulation + approval assessment.
**Strength.** Contains the corrected, non-trivial theorem (region soundness + escalation completeness via monotone policy predicates + monotonicity-constrained model). This is the most important document in the repository for defensibility.
**Weakness / risk.** Its corrected theorem is **not yet reflected in the decks, the brief, or the schema** — creating the inconsistency in §C.1.

### 7. Related Work
**Purpose.** Tiered literature with a comparison table; source-of-truth for the paper's related-work section.
**Strength.** Citations marked independently verified; clean positioning table.
**Weakness.** Author-year for some Tier-1/2 entries is incomplete (e.g., CAS, GaaS author lists); a few arXiv IDs are future-dated (2026 ids), which an examiner may query — confirm each resolves.
**Action.** Lock a complete, style-consistent reference list (done in `phase1-report/references.md`).

### 8. Artifact Schema v0.1
**Purpose.** The central data structure; field-by-field spec with example JSON; soundness invariant; open questions for v0.2.
**Strength.** Regulation mapping is *in* the artifact; signature + content-addressing; explicit "locked at Week 4" discipline.
**Weakness.** (a) Soundness invariant restated in circular form (same as brief). (b) `inputs` PII handling deferred — a banking reviewer will probe DPDP compliance. (c) `confidence` on counterfactuals is undefined operationally (what distribution?).
**Reviewer concern.** "How is `temporal_validity` computed?" and "how is `confidence` calibrated?" — currently unspecified.

### 9. RBI §6 Mapping
**Purpose.** Clause-by-clause mapping of RBI Digital Lending §6 to artifact fields, enforced in code at three points.
**Strength.** This is the project's strongest *applied* asset — concrete, defensible, and enforced (not cosmetic). Directly neutralises Premortem #6.
**Weakness.** Joint-application and re-application cases deferred; §6 clause numbering is the document's own, not a verified quote of the RBI text — examiner may ask for exact citation.
**Action.** Verify clause numbers against the official RBI PDF before ESA.

### 10. Architecture (HTML + draw.io)
**Purpose.** Seven-layer system diagram.
**Strength.** Exists in two formats; matches the serving/training/re-decisioning pipelines in the First Review deck.
**Weakness.** "Seven-layer" naming vs the eight-component decomposition in `phase1_submission_plan.md §5` — reconcile the component count and names across all artifacts (see §C.2).

### 11. Zeroth Review Deck (delivered)
**Purpose.** Topic approval: problem, what's being built, worked example, why it matters, positioning, explainability-vs-contestability, plan, the ask.
**Strength.** Crisp narrative; the worked example (CIBIL 720, FOIR 52% > 50%) is concrete and on-domain; positioning table mirrors related-work.
**Weakness.** Title sub-line "for **Agentic** Banking Decisions" overclaims — v1 is a single XGBoost model, not an agentic system (Premortem #2 materialising in the title itself).
**Reviewer concern.** "Where is the agency?"

### 12. First Review Deck
**Purpose.** Operational substrate: data, training pipeline, serving pipeline, re-decisioning, tech stack, evaluation, honest status split.
**Strength.** Excellent honesty discipline — latency numbers explicitly "budgets, not measurements"; soundness "100%" labelled a success criterion; a dedicated "what works / in progress / planned" slide.
**Weakness (critical).** Slide 7 states the soundness theorem in the **circular formulation** and asserts the proof "reduces to tree completeness and tree faithfulness" — this is the trivial claim, not the corrected region-based one. **The deck contradicts `phase1_submission_plan.md`.**
**Weakness (compliance).** Status slide shows schema lock, Pydantic, dataset generator, policy bundle all *in progress*; no functional decisioning code exists. The First Review rubric nominally expects 30% code.
**Reviewer concern.** Circularity + "30% code?".

### 13. Workspace UI (portal/*.jsx)
**Purpose.** Demonstration mock of the MRM cockpit (decisions, artifact, contestation, policies, drift, manifests, command, docs pages).
**Strength.** Gives an early, tangible demo surface; counts toward "internal UI for demonstration" deliverable.
**Weakness.** It is a *mock* (front-end with mock data), not wired to a real decisioning backend. Must not be presented as functional code that produces artifacts.
**Reviewer concern.** "Is this UI backed by a real runtime, or is it a clickable mock?" — answer honestly.

---

## C. Cross-artifact findings

### C.1 Contradiction (HIGH): two different soundness theorems coexist
- **Circular form** appears in: project brief, schema v0.1, Zeroth deck (implicit), **First Review deck slide 7**.
- **Corrected (region-based, monotone) form** appears in: `phase1_submission_plan.md §3.3, §9`.
These are materially different claims. The circular form is trivially true and says nothing; the corrected form is the actual research contribution. **An examiner reading the deck and then the plan will see the project contradicting itself.** This is the #1 item to fix.
**Action:** propagate the corrected theorem into the brief, schema (as v0.2 note), and especially the decks; retire the circular wording everywhere.

### C.2 Inconsistency (MEDIUM): component/layer count drifts
"Seven layers" (architecture, status slide) vs "eight components" (`phase1_submission_plan §5`) vs the deck's pipeline-stage view. Not wrong, but inconsistent vocabulary. **Action:** adopt one canonical component list across report, decks, and architecture figure.

### C.3 Overclaim (MEDIUM): "agentic" in titles/framing
Zeroth deck title and brief lean on "agentic." v1 governs a single model. **Action:** reframe as "contestability infrastructure for AI banking decisions (agentic-ready)"; reserve agentic claims for v2 motivation.

### C.4 Overlap (LOW, benign): planning docs vs phase1_submission_plan
`phase1_submission_plan.md` re-states content from brief/plan/premortem. This is intended consolidation, not duplication to remove. Keep brief as scope source-of-truth; keep plan as the design+critique document.

### C.5 Missing content (across artifacts)
- Operational definitions for `temporal_validity` and counterfactual `confidence`.
- PII / DPDP handling for `inputs` (deferred but a banking reviewer will ask).
- Explicit base-paper designation for the GL replication requirement.
- A written mapping from internal phases → PES reviews (now added).
- Monotonic-constraint training decision (needed to make the theorem true) — absent from the First Review deck's training pipeline.

---

## D. Severity-ranked action list (carried into gap-analysis + approval-readiness)

| Rank | Finding | Severity | Owner action |
|---|---|---|---|
| 1 | Two contradictory soundness theorems (C.1) | HIGH | Adopt region-based theorem everywhere; update decks |
| 2 | No functional decisioning code vs rubric expectation | HIGH | Front-load schema+`/decide` slice; present honest split |
| 3 | No base paper designated (GL replication) | HIGH | Designate CAS + Sudjianto 2026 as base works |
| 4 | "Agentic" overclaim in titles | MEDIUM | Reframe as agentic-ready |
| 5 | Monotonic training absent (theorem prerequisite) | MEDIUM | Add monotone constraints to training config |
| 6 | Component/layer vocabulary drift | MEDIUM | Canonicalise component list |
| 7 | Undefined `temporal_validity`/`confidence` | MEDIUM | Specify in schema v0.2 notes |
| 8 | PII/DPDP handling deferred | LOW-MED | State explicit deferral + interim hashing |
| 9 | Reference list incomplete/future-dated ids | LOW | Verify + lock reference list |

This report feeds `requirement-matrix.md`, `compliance-matrix.md`, `gap-analysis.md`, and `approval-readiness.md`.
