# Novelty Defence

A focused brief for the single hardest line of questioning: *"Is this actually novel, or is it integration?"* Use this to rehearse the novelty argument until it is reflexive.

---

## 1. The one-sentence novelty claim
A decision-time contestability artifact from which a re-decision is **provably sound over a characterised region without re-invoking the model**, with **proven escalation** outside that region — a runtime *mechanism*, not a post-hoc score or a bank-only audit record.

## 2. Novelty decomposed (what is genuinely new)
- **N1 — By-construction contestability as a runtime mechanism.** Prior art either measures contestability post-hoc (CAS) or audits decisions for the bank (Sudjianto 2026; MI9). None *emits* a customer-facing, regulation-bound artifact at decision time.
- **N2 — The re-decidable-region soundness framework.** The precise characterisation of when a model-free re-decision is provably correct — via monotone hard-policy predicates and a monotonicity-constrained model — plus completeness of escalation. This is the formal kernel.
- **N3 — A completeness-bearing typed derivation tree.** A constrained computational-argumentation structure with a checkable input-completeness property, narrow enough to carry the proof.

## 3. What is *not* claimed as novel (say this proactively)
Counterfactual generation (DiCE), policy evaluation (OPA), signing (Ed25519), gradient boosting (XGBoost) — all reused. The novelty is the *composition into a sound runtime mechanism* and the *theorem*, not the parts.

## 4. The circularity rebuttal (the decisive exchange)
*Examiner:* "Replaying a stored counterfactual is trivially model-free — your soundness says nothing."
*You:* "Correct for stored points — which is why we define soundness over a *region*, not points. Hard credit predicates are monotone thresholds, so their truth is known analytically over an interval; a monotonicity-constrained model has a fixed response direction, so the outcome over a continuum of approval-direction changes is determinable from the artifact alone. Outside that region we escalate, and we prove escalation is complete. The theorem is therefore non-trivial *and* true."

## 5. Engineering-vs-research rebuttal
*Examiner:* "This is good engineering, not research."
*You:* "The engineering is deliberately boring. The research is two theorems (soundness on the region; completeness of escalation) and the structural property they rest on (derivation-tree completeness). An M.Tech contribution is one formal result defended properly — we have that, plus an applied result (mechanical satisfiability of RBI §6)."

## 6. Novelty against each closest competitor
- **vs CAS:** CAS rates; RegContest enacts and re-decides. Different category; we use CAS as a baseline.
- **vs Sudjianto 2026 / MI9:** they audit for the bank; RegContest adds the customer-side artifact and a sound re-decision.
- **vs Toni 2024/2025:** they argue contestability needs argumentation and that recourse can expire; we instantiate a constrained argumentation structure in finance and encode temporal validity.
- **vs DiCE/recourse:** technique vs mechanism — we consume the technique, we don't replace it.

## 7. Honest novelty boundary (what would *reduce* the novelty)
If monotone training were dropped, N2 collapses to a trivial claim — so it is non-negotiable. If the region were claimed to cover *all* contestations, the claim would be false — so we claim only `R(A)` and escalate elsewhere. Stating these boundaries *strengthens* the defence.

## 8. The 30-second version (memorise)
"Everyone else either measures contestability after the fact or audits decisions for the bank. We make every decision carry a signed artifact and we serve a *provably correct* re-decision from it without re-running the model — for a region we characterise precisely, escalating everywhere else. The components are off-the-shelf; the mechanism and the soundness theorem are the contribution."
