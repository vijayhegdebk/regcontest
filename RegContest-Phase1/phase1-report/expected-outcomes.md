# 7. Expected Outcomes

*All quantitative figures below are targets/hypotheses, not results. No experiment has yet been run.*

## 7.1 Deliverable outcomes (Phase-1)

| Outcome | Description | Status |
|---|---|---|
| Locked artifact schema | v0.1 frozen; v0.2 notes for region theorem, semantics, PII | design complete |
| Reference implementation | end-to-end personal-loan decisioning emitting signed artifacts | to build (weeks 5–12) |
| Re-decisioning runtime | region test + decide/escalate; no model re-query | to build |
| Soundness theorem | Theorems 1–2 with proof sketch | stated; sketch to expand |
| RBI §6 binding-in-code | assembly-time enforcement of clause coverage | mapping designed; to wire |
| Evaluation harness | E1–E6, reproducible via `make eval` | framework defined |
| Demonstration | end-to-end demo from a fresh clone | to build |
| Priority preprint | arXiv submission for priority | Phase-2 plan |

## 7.2 Hypothesised measurable outcomes (to be tested)

| ID | Hypothesis | Target | Experiment |
|---|---|---|---|
| H1 | Artifact-generation overhead is small | overhead p95 < 100 ms; end-to-end p95 < 250 ms | E1 |
| H2a | Re-decisions are sound inside the region | 100% agreement with full-pipeline oracle | E3 |
| H2b | The runtime never auto-decides unsoundly outside the region | 0 unsound auto-decisions | E4 |
| H3 | Regulatory coverage is complete | 100% RBI §6 clause→field coverage | E5 |
| H4 | Recourse is actionable | counterfactuals preferred over post-hoc baseline | E6 |

## 7.3 Scientific outcomes
- A defensible answer to RQ2 (when is a model-free re-decision provably sound?) via the region characterisation.
- A reusable artifact schema and an open-source reference implementation enabling reproduction and extension.
- A concrete demonstration that a named regulatory clause can be mechanically satisfied at decision time.

## 7.4 What will explicitly remain open (Future Work)
- Enlarging the re-decidable region to reduce escalation.
- Policy-relevance drift detection (the planned second-order contribution).
- Multi-agent decision flows and a second use case.
- Cryptographic (ZKP) verifiability of artifact claims.
- A user study of recourse usefulness (E7) and a fairness audit of the synthetic generator.
- Real-bank integration and validated throughput at scale.

## 7.5 Success definition for Phase-1
Phase-1 is successful when the schema is locked, the end-to-end system runs and emits valid signed artifacts from a fresh clone, the re-decisioning runtime decides-or-escalates correctly on the happy path, the soundness theorem is stated with a proof sketch, RBI §6 is enforced in code, and the evaluation harness is in place — independent of whether every experiment's headline target is met, which is reported honestly either way.
