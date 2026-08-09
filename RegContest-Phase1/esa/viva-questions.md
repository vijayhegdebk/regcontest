# ESA Viva Questions (R2-4) — Conceptual / Examiner-style

The ESA panel (two GL members) asks questions "based on your presentation." This file covers **conceptual / research-level** viva questions; `technical-questions.md` covers implementation-level ones. Each: crisp answer + the trap to avoid.

---

## Framing & problem
**V1. In one sentence, what is novel here?**
A decision-time contestability artifact from which a re-decision is *provably sound over a characterised region* without re-invoking the model — distinct from post-hoc contestability scoring and bank-side audit. *Trap:* don't say "explaining loan rejections" (not novel).

**V2. Why does this need to be at decision time? Why not post-hoc?**
Post-hoc loses the exact policy/model state; the artifact pins versions and the derivation tree at decision time, which is what makes a sound, fast re-decision possible. *Trap:* don't conflate with XAI.

**V3. Who is the artifact for — the bank or the customer?**
Both: it gives the customer a structured handle to contest and the bank a complete, signed, regulation-mapped record. The literature gap is precisely the customer side.

## Research contribution & soundness
**V4. Walk me through your soundness theorem.**
Define R(A); Theorem 1 (sound inside R(A) via monotone policy + monotone model); Theorem 2 (escalation complete outside). State assumptions A1–A4. *Trap:* the old circular phrasing — never say "sound because the tree stores the model's answer."

**V5. Isn't the theorem trivial?**
It would be if re-decisioning only replayed stored counterfactuals. It isn't, because over a monotone region the outcome is analytically known for a *continuum* of contestations, and outside it we escalate. *Trap:* don't over-claim coverage — the region is a subset.

**V6. What breaks your soundness?**
If monotonicity fails (untrained constraint, or a non-monotone feature treated as monotone). We enforce constraints at training and verify on a grid; violations escalate. *Trap:* don't claim symbolic proof of monotonicity for arbitrary models.

**V7. How is this different from CAS (your base paper)?**
CAS *scores* contestability after the fact; RegContest *enacts* it at decision time and adds a soundness guarantee CAS has no notion of.

## Regulatory & banking
**V8. How exactly does RBI §6 get satisfied?**
Each §6 clause maps to a populated artifact field, enforced by an assembler gate that refuses emission on any empty required clause; a weekly report catches checkbox compliance. *Trap:* don't claim regulatory *acceptance* — only mechanical satisfiability.

**V9. Is a counterfactual like "increase income" actionable?**
We rank actionability and prefer feasible changes (close an existing EMI, document additional income, reduce requested amount/tenure). Low-actionability CFs are flagged, not headlined.

**V10. What about DPDP / PII?**
`subject_ref` is a salted hash; inputs are kept PII-light; field-level encryption/tokenisation is a stated v0.2 item. *Trap:* don't claim full DPDP compliance.

## Evaluation & validity
**V11. Why should synthetic-data results convince a regulator or examiner?**
They demonstrate the *mechanism* and its properties (overhead, soundness, coverage). The generator is disclosed and calibrated; methodology is cross-checked on public data. Production performance is explicitly not claimed.

**V12. What is the weakest part of your evaluation?**
Recourse-quality (E6) involves rater judgement and the region size may yield non-trivial escalation. Both stated openly. *Trap:* don't pretend the evaluation is complete — E7 user study is Phase-2.

## Positioning & scope
**V13. Where is the "agentic" system?**
v1 governs a single model; RegContest is the contestability infrastructure agentic decisioning will need. Multi-agent is v2. *Trap:* don't defend an agent you didn't build.

**V14. What is Phase-2?**
Region enlargement, policy-relevance drift detection, multi-agent flows, ZKP verifiability, a second use case, and the publication. This is the *novelty* phase per the GL model.

**V15. If you had two more months, what would you do first?**
Enlarge the re-decidable region (reduce escalation) and run the E7 user study — the two things that most strengthen the contribution.
