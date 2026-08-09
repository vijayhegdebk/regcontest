# 5. Architectural Design

*Original prose. Figure source: `design/architecture/RegContest_Architecture.{html,drawio}`. Component vocabulary canonicalised here (resolving the layer/component drift noted in `review-analysis/artifact-review.md` C.2).*

## 5.1 Canonical component list

RegContest comprises nine components across three planes (offline preparation, online serving, re-decisioning):

1. **Decision Generation Service** — feature derivation + monotonicity-constrained XGBoost inference; outputs score and contributions.
2. **Policy Engine** — Open Policy Agent (Rego) evaluation of the bound clauses; outputs each clause with outcome, value, threshold, weight, monotone direction.
3. **Causal Derivation Engine** — builds the typed derivation tree and enforces input-completeness.
4. **Counterfactual Engine** — DiCE adapter over the monotone model; minimal, actionable counterfactuals.
5. **Evidence Mapper** — composes the appeal path (evidence → counterfactual → SLA).
6. **Contestability Artifact Generator (Assembler)** — assembles, enforces the RBI §6 gate, signs (Ed25519), persists.
7. **Re-Decisioning Runtime** — region test, analytic re-evaluation, decide-or-escalate.
8. **Audit Store** — append-only, content-addressed artifact and contestation persistence.
9. **Internal Demonstration UI (MRM Cockpit)** — model-risk-facing view over decisions and artifacts.

## 5.2 Data flow

```
Application
  → Decision Generation (score, contribs)
  → Policy Engine (bound clauses)
  → Causal Derivation (tree; completeness gate ─ fail → MANUAL_REVIEW)
  → Counterfactual Engine (rejections) → Evidence Mapper (appeal path)
  → Artifact Generator (RBI §6 gate ─ fail → REFUSE) → sign → Audit Store
  → return {decision, artifact}

Contestation
  → Re-Decisioning Runtime (verify → region test → decide | ESCALATE) → re-decision artifact → Audit Store
```

The two gates — derivation completeness and RBI §6 coverage — are first-class control flow, not advisory checks.

## 5.3 Offline vs online planes

- **Offline (training).** Seeded synthetic-data generator → feature engineering → deterministic train/test split → monotonicity-constrained XGBoost → MLflow registration → pinned model version. Reproducible from a fresh clone.
- **Online (serving).** Hot path with a per-stage latency budget summing to a target end-to-end p95 below 250 ms and a RegContest overhead (everything except model inference) below 100 ms. *(These are budgets, not measurements.)*
- **Re-decisioning.** Read-only against a stored artifact; sub-second; performs no model inference.

## 5.4 Interfaces (illustrative)
- `POST /v1/decide` → `{decision, artifact}`.
- `GET /v1/artifacts/{decision_id}` → signed artifact (subject-hash authenticated).
- `POST /v1/contest` `{decision_id, proposed_changes | evidence}` → `{re_decision | escalated, derivation_delta, latency_ms}`.
- `POST /v1/artifacts/{id}/verify` → signature + completeness + §6-coverage result.
- `GET /v1/compliance/coverage` → periodic §6 coverage report.

## 5.5 Storage
PostgreSQL for artifacts (JSONB), contestations, and a versioned model/policy/manifest registry; content-addressed `decision_id`; retention default of ten years (exceeding the five-year RBI §6.4 floor). Append-only is enforced at the application and database layers; production deployment would add object-lock/WORM.

## 5.6 Security
Ed25519 artifact signing provides tamper evidence; `subject_ref` is a salted hash rather than raw PII; artifact retrieval is authenticated by a verified subject hash. Field-level encryption or tokenisation of PII-bearing inputs is a stated v0.2 item. The threat model covers tampering (detected by signature) and replay (mitigated by content addressing and issuance timestamps).

## 5.7 Scalability
The design is horizontally scalable in principle: decisioning is stateless given pinned versions; the audit store is append-only; re-decisioning is read-only. Phase-1 evaluates latency overhead on a single node and **does not claim** validated throughput at scale, which is deferred to later work.

## 5.8 Technology choices (rationale)
Every choice is deliberately conventional — Python 3.11, FastAPI, Pydantic v2, XGBoost (with monotone constraints), DiCE-ML, Open Policy Agent, MLflow, PostgreSQL, Ed25519, Docker Compose — under the principle that novelty belongs in the contribution, not the stack, and that every dependency installs without account creation or licensing.
