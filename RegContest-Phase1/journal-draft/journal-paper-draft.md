# Journal/Workshop Paper — Master Draft

**Working title:** RegContest: Contestability-by-Construction for Regulated Banking AI
**Target venues:** FAccT / AIES / ICAIF (workshop or short track first; full version later).
**Status:** draft skeleton. Results sections are templates pending experiments (no fabricated numbers). Priority strategy: an arXiv preprint at Month 4 establishes the timestamp (see `planning/24_week_plan.md`).

> This master assembles the paper sections held in this folder. Concatenate or `\input{}` in the venue's LaTeX template.

## Assembly order

| § | Section | File |
|---|---|---|
| — | Abstract | [`abstract.md`](abstract.md) |
| 1 | Introduction | [`introduction.md`](introduction.md) |
| 2 | Related Work | [`related-work.md`](related-work.md) |
| 3 | Methodology (System + Formalism) | [`methodology.md`](methodology.md) |
| 4 | Proposed Evaluation → Evaluation | [`proposed-evaluation.md`](proposed-evaluation.md) |
| 5 | Discussion | see below |
| 6 | Limitations & Future Work | see below |
| 7 | Conclusion | see below |
| — | References | `../phase1-report/references.md` |

## §5 Discussion (outline to expand)
- Why by-construction beats post-hoc: state pinning + completeness enable a sound re-decision that post-hoc scoring cannot.
- Conservative soundness as a feature: escalation is a safety guarantee, not a failure; the region can be enlarged in future work.
- Regulatory significance: mechanical satisfiability of a named clause shifts compliance from documentation to enforcement.
- Relationship to bank-side governance: RegContest snaps onto frameworks like Sudjianto 2026 rather than competing with them.

## §6 Limitations & Future Work (outline)
- Synthetic-data external validity; conditional soundness (A1–A4); grid-verified monotonicity; escalation-rate cost; single-node performance.
- Future: region enlargement; policy-relevance drift detection; multi-agent flows; ZKP verifiability; second use case; user study; real-bank integration.

## §7 Conclusion (outline)
RegContest enacts contestability as a runtime artifact with a provably sound, model-free re-decisioning mechanism over a characterised region, bound to a concrete regulation and enforced in code — filling an empty cell between bank-side governance and post-hoc contestability measurement.

## Author/integrity notes
- Original writing; paraphrased, cited literature; no fabricated results; targets labelled as hypotheses; synthetic data disclosed as methodology.
- Verify all citations resolve before submission (`../phase1-report/references.md` notes).
- Anonymise for double-blind venues (FAccT/AIES).
