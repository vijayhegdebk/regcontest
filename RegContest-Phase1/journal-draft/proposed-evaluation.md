# Journal Draft — 4. Proposed Evaluation

*Titled "Proposed Evaluation" deliberately: at the time of writing, experiments have not been run. This section presents the evaluation protocol and the result tables to be completed. No fabricated numbers. For the workshop submission, this section becomes "Evaluation" once results exist.*

## 4.1 Research questions and hypotheses
- **RQ1 (overhead):** is by-construction artifact generation cheap enough for the hot path? **H1:** overhead p95 < 100 ms; end-to-end p95 < 250 ms.
- **RQ2 (soundness):** when is a model-free re-decision provably sound, and is escalation complete otherwise? **H2a:** 100% agreement inside `R(A)` with a full-pipeline oracle; **H2b:** zero unsound auto-decisions outside `R(A)`.
- **RQ3 (compliance):** can a regulatory clause be mechanically satisfied at decision time? **H3:** 100% RBI §6 coverage.
- **RQ4 (recourse):** is the recourse actionable? **H4:** counterfactuals preferred over a post-hoc baseline.

## 4.2 Experimental protocol

| Exp | Tests | Protocol | Oracle / baseline | Output |
|---|---|---|---|---|
| E1 | H1 | N≈10k synthetic decisions; per-stage + e2e timing under warm cache; ×5 for variance | model-only timing | latency distributions |
| E2 | RQ1 | M≈500 contestations; time `redecide` vs full re-run | full-pipeline re-run | speed-up |
| E3 | H2a | contestations inside `R(A)`; compare `redecide` vs oracle | full-pipeline oracle (re-invokes M) | agreement % |
| E4 | H2b | out-of-region perturbations; flag any auto-decision disagreeing with oracle | full-pipeline oracle | unsound-auto count, escalation rate |
| E5 | H3 | scan all artifacts for §6 clause→field coverage | — | coverage table |
| E6 | H4 | rubric (specificity/actionability/domain-validity) on RegContest CFs vs post-hoc reasons + CAS score | post-hoc baseline + CAS | per-axis + preference |

E3 and E4 are reported **together**; soundness inside the region is only meaningful alongside escalation completeness outside it.

## 4.3 Result tables (to complete)

**Latency (E1):**
| Stage | p50 | p95 | p99 |
|---|---|---|---|
| … | ‹› | ‹› | ‹› |
| overhead (non-model) | ‹› | ‹› | ‹› |
| end-to-end | ‹› | ‹› | ‹› |

**Soundness/safety (E3+E4):**
| Region | n | auto | escalate | unsound auto |
|---|---|---|---|---|
| inside `R(A)` | ‹› | ‹› | ‹› | ‹0?› |
| outside `R(A)` | ‹› | ‹› | ‹› | ‹0?› |

**Compliance (E5):** §6.1/6.2/6.3/6.4/6.5 coverage = ‹›.
**Recourse (E6):** RegContest vs baseline per-axis = ‹›.

## 4.4 Model comparison (governability, not accuracy)
Report LogReg vs unconstrained XGBoost vs monotone XGBoost (AUC/KS), to (a) show the base model is reasonable and (b) quantify the accuracy cost of monotonicity that buys the soundness theorem. Emphasise that predictive accuracy is not the contribution.

## 4.5 Reproducibility
All numbers emitted to CSV by `code/eval/`; `make eval` reproduces from a fresh clone; hardware, seed, and library versions reported in an appendix; CI runs the evaluation on the synthetic dataset.

## 4.6 Limitations to report with results
Synthetic-only headline data; conditional soundness; non-trivial escalation rate; single-node performance; rater subjectivity (E6). The user study (E7) and a fairness audit of the generator are future work.

## 4.7 Integrity classification
H1–H4 thresholds [Hypotheses]; all measured cells [Facts] once produced; monotonicity [Assumption, enforced+verified]; cost/time-savings vs status quo [Future Work pending deployment].
