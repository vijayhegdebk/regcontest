# Third Review — Slide Deck (content)

**Maps to PES Third-Review deliverables:** Title & Abstract · Overall Design · Experimental Results · Performance Evaluation · Model Comparison · References · (100% code + Demo) · Journal paper draft.
**Format:** one `##` per slide. All result cells `‹measure›` until produced; targets labelled [H].

---

## Slide 1 — Title
**RegContest — Third Review**
Contestability-by-Construction for Regulated Banking AI
*Overall design · experimental results · performance · model comparison · demo*

## Slide 2 — Abstract
A decision-time, signed contestability artifact + a re-decisioning runtime that serves sound, model-free re-decisions over a characterised region and escalates outside it. This review presents the complete system, measured results, and a live demo.

## Slide 3 — Overall design (one diagram)
Offline (synthetic data → monotone XGBoost → MLflow) · Online serving (ingress → model → OPA → DiCE → derivation+appeal → assemble+sign → store) · Re-decisioning loop (region test → decide | escalate). *(From First-Review deck p3, updated with monotone model + region test.)*

## Slide 4 — The contribution in one line
By-construction contestability + a region soundness theorem (sound inside R(A); proven escalation outside). Components reused; the mechanism and the theorem are the contribution.

## Slide 5 — Experimental results: latency (E1)
| Stage | p95 | | Overhead p95 | ‹measure› ([H] <100 ms) |
Per-stage table + end-to-end ‹measure› ([H] <250 ms). Reproducible via `make eval`.

## Slide 6 — Experimental results: soundness + safety (E3 + E4)
| Region | n | Auto | Escalate | Unsound auto |
|---|---|---|---|---|
| Inside R(A) | ‹› | ‹› | ‹› | ‹0 [H]› |
| Outside R(A) | ‹› | ‹› | ‹› | ‹0 [H]› |
*Reported as a pair — soundness only means something alongside escalation.*

## Slide 7 — Experimental results: compliance + recourse (E5 + E6)
- §6 coverage ‹measure› ([H] 100%, no empty required fields).
- Recourse actionability vs post-hoc baseline ‹measure› ([H] CF preferred).

## Slide 8 — Performance evaluation
Load: ‹100› users / ‹30› min (Locust). Gates: latency / soundness / compliance / stability — PASS/FAIL ‹status›. Trade-offs disclosed (monotone vs accuracy; CF diversity vs latency).

## Slide 9 — Model comparison
Axis A: LogReg vs XGB vs **monotone XGB** (AUC/KS ‹measure›; monotone verified). Axis B: RegContest vs CAS vs Sudjianto vs status-quo (capability table). Message: small accuracy cost buys soundness; only RegContest emits a sound, regulation-bound artifact at decision time.

## Slide 10 — Demo
Live: REJECT → artifact → verify → inside-region APPROVE (no model) → outside-region ESCALATE → audit + §6 report. Backup screencast ready.

## Slide 11 — Honest status (100% milestone)
Done: ‹modules›, E1–E6 ‹status›, demo. Deferred (v2/Phase-2): card manifest, multi-agent, drift detector, ZKP, user study (E7).

## Slide 12 — Journal draft + priority
arXiv preprint ‹status/date› (priority claim); workshop target FAccT/AIES/ICAIF. Draft in `journal-draft/`.

## Slide 13 — References
Full list: `phase1-report/references.md`.

## Slide 14 — Close
Phase-1 objectives met (design + working system + results); Phase-2 = novelty (drift detector, multi-agent, region enlargement) + publication.
