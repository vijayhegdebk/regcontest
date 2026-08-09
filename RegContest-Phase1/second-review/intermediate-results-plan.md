# Intermediate Results Plan — Second Review (R1-S4)

**Maps to:** PES Second-Review deliverable "Results obtained (intermediate)."
**Integrity rule (binding):** RegContest has **no results yet**. This document is the *plan* for the intermediate results to obtain *before* the Second Review, plus the exact reporting template to fill once they exist. **No number in this file is a measurement.** Every cell that will hold a result is shown as `‹to measure›`.

The Second Review does not require the *full* evaluation (that is the Third Review). It requires *intermediate* results — a defensible subset that demonstrates the system runs and the core claims are testable. We select the three cheapest, highest-signal experiments.

---

## 1. Which results to obtain by the Second Review (and why these)

| Exp | Why it is the right *intermediate* result | Depends on |
|---|---|---|
| **E1 Artifact-generation overhead** | Directly tests H1 (the headline < 100 ms claim) and only needs the serving path + a trained model | `/decide` slice, monotone model |
| **E3a Inside-region soundness (small sample)** | Tests RC2's soundness half on a small contestation sample; the single most important research result | re-decisioning runtime + full-pipeline oracle |
| **E5 RBI §6 coverage** | Cheap, binary, high-credibility compliance result; tests H3 | assembler + §6 enforcement |

E2 (contest latency), E4 (escalation completeness at scale), E6 (recourse quality), E7 (user study) are deferred to the Third Review / Phase-2 — stated as such, not hidden.

## 2. Reporting templates to fill (do not pre-fill)

### E1 — Overhead (template)
Protocol: N=‹e.g. 5,000› synthetic decisions; measure wall-clock for model-only vs model+artifact; fixed seed; pinned versions; warm cache.

| Metric | Model-only | Model+Artifact | Overhead | Target (H1) |
|---|---|---|---|---|
| p50 (ms) | ‹to measure› | ‹to measure› | ‹to measure› | — |
| p95 (ms) | ‹to measure› | ‹to measure› | ‹to measure› | **< 100 ms overhead** |
| p99 (ms) | ‹to measure› | ‹to measure› | ‹to measure› | — |

Reporting rule: report the *distribution* (not just mean); state hardware; mark PASS/FAIL against target.

### E3a — Inside-region soundness (template)
Protocol: from M rejected decisions, generate contestations whose `x'` lies **inside** R(A) (monotone, approval-direction changes covered by a counterfactual). For each, compare runtime re-decision vs **full-pipeline re-run** (the oracle that actually re-invokes M).

| Quantity | Value |
|---|---|
| Contestations sampled (inside R(A)) | ‹to measure› |
| Agreement with full-pipeline oracle | ‹to measure› / target **100%** |
| Disagreements | ‹to measure› (expected 0) |
| If any disagreement: cause (completeness vs faithfulness vs monotonicity-violation) | ‹classify› |

Reporting rule: a single disagreement is a *finding*, not a failure to hide — it localises a bug in completeness or the monotone assumption.

### E5 — RBI §6 coverage (template)
Protocol: over all emitted artifacts in the run, check each required §6 clause maps to a non-empty satisfied field.

| §6 clause | Artifact field | Coverage | Empty/default cases |
|---|---|---|---|
| §6.1 reasons | `bound_policy_clauses[].title/.regulation_human` | ‹%› | ‹n› |
| §6.2 GRO escalation | `appeal_path.escalation` | ‹%› | ‹n› |
| §6.3 SLA | `appeal_path…expected_redecision_latency_ms` | ‹%› | ‹n› |
| §6.4 retention | audit store config | ‹bool› | — |
| §6.5 actionable reasons | `minimal_counterfactuals[]` | ‹%› | ‹n› |

Target (H3): 100% coverage; zero empty/default on required clauses.

## 3. Reproducibility requirements for any reported number
- Fixed RNG seed (`generator_seed.txt`), pinned `pyproject.toml`, recorded hardware.
- Results produced by a script in `code/eval/` and runnable from a fresh clone (`make eval`).
- Each table auto-generated from a CSV the script emits — no hand-typed numbers.

## 4. Honest fallback positions (if build slips)
If by the Second Review the full `/decide` slice is not ready:
- **Minimum viable result:** E5 coverage on synthetically-assembled artifacts (assembler-only) + E1 micro-benchmark of the artifact assembler in isolation (overhead of assembly minus model).
- Present these as *partial intermediate results* with the honest-split slide, exactly as the First Review handled status. **Do not invent E3a numbers.**

## 5. Classification of every figure that will appear
| Figure | Class |
|---|---|
| Target thresholds (100 ms, 100%, <5%) | [H] Hypothesis / success criterion |
| Measured p50/p95, agreement %, coverage % | [F] Fact (once measured) |
| Monotone-model assumption | [A] Assumption |
| Overturn-rate operational range | [H] (Third Review) |
| Cost/time savings | [FW] (no deployment) |
