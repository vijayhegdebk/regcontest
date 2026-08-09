# Banking Domain Expert — Questions & Defences

A domain expert probes realism, regulatory fidelity, and operational plausibility. Short answer + backup + trap.

---

**B1. Are your counterfactuals actionable for a real customer?**
*Short:* We rank actionability and prefer feasible changes — close an existing EMI, document additional income, reduce requested amount/tenure — over infeasible ones like "increase income." Low-actionability CFs are flagged, not headlined.
*Trap:* never present "earn more" as recourse.

**B2. Is FOIR ≤ 0.50 the right hard constraint, and where does it come from?**
*Short:* It reflects RBI norms for unsecured retail lending and bank internal credit policy; it is a hard constraint because a FOIR breach is sufficient to reject regardless of score.
*Backup:* `design/regulatory/rbi_dl_section_6_mapping.md`; First-deck data slide.

**B3. CIBIL, joint applications, EMI culture — does your data reflect Indian retail credit?**
*Short:* The synthetic generator calibrates CIBIL (mean ~720, 2024 distribution), FOIR (cap 0.50), income bands (₹25k–₹2.25L/mo), and bimodal employment tenure (formal/informal). Joint applications are modelled at the data level; clean joint-applicant attribution in the artifact is a v0.2 item.

**B4. How does this satisfy RBI Digital Lending §6 specifically?**
*Short:* Each §6 clause maps to a populated artifact field (reasons → bound clauses; GRO → escalation; SLA → appeal latencies; retention → audit store; actionable reasons → counterfactuals), enforced by an assembler gate and a weekly coverage report.
*Trap:* don't claim regulatory acceptance — only mechanical satisfiability.

**B5. DPDP Act / PII — how is customer data protected?**
*Short:* `subject_ref` is a salted hash; inputs are kept PII-light; field-level encryption/tokenisation is a declared v0.2 item. We do not claim full DPDP compliance in v1.

**B6. The 14-day grievance figure — is that measured?**
*Short:* It is industry-context motivation, not a measured result of this work; we cite it as such. RegContest's sub-second common-case is a design property on synthetic flows, not a deployment claim.

**B7. Would an MRM function accept this?**
*Short:* It is designed to snap onto bank-side governance (Sudjianto 2026) and uses tools MRM already trusts (OPA, MLflow). It produces a signed, versioned, regulation-mapped record per decision — exactly what MRM wants — plus the customer-side artifact MRM frameworks lack.

**B8. Retention and audit — does it meet §6.4 (5 years)?**
*Short:* The append-only store defaults to ten-year retention; production would add WORM/object-lock. Every decision and contestation is retained and content-addressed.

**B9. What about re-applications and loan top-ups?**
*Short:* Each decision gets its own artifact (the current design choice); serial-decision semantics for the same customer are flagged for confirmation with the guide and partly deferred.

**B10. Could monotonic constraints cause unfair or counter-intuitive lending behaviour?**
*Short:* Monotonicity here encodes domain-correct directions (more income / lower EMI / higher CIBIL should never reduce approval odds), which is generally *pro*-consumer and intuitive; we report the accuracy trade-off and treat fairness auditing of the generator as future work.
