# Experimental Results Framework — Third Review (R1-T3)

**Maps to:** PES Third-Review deliverable "Experimental Results."
**Integrity rule (binding):** no results exist yet. This is the **framework** that, once the build is complete, produces and presents the Third-Review results. All result cells are `‹to measure›`. Targets are labelled [H] (hypothesis / success criterion).

The Third Review expects the *full* experiment set (the Second Review carried only E1/E3a/E5). This framework defines all seven experiments, their protocols, the exact tables/plots to produce, and the pass/fail criteria.

---

## 1. Experiment register

| Exp | Tests (RQ/H) | Output artifact | Pass criterion [H] |
|---|---|---|---|
| E1 | Overhead (RQ1/H1) | latency table + per-stage bar | overhead p95 < 100 ms; e2e p95 < 250 ms |
| E2 | Contest latency (RQ1) | re-decision latency dist | p95 sub-second; ≪ full re-run |
| E3 | Soundness inside R(A) (RQ2/H2) | agreement table | 100% agreement w/ oracle |
| E4 | Escalation completeness outside R(A) (RQ2/H2) | confusion of {auto,escalate} vs {sound,unsound} | 0 unsound auto-decisions |
| E5 | RBI §6 coverage (RQ3/H3) | coverage table | 100%, no empty required fields |
| E6 | Recourse quality (RQ4/H4) | rubric scores vs baseline | CF preferred over post-hoc |
| E7 | Explainability usefulness (RQ4) | (Phase-2) expert ratings | — (deferred) |

## 2. Protocols (detail)

### E1 — Overhead
Inputs: trained monotone XGBoost; N=‹10,000› synthetic applications; warm caches; pinned env.
Procedure: time (a) model-only, (b) full serving path per stage; 1 run, fixed seed; repeat ×‹5› for variance.
Outputs: table {stage → p50/p95/p99}; overhead = full − model.
Threats to validity: cold cache, GC pauses → mitigate with warmup + report variance.

### E2 — Contest latency
Inputs: M=‹500› contestations (mix inside/outside R(A)).
Procedure: time `redecide()`; separately time a full-pipeline re-run for comparison.
Outputs: distribution; speed-up factor.

### E3 — Soundness inside region
Inputs: contestations constructed to lie inside R(A).
Procedure: compare `redecide()` vs full-pipeline oracle (which re-invokes M).
Outputs: agreement %, disagreement classification.
Note: 100% is *by construction* if assumptions hold; E3's value is catching assumption violations.

### E4 — Escalation completeness (the partner of E3)
Inputs: random perturbations including non-monotone / adverse-direction / out-of-region.
Procedure: for each, record runtime action {auto-decide, escalate} and the oracle's true decision; flag any *auto-decide that disagrees with oracle* (= unsound).
Outputs: count of unsound auto-decisions (target 0); escalation rate (descriptive, not a target to minimise).
**E3 and E4 must be reported together** — see `gap-analysis.md` Q1 / `phase1_submission_plan §8`.

### E5 — RBI §6 coverage
Procedure: scan all emitted artifacts; per required clause, % with non-empty satisfied field.
Outputs: coverage table; list of any empty/default required fields (target: none).

### E6 — Recourse quality
Procedure: rubric (specificity, actionability, domain-validity) applied to RegContest counterfactuals vs a post-hoc adverse-action-reason baseline + CAS-style score; rater(s) blinded where possible.
Outputs: per-axis scores; preference count. State rater count and any subjectivity limitation.

## 3. Result presentation templates

**E1 table (fill, do not pre-fill):**
| Stage | p50 | p95 | p99 |
|---|---|---|---|
| API ingress | ‹› | ‹› | ‹› |
| Model inference | ‹› | ‹› | ‹› |
| Policy (OPA) | ‹› | ‹› | ‹› |
| CF (DiCE) | ‹› | ‹› | ‹› |
| Derivation+appeal | ‹› | ‹› | ‹› |
| Assembly+sign | ‹› | ‹› | ‹› |
| **Overhead (non-model)** | ‹› | ‹› | ‹› |
| **End-to-end** | ‹› | ‹› | ‹› |

**E3+E4 combined table:**
| Region | n | Auto-decided | Escalated | Unsound auto-decisions |
|---|---|---|---|---|
| Inside R(A) | ‹› | ‹› | ‹› | ‹target 0› |
| Outside R(A) | ‹› | ‹› | ‹› | ‹target 0› |

## 4. Reproducibility & integrity controls
- Every number emitted by `code/eval/` to CSV; tables auto-rendered; no manual entry.
- `make eval` reproduces all from a fresh clone on the synthetic dataset.
- Report hardware, seed, library versions in an appendix.
- Any failed target is reported as-is with root-cause analysis — never silently dropped.

## 5. Fact/Assumption/Hypothesis/Future separation
- [F] once measured: all E1–E6 numbers.
- [A]: monotone-model assumption; synthetic-distribution calibration.
- [H]: all target thresholds in §1.
- [FW]: E7 user study; real-bank latency; fairness audit of the generator.
