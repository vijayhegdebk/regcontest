# Third Review — Anticipated Reviewer Questions & Answers

Scoped to what the Third Review evaluates: overall design, experimental results, performance, model comparison, demo. Short answer + backup. Deeper defences in `reviewer-preparation/`.

---

## On experimental results

**Q1. Your soundness agreement is 100% — isn't that just because you stored the model's answer?**
*Short:* No. Inside-region results (E3) are validated against a full-pipeline oracle that *does* re-invoke the model; agreement holds because monotonicity makes the outcome analytically correct, not because we replayed a stored value. And we report E4 alongside — zero unsound auto-decisions outside the region.
*Backup:* If E3 ever disagreed, it would reveal a completeness/faithfulness/monotonicity bug — that's exactly what the experiment is designed to catch.

**Q2. Why report E3 and E4 together?**
*Short:* 100% inside-region agreement is meaningless without showing we *don't* auto-decide unsoundly outside the region. The pair is the real evidence.

**Q3. Overhead is under 100 ms — on what hardware, and is it stable?**
*Short:* ‹hardware›; measured under ‹100›-user/‹30›-min Locust load with no memory growth; distributions (not means) reported.
*Backup:* The tail is dominated by DiCE genetic search; caching similar inputs controls p99.

**Q4. Results are on synthetic data — external validity?**
*Short:* Generator disclosed and calibrated to RBI/CIBIL distributions; methodology cross-checked on German/Home Credit. We never present synthetic numbers as production performance.

## On performance & model comparison

**Q5. Did monotonic constraints hurt the model?**
*Short:* By ‹measured gap› in AUC vs unconstrained — small, and justified: monotonicity is both domain-correct and the enabler of the soundness theorem.

**Q6. Isn't comparing to CAS unfair — they do different things?**
*Short:* Exactly why we compare on *capabilities* (Axis B table), not a single score. CAS measures contestability post-hoc; RegContest enacts it at decision time and adds soundness.

**Q7. Where's the better credit model — that's what "model comparison" usually means?**
*Short:* RegContest isn't a credit-model contribution; Axis A shows the base model is reasonable and governable. The contribution is the artifact + soundness, judged on overhead/soundness/compliance/recourse.

## On the demo / code

**Q8. Is the demo backed by real code or the UI mock?**
*Short:* The decision→artifact→re-decision path is real code (`code/`); the cockpit UI is a view over it. The live latency print proves it's not a slide.

**Q9. Show me an escalation case.**
*Short:* (Demo) Change a non-monotone feature → runtime returns ESCALATE, not a decision — the safety property in action.

**Q10. Can I reproduce your results?**
*Short:* `make eval` from a fresh clone reproduces E1–E6 on the seeded synthetic data; tables auto-generated from CSV.

## On Phase-1 completion & publication

**Q11. Are Phase-1 objectives met?**
*Short:* Yes — locked schema, working end-to-end system, soundness theorem with proof sketch, RBI §6 in code, E1–E6 results, demo. Phase-2 is the novelty phase (drift detector, region enlargement, multi-agent).

**Q12. Status of the publication requirement?**
*Short:* arXiv preprint ‹date› for priority; workshop submission to FAccT/AIES/ICAIF; draft in `journal-draft/`.

**Q13. Biggest limitation you'd state yourself?**
*Short:* The re-decidable region is a subset of all contestations, so escalation rate is non-trivial; and soundness is conditional on the monotonicity assumptions (grid-verified, not symbolically proven). Both are stated openly.
