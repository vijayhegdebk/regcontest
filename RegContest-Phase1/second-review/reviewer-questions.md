# Second Review — Anticipated Reviewer Questions & Answers

Scoped to what the Second Review evaluates: detailed algorithms, candidate contribution, intermediate results. Each Q has a *short answer* (say this) and a *backup* (if pressed). Cross-references to deeper prep in `reviewer-preparation/`.

---

## On the algorithms

**Q1. Your soundness claim looked circular at the First Review — what changed?**
*Short:* We reformulated it over a re-decidable *region*. Inside it, monotone policy predicates and a monotonicity-constrained model make the outcome analytically known without re-querying the model; outside it we escalate, and that escalation is provably complete.
*Backup:* See Algorithm 6 — three checks: region membership, monotone policy re-eval, monotone cutoff clearance. The old claim rested on "the tree stores M's answer," which is trivial; the new one rests on monotonicity.

**Q2. Why monotonic constraints — don't they hurt accuracy?**
*Short:* They cost a little accuracy but buy a *true* soundness theorem and are domain-justified (higher income / lower EMI / higher CIBIL should never reduce approval odds). We report the accuracy trade-off honestly.
*Backup:* XGBoost supports per-feature monotone constraints natively; we verify monotonicity on a held-out grid.

**Q3. What exactly is in the re-decidable region, and how big is it?**
*Short:* Changes to monotone, approval-direction features covered by the artifact. Its size determines the escalation rate, which we *measure* (E4), not assume.
*Backup:* A small region is acceptable — conservative soundness is the safety property; we'd rather escalate than auto-decide wrongly.

**Q4. How are `confidence` and `temporal_validity` computed?**
*Short:* `confidence` = calibrated probability gap to the cutoff at the counterfactual; `temporal_validity` = drift-derived horizon (motivated by Toni 2025).
*Backup:* These were undefined in schema v0.1; we specify them in the v0.2 notes.

**Q5. What guarantees the derivation tree is complete?**
*Short:* The assembler refuses to emit an artifact unless every model/policy feature appears as a leaf — input-completeness is a hard runtime check, and soundness depends on it.

## On the contribution

**Q6. Isn't this just integrating DiCE + OPA?**
*Short:* The components are reused and we say so. The contribution is the artifact-as-runtime-mechanism, the region soundness theorem, the completeness-bearing derivation tree, and the in-code RBI §6 binding.
*Backup:* `candidate-contribution.md` separates RC1–RC4 (research) from EC1–EC6 (engineering).

**Q7. What is your base paper, and have you replicated it?**
*Short:* CAS (contestability measurement) and Sudjianto 2026 (bank-side governance). Phase-1 replication target is to reproduce a CAS-style assessment as a baseline; RegContest's by-construction artifact is the delta.

**Q8. Where is the agentic system the project name implies?**
*Short:* v1 governs a single model. We are building the contestability infrastructure agentic decisioning will require; multi-agent flows are Phase-2/v2. We've reframed the title to avoid overclaiming.

## On intermediate results

**Q9. These look like targets, not results — do you actually have numbers?**
*Short:* Correct — targets are labelled as such. The measured intermediate results are E1 (overhead), E3a (inside-region soundness), E5 (§6 coverage); ‹report status›. We will not present a target as a measurement.

**Q10. Your evaluation is on synthetic data — why should we trust it?**
*Short:* The generator is disclosed and calibrated to published RBI/CIBIL distributions; we add an external-validity check on German/Home Credit for methodology sanity. Synthetic metrics are never presented as production performance.

**Q11. How do you know overhead will be < 100 ms?**
*Short:* It's a budget (per-stage allocation in the serving slide), validated under load at the Third Review with Locust. Today it's a hypothesis, not a result.

**Q12. What if a soundness disagreement appears in E3a?**
*Short:* We classify it — completeness gap, faithfulness gap, or monotonicity violation — and fix the cause. A disagreement is a localised bug, not a refutation of the design.

## On scope / feasibility

**Q13. Can you reach 80% code by this review under 25 h/week?**
*Short:* With the two mandatory de-scopes (card-limit manifest → stub; ZKP → cut) and the protected theorem fortnight, yes for the personal-loan vertical slice.

**Q14. What is the single biggest risk right now?**
*Short:* Build slippage. Mitigations: de-scope, the 2-week buffer, and the arXiv-priority preprint so timing risk doesn't compound scoop risk.
