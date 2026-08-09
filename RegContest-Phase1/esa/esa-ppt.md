# Phase-1 ESA — Slide Deck (content)

**Maps to (source [GL]):** ESA conducted by two GL panel members (R2-1); **must use the Olympus ESA PPT template** (R2-2); PPT + code walkthrough/demo (R2-3); answer panel questions (R2-4).
**Action required:** this is *content*. Port it into the official Olympus ESA template before submission — do not present this markdown as the deck (R2-2 compliance).

The ESA is the external summative review of all of Phase-1. It is comprehensive (not incremental like the internal reviews). Structure: problem → gap → contribution → design → results → demo → limitations → Phase-2.

---

## Slide 1 — Title & candidate
RegContest: Contestability-by-Construction for Regulated Banking AI — Phase-1.
Candidate · Guide · Programme: M.Tech Data Science (PES + GL). *(Use Olympus title layout.)*

## Slide 2 — Abstract
Banking AI decisions are contestable in law but not in mechanism. RegContest co-emits a signed contestability artifact with each decision and serves sound, model-free re-decisions over a characterised region, escalating outside it. Phase-1 delivers schema, working system, RBI §6 binding-in-code, a soundness theorem, and an evaluation.

## Slide 3 — Problem & motivation
The 14-day grievance loop; agent can't see why; regulation mandates contestability (RBI DL §6, EU AI Act 86, FCRA) but specifies no mechanism. *(From Zeroth deck.)*

## Slide 4 — Research gap (positioning table)
Bank-side governance (Sudjianto 2026, MI9) = audit for the bank; contestability literature (CAS, Toni) = post-hoc measurement; none enacts by-construction, customer-side, regulation-bound, soundly re-decidable contestability. RegContest fills that cell.

## Slide 5 — Base papers & replication ([GL] R3-7)
Designated base works: **CAS** (contestability measurement) + **Sudjianto 2026** (bank-side governance), reproduced as baselines. RegContest's by-construction artifact + soundness theorem = the delta.

## Slide 6 — Contribution
RC1 artifact-as-mechanism · RC2 region soundness + escalation completeness · RC3 completeness-bearing derivation tree · RC4 RBI §6 binding-in-code. Components (DiCE/OPA/Ed25519) reused.

## Slide 7 — Overall design
Offline + online + re-decisioning pipelines; monotone XGBoost; two assembler gates (completeness, §6). One architecture diagram.

## Slide 8 — The soundness theorem (corrected)
Inside R(A): monotone policy + monotone model ⇒ outcome analytically known, no model re-query (Theorem 1). Outside R(A): escalate, proven complete (Theorem 2). Replaces the earlier circular statement.

## Slide 9 — Results (E1, E3+E4, E5, E6)
Overhead p95 ‹measure› ([H] <100 ms); inside-region agreement ‹measure› ([H] 100%) with zero unsound auto-decisions; §6 coverage ‹measure› ([H] 100%); recourse vs baseline ‹measure›. Reproducible (`make eval`).

## Slide 10 — Model comparison
Axis A: monotone XGB vs alternatives (small accuracy cost, buys soundness). Axis B: capability comparison vs CAS / Sudjianto / status-quo.

## Slide 11 — Demo (live + screencast backup)
REJECT → artifact → verify → inside-region APPROVE (no model) → outside-region ESCALATE → audit + §6 report. *(See `demo-script.md`.)*

## Slide 12 — Limitations (stated openly)
Region is a subset (escalation non-trivial); soundness conditional on monotonicity (grid-verified); synthetic data; PII handling deferred; single-node performance only.

## Slide 13 — Phase-2 / future work
Region enlargement; policy-relevance drift detector; multi-agent decision flows; cryptographic (ZKP) verifiability; second use case; real-bank integration; user study (E7).

## Slide 14 — Publication & reproducibility
arXiv preprint ‹date› (priority); workshop target FAccT/AIES/ICAIF; OSS repo with `make demo`/`make eval`.

## Slide 15 — Conclusion
Phase-1 objectives met; contribution is defensible (theorem-led); system is reproducible. Thank you — questions welcome.
