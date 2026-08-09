# Performance Evaluation Framework — Third Review (R1-T4)

**Maps to:** PES Third-Review deliverable "Performance Evaluation."
**Distinction from `experimental-results-framework.md`:** that file defines *what experiments produce*; this file defines *how performance is judged* — the metrics, their definitions, load conditions, and acceptance gates. No measurements here; targets are [H].

---

## 1. Performance dimensions and metric definitions

| Dimension | Metric | Definition | Target [H] |
|---|---|---|---|
| Latency (serving) | overhead p95 | (full path − model-only) 95th percentile | < 100 ms |
| Latency (serving) | end-to-end p95 | request→signed-artifact 95th percentile | < 250 ms |
| Latency (re-decision) | redecide p95 | contestation→re-decision | sub-second; ≫ faster than full re-run |
| Throughput | sustained RPS | requests/sec at stable p95 | descriptive (single-node) |
| Stability | memory drift | RSS growth over 30-min sustained load | ~0 (no leak) |
| Soundness | inside-region agreement | E3 agreement with oracle | 100% |
| Safety | unsound auto-decision rate | E4 auto-decisions disagreeing with oracle | 0% |
| Compliance | §6 coverage | E5 clause→field coverage | 100% |
| Recourse | actionability score | E6 rubric | > post-hoc baseline |

## 2. Load model (for latency/throughput/stability)
- Tool: Locust (per First-Review deck).
- Profile: ‹100› concurrent users, ‹30›-min sustained run, think-time ‹›.
- Warmup: discard first ‹60›s.
- Record: p50/p95/p99 per stage + end-to-end; RPS; RSS over time.
- Environment: single node; specs recorded in appendix. **Throughput-at-scale is not claimed** — single-node only (see `phase1_submission_plan §5.6`).

## 3. Acceptance gates (PASS/FAIL)
A dimension PASSes only if its target is met *and* the result is reproducible. Partial passes are reported honestly (e.g., "overhead p95 within budget; p99 exceeds — cause: DiCE genetic-search tail; mitigation: CF caching").

| Gate | Condition | If FAIL |
|---|---|---|
| G-Latency | overhead p95 < 100 ms | profile worst stage; cache CF; report |
| G-Soundness | E3 = 100% ∧ E4 unsound = 0 | classify + fix; do not relax claim |
| G-Compliance | E5 = 100% | assembler gate bug; fix |
| G-Stability | no memory growth | leak hunt |

## 4. Performance trade-offs to disclose (examiner credibility)
- **Monotone constraints vs accuracy:** report model accuracy with and without constraints; justify the trade with the soundness benefit.
- **CF diversity vs latency:** DiCE genetic search dominates the non-model overhead tail; caching for similar inputs trades freshness for latency.
- **Region size vs escalation rate:** larger R(A) → fewer escalations but stronger assumptions; report the operating point.

## 5. What "good performance" means for *this* project
RegContest is **not** competing on model predictive accuracy — that is deliberately not the contribution (`candidate-contribution.md`). Performance success = (a) low artifact overhead, (b) sound + safe re-decisioning, (c) full regulatory coverage, (d) actionable recourse. Judge the project on these, not on AUC.

## 6. Integrity classification
All targets [H]; all measured values [F] once produced; load environment [A] (single-node); scale/throughput claims [FW].
