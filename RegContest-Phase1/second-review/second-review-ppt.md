# Second Review — Slide Deck (content)

**Maps to PES Second-Review deliverables:** Title & Abstract · Detailed Algorithm Design · Contribution of the candidate · Results obtained (intermediate) · References · (80% code).
**Format:** markdown slide content; port into the deck builder (`scripts/build_zeroth_review_deck.js` style) or PPTX. One `##` = one slide.

> Design principle inherited from the existing decks: every quantitative figure is labelled a **budget/target**, not a measurement, until E1/E3a/E5 are run.

---

## Slide 1 — Title
**RegContest — Second Review**
Contestability-by-Construction for Regulated Banking AI
*Detailed algorithm design · candidate contribution · first intermediate results*
Phase-1 · Building on the approved operational substrate · 2026

## Slide 2 — Abstract (30s orientation)
Every AI loan decision co-emits a signed **contestability artifact**; a **re-decisioning runtime** serves a customer's re-decision from that artifact **without re-invoking the model**, and we now characterise *exactly when* that is provably sound. This review presents the detailed algorithms, the candidate's contribution, and the first measured results.

## Slide 3 — Since the First Review
| First-review open point | Status now |
|---|---|
| Soundness stated informally (circular) | **Reformulated** as region-based soundness + escalation completeness |
| Algorithms high-level | **Detailed** (7 algorithms, invariants, complexity) |
| No code | Vertical slice `/decide` → signed artifact ‹status› |
| No results | First intermediate results: E1, E3a, E5 ‹status› |

## Slide 4 — The corrected soundness story (the key slide)
**Old (retired):** "re-decision is sound because the tree stores M's response." → circular.
**New:** define the **re-decidable region** R(A). Inside it, monotone policy + a **monotonicity-constrained** model make the outcome *analytically known* — no model re-query. Outside it, the runtime **escalates** (proven).
→ Two theorems: **soundness on R(A)** + **completeness of escalation**.

## Slide 5 — Detailed algorithm design (overview)
Decision → Assembler(completeness gate + RBI §6 gate + sign) → {Counterfactuals, Appeal path, Derivation tree} → Re-decisioning(region test → decide | escalate) → Validation.
*(Reference `detailed-algorithm-design.md`; show Algorithm 6 in full on next slide.)*

## Slide 6 — Algorithm 6: Re-Decisioning Runtime (shown in full)
```
verify(A); x' = apply(A.inputs, changes)
for f in changes: if f∉F_μ or sign≠μ[f]: ESCALATE
policy' = reeval_monotone(...); if HARD violated: REJECTED (sound)
if monotone_score_clears_cutoff: APPROVED (sound, no model)  else ESCALATE
```
This is what makes "no model re-query" *true and non-trivial*.

## Slide 7 — Candidate contribution
**Research:** by-construction artifact (RC1) · region soundness + escalation (RC2) · completeness-bearing derivation tree (RC3) · RBI §6 binding-in-code (RC4).
**Engineering (reused):** DiCE · OPA/Rego · Ed25519 · FastAPI · XGBoost.
**Base-paper framing:** CAS + Sudjianto 2026 reproduced as baselines; RegContest is the delta.

## Slide 8 — Intermediate results: E1 overhead
| | Model-only | +Artifact | Overhead | Target |
|---|---|---|---|---|
| p95 (ms) | ‹measure› | ‹measure› | ‹measure› | <100 ms |
*Distribution + hardware reported; reproducible via `make eval`.*

## Slide 9 — Intermediate results: E3a soundness + E5 §6 coverage
- **E3a:** ‹n› inside-region contestations; agreement with full-pipeline oracle = ‹measure› (target 100%).
- **E5:** RBI §6 clause→field coverage = ‹measure› (target 100%, zero empty required fields).

## Slide 10 — Honest status split (80% code milestone)
**Works:** ‹modules implemented›. **In progress:** ‹›. **Remaining for Third Review:** E2/E4/E6, model comparison, demo, journal draft.

## Slide 11 — Risks & mitigations (live)
Circularity → fixed (region theorem). Code slippage → de-scope card manifest + ZKP. Synthetic-only → external-validity check (German/Home Credit). Scoop → arXiv @ Month 4.

## Slide 12 — References
CAS 2506.01662 · Sudjianto 2026 (SSRN 6567199) · Wang 2025 (2508.03858) · Mavračić 2025 (2510.24383) · Toni 2024 (2405.10729) · Toni 2025 (FAccT 10.1145/3715275.3732008) · DiCE (Mothilal 2020) · RBI Digital Lending Guidelines §6 · EU AI Act Arts 14/86. *(Full list: `phase1-report/references.md`.)*

## Slide 13 — The ask
Endorse the corrected soundness formulation · confirm intermediate results are on track · flag blind spots before the Third Review build push.
