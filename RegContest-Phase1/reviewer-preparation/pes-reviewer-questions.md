# PES Faculty Reviewer — Questions & Defences

PES faculty reviewers weigh academic rigour, research contribution, and process compliance. Each Q: short answer + backup + the trap.

---

**P1. Is there a *research* contribution, or is this engineering?**
*Short:* The research is the region-based soundness theorem (sound model-free re-decision over `R(A)` + complete escalation outside) and the completeness-bearing derivation tree. The integration of DiCE/OPA is engineering, and we say so.
*Backup:* `phase1-report/algorithms.md` §6.4; `second-review/candidate-contribution.md` separates RC1–RC4 from EC1–EC6.
*Trap:* don't lead with the artifact's plumbing; lead with the theorem.

**P2. What is your base paper and have you replicated it (the GL Phase-1 model)?**
*Short:* CAS (contestability measurement) and Sudjianto 2026 (bank-side governance). We reproduce a CAS-style assessment as a baseline; RegContest's by-construction artifact is the delta.
*Trap:* don't say "there is no single base paper" — that reads as non-compliance.

**P3. Where is your 30%/80%/100% code at this review?**
*Short:* (First) the `/decide` vertical slice emitting a signed artifact on synthetic data; (Second) the seven algorithms with intermediate results E1/E3a/E5; (Third) full system + E1–E6 + demo. We present an honest works/in-progress/planned split.
*Trap:* don't overstate the UI mock as functional decisioning code.

**P4. Your soundness statement reads as circular — defend it.**
*Short:* It was; we reformulated over a region. Monotone policy thresholds + a monotonicity-constrained model make the outcome analytically known over a continuum; outside the region we escalate. The proof reduces to monotonicity and completeness, not to "the tree stores the model's answer."

**P5. Is the scope right for an M.Tech, and feasible in the timeline?**
*Short:* One use case, one regulation end-to-end; two mandatory de-scopes (card manifest → stub; ZKP cut) keep it within ~600 hours. Novelty depth is the theorem, not breadth.

**P6. How is academic integrity assured (Turnitin, fabrication)?**
*Short:* Original paraphrased writing; targets labelled as hypotheses; synthetic data disclosed as methodology, never as production results; facts/assumptions/hypotheses/future-work separated throughout.

**P7. What is the evaluation, and why synthetic data?**
*Short:* E1–E6 over a disclosed, RBI/CIBIL-calibrated generator, cross-checked on public data; we evaluate the *mechanism*, not market performance.

**P8. What would you claim, and explicitly not claim?**
*Short:* Claim: by-construction artifact, region soundness, §6 mechanical satisfiability. Not claim: a new XAI method, cost savings as a result, regulatory acceptance, an agentic system, ZKP verifiability.

**P9. Process compliance — weekly meetings, Overleaf?**
*Short:* Weekly guide meetings logged in `meetings/`; report maintained in Overleaf; reviews on the alternate-week cadence.
*Trap:* have the meeting log ready — it's cheap marks to lose.

**P10. What is the single biggest weakness, in your own words?**
*Short:* The re-decidable region is a subset, so escalation is non-trivial, and soundness is conditional on monotonicity. Both are stated openly and are Phase-2 improvement targets.
