# Thesis Defence — Master Preparation

The single document to read the night before any review or the ESA. It sequences the whole defence, names the three questions that decide the outcome, and gives the closing argument.

---

## 1. The 90-second opening (say this unprompted)
"RegContest makes AI banking decisions contestable *in mechanism*, not just in law. Every decision co-emits a signed contestability artifact; a re-decisioning runtime serves a customer's re-decision from that artifact **without re-running the model**, and we prove exactly when that is sound — over a region defined by monotone policy predicates and a monotonicity-constrained model — escalating everywhere else. We bind the artifact to RBI Digital Lending §6 and enforce it in code. The components are deliberately off-the-shelf; the contribution is the mechanism and the soundness theorem."

## 2. The three questions that decide the outcome
1. **"Is the soundness theorem trivial/circular?"** → §4 below + `novelty-defense.md` §4. *This is the existential one.*
2. **"Is this research or engineering?"** → `novelty-defense.md` §5; lead with the theorem.
3. **"Where is the agentic system / where is the code?"** → reframe as agentic-ready infrastructure; show the `/decide` slice and the model-free `redecision/` module.

Win these three and the defence is won.

## 3. Map of the defence (where everything lives)
- Problem/gap → `phase1-report/introduction.md`, `research-gap.md`.
- Contribution → `second-review/candidate-contribution.md`, `novelty-defense.md`.
- Theorem → `phase1-report/algorithms.md` §6.4, `journal-draft/methodology.md` §3.5.
- Architecture → `phase1-report/architecture.md`.
- Results/eval → `third-review/*`.
- Compliance → `review-analysis/compliance-matrix.md`.
- Per-reviewer Qs → `reviewer-preparation/*`.

## 4. The soundness theorem, defended in layers
- **Layer 1 (claim):** inside `R(A)`, the runtime returns exactly `Π(x′)` with no model call; outside `R(A)`, it escalates.
- **Layer 2 (why non-trivial):** `R(A)` is a continuum (a monotone region), not the stored counterfactual points; the answer over that continuum is analytic.
- **Layer 3 (assumptions):** completeness (A1), monotone hard predicates (A2), monotone-trained model (A3, grid-verified), monotone decision rule (A4).
- **Layer 4 (honest boundary):** soundness is conditional on A1–A4; the region is a subset, so escalation is non-trivial and *measured*; monotonicity is verified, not symbolically proven.

## 5. The limitations to volunteer (volunteering them builds trust)
- Synthetic data (disclosed methodology; cross-checked on public data).
- Conditional soundness; non-trivial escalation rate.
- Single-node performance only.
- PII/DPDP handling deferred to v0.2.
- Recourse-quality assessment involves rater judgement.
- Not agentic in v1; not a regulatory-acceptance claim.

## 6. The reframes that defuse the easy attacks
| Attack | Reframe |
|---|---|
| "Just DiCE + OPA" | "Boring components, novel composition + theorem." |
| "Circular soundness" | "Region-based, with proven escalation." |
| "Where's the agent?" | "Infrastructure agentic systems will need; v1 single model." |
| "Synthetic data" | "Mechanism evaluation; disclosed + cross-checked; no production claim." |
| "No code yet" | "Honest works/in-progress/planned split; vertical slice runs." |
| "Model comparison?" | "Not a credit-model contribution; judged on overhead/soundness/coverage/recourse." |

## 7. What to physically demonstrate (if a live system exists)
A REJECT with its artifact; a verify; an inside-region contestation that flips to APPROVE *with no model call* (show the latency print and the absence of a model import); an outside-region contestation that ESCALATES. These four moments are the thesis made tangible.

## 8. The closing argument (memorise)
"The legal right to contest an AI decision has outrun the technical means to exercise it. RegContest supplies the missing means: a decision-time artifact and a re-decisioning runtime that is provably sound where it acts and provably cautious where it does not. It fills an empty cell between bank-side governance and post-hoc contestability measurement, it is bound to a real regulation and enforced in code, and it is reproducible from a fresh clone. Phase-1 establishes the mechanism and the proof; Phase-2 enlarges the region, adds drift detection, and publishes."

## 9. Night-before checklist
- [ ] Can recite the 90-second opening and the 30-second novelty version.
- [ ] Can state Theorem 1 + assumptions without notes.
- [ ] Can answer the three deciding questions cold.
- [ ] Demo (or screencast) ready; latency print visible.
- [ ] Meeting log, Overleaf report, references verified.
- [ ] Soundness wording is region-based everywhere (no circular phrasing left in any slide).
