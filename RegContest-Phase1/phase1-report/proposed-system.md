# 4. Proposed System

*Original prose. Cross-references: `architecture.md` (figure + components), `algorithms.md` (procedures), schema `design/schemas/contestability_artifact_v0_1.md`.*

## 4.1 Existing system and its limitations

In the prevailing arrangement, an AI credit decision yields a generic notification; the customer contacts a call centre that lacks visibility into the model's reasoning; a written grievance is filed; and a manual review concludes after a horizon on the order of two weeks. This arrangement has five limitations: **opacity** (no structured reason is available at decision time), **latency** (the resolution loop is manual), **non-actionability** (no concrete change that would alter the outcome is offered), **non-reproducibility** (no signed, versioned record ties the decision to the exact model and policy state), and **weak regulatory traceability** (compliance is asserted in policy documents rather than enforced in the decision pipeline).

## 4.2 Overview of RegContest

RegContest co-emits a signed **contestability artifact** with every decision and serves re-decisions from that artifact through a runtime with a proven soundness and escalation boundary. The artifact is the system's central object; it is self-contained (a holder of the artifact and the issuer's public key can verify the decision, its reasons, and how to contest it), machine-verifiable (every field is typed), regulation-bound (each field maps to a regulatory clause), and signed.

## 4.3 The contestability artifact

The artifact contains four substantive elements, plus metadata, regulation mapping, and a signature:

1. **Minimal counterfactual flip conditions** — the smallest input changes that would have produced a different outcome, each annotated with actionability, a temporal-validity horizon, and a confidence value.
2. **Bound policy clauses** — the specific rules that constrained the decision, each with its evaluated outcome, actual value, threshold, weight (hard or soft), and a traceable regulatory reference.
3. **Pre-computed appeal path** — submittable evidence types, each linked to the counterfactual(s) it would satisfy and to a service-level commitment, with an escalation route for edge cases.
4. **Causal derivation tree** — a typed, reconstructible chain from inputs through policy evaluations and model contributions to the final decision, satisfying an input-completeness property.

## 4.4 The decisioning flow

A loan application is normalised into derived features (including FOIR and risk bands). A monotonicity-constrained gradient-boosted model produces a score and feature contributions; a policy engine evaluates the bound clauses. A hard-constraint violation rejects the application outright; otherwise the score is compared against approval and review cutoffs. The causal derivation tree is built and checked for completeness; for rejections, counterfactuals and an appeal path are generated. The assembler maps the result to RBI §6, **refuses to emit unless every required clause maps to a populated field**, signs the artifact, and persists it to an append-only store. The decision and artifact are returned together.

## 4.5 The re-decisioning flow

When a customer contests, the runtime loads the signed artifact, verifies it, and applies the proposed changes (resolving submitted evidence into input changes via the appeal path). It then tests whether the contested inputs lie inside the **re-decidable region**: changes must touch only monotone, approval-direction features captured by the artifact. Inside the region, the runtime re-evaluates the monotone hard predicates analytically and, using the monotone model's guaranteed response direction, determines the outcome **without re-invoking the model**. Outside the region, it **escalates** to manual review rather than risk an unsound decision.

## 4.6 Regulatory binding

RBI Digital Lending §6 is mapped clause-by-clause to artifact fields (reasons → bound clauses; grievance officer → escalation route; SLA → appeal-path latencies; retention → audit store; actionable reasons → counterfactuals). The mapping is enforced at three points: artifact assembly (hard refusal on missing coverage), manifest validation (every use case must declare its bound regulation), and a periodic compliance report that flags artifacts where a required field is present but empty or default.

## 4.7 Design principles
- **Boring components, novel composition.** Established tools (gradient boosting, a declarative policy engine, a standard counterfactual generator, standard signatures) are integrated; novelty lives in the artifact-as-mechanism and the soundness guarantee.
- **Conservative soundness.** The runtime auto-decides only where correctness is analytically guaranteed; everywhere else it escalates. Safety is preferred over coverage.
- **Reproducibility.** Versions of model, policy bundle, and manifest are pinned in every artifact; the whole system runs from a fresh clone.
