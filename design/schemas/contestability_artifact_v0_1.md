# Contestability Artifact — Schema v0.1

**Status:** Draft. Will be locked at end of Week 4. After that, changes require a v0.2 schema separate from this file.

The contestability artifact is the central data structure RegContest produces. Every AI banking decision generates exactly one artifact, atomically with the decision itself. The artifact is signed, content-addressed, persisted to an immutable store, and returned to the caller alongside the decision.

## Design principles

1. **Self-contained.** A consumer holding only the artifact (and the public key of the issuer) can verify what the decision was, why, and how to contest it. No need to query the bank for further information.

2. **Machine-verifiable.** Every field has a well-defined type and meaning. Re-decisioning runtimes can mechanically validate contestations against the artifact.

3. **Regulatorily defensible.** Each artifact field maps to one or more clauses of a named regulation. The mapping is part of the artifact, not buried in a separate audit log.

4. **Schema-evolvable.** The `artifact_version` field allows runtimes to handle multiple versions. Use-case manifests can extend the base schema, but extensions must be declared in the manifest.

## Top-level structure

```json
{
  "artifact_version": "0.1",
  "decision_id": "dec_8f3a9b2c4e",
  "use_case_id": "personal_loan_in_v1",
  "issued_at": "2026-05-10T14:32:18.142Z",
  "decision": "rejected",
  "manifest_version": "uc-personal-loan-v3",
  "policy_bundle_version": "pol-rbi-dl-v2",
  "model_version": "credit-xgb-2026-04",
  "subject_ref": "cust_hash_a91f4...",
  "inputs": { ... },
  "bound_policy_clauses": [ ... ],
  "minimal_counterfactuals": [ ... ],
  "appeal_path": { ... },
  "causal_derivation": { ... },
  "regulation_mapping": { ... },
  "signature": "ed25519:..."
}
```

## Field definitions

### `artifact_version` (string, required)

Semantic version of the artifact schema. Used for runtime compatibility checks.

### `decision_id` (string, required)

Globally unique, content-addressable identifier for the decision. Format: `dec_<base36>`.

### `use_case_id` (string, required)

References the use-case manifest that governed this decision. The manifest defines inputs, model binding, policy bundle, and counterfactual strategy.

### `issued_at` (RFC 3339 timestamp, required)

UTC timestamp with millisecond precision. The exact moment the artifact was assembled.

### `decision` (enum, required)

One of `approved`, `rejected`, `manual_review`. Use cases may extend with additional values, declared in the manifest.

### `manifest_version`, `policy_bundle_version`, `model_version` (string, required)

Pin the exact versions of the three things that, together with inputs, determine the decision. Critical for reproducibility and for the soundness theorem.

### `subject_ref` (string, required)

A *hashed* customer reference, not raw PII. Allows the customer to retrieve their own artifacts via a verified hash while keeping the artifact store PII-light.

### `inputs` (object, required)

The actual input values fed to the model and policy engine, after any normalisation and feature derivation. Each field's name and type are defined by the use-case manifest.

### `bound_policy_clauses` (array, required)

Every policy clause that was evaluated and the outcome. "Bound" means: these are the clauses that actually constrained this decision, not a dump of every policy in the bundle.

Each clause:

```json
{
  "clause_id": "internal.credit.4.2.1",
  "title": "Maximum FOIR for unsecured retail lending",
  "regulation_ref": "rbi.md.lending.unsecured.foir_cap",
  "regulation_human": "RBI Master Direction on Lending — FOIR Cap",
  "predicate": "applicant.foir <= 0.50",
  "outcome": "satisfied" | "violated",
  "actual_value": 0.52,
  "threshold": 0.50,
  "weight": "hard_constraint" | "soft_constraint"
}
```

Hard-constraint violations are sufficient to flip the decision; soft-constraint violations contribute to a weighted score.

### `minimal_counterfactuals` (array, required for rejections)

The smallest input changes that would have produced a different outcome. Multiple alternatives provided so the customer has real choice. Each:

```json
{
  "cf_id": "cf_001",
  "description": "Reduce monthly EMI burden by ₹2,500",
  "changes": [
    { "feature": "existing_emi_monthly", "from": 18500, "to": 16000 }
  ],
  "predicted_outcome": "approved",
  "actionability": "high" | "medium" | "low",
  "temporal_validity": "60d",
  "confidence": 0.94
}
```

- `actionability` reflects whether the change is realistically achievable by the customer.
- `temporal_validity` says how long this counterfactual remains valid before re-validation is required. After expiry, the customer must request a fresh artifact.
- `confidence` is the runtime's confidence that the predicted outcome would actually result.

### `appeal_path` (object, required for rejections)

Pre-computed list of evidence types the customer can submit, each linked to one or more counterfactuals it would satisfy. The re-decisioning runtime knows how to process each evidence type deterministically.

```json
{
  "options": [
    {
      "option_id": "ap_salary_slip",
      "evidence_type": "salary_slip",
      "description": "Latest 3 salary slips showing income > ₹54,800/mo",
      "would_satisfy": ["cf_002"],
      "expected_redecision_latency_ms": 800
    }
  ],
  "escalation": "manual_review_after_2_failures",
  "escalation_sla_hours": 48
}
```

### `causal_derivation` (object, required)

A typed, reconstructible reasoning chain from inputs through policy evaluations through model contributions to the final decision. This is the structure the soundness theorem operates on. Tree of nodes:

- `feature` — leaf, names an input and its value.
- `policy_check` — evaluates a clause, has children that are the features and thresholds.
- `model_score` — names the model and its output; has top contributing features as children.
- `decision` — root; children are the policy_check and model_score that determined the outcome.

### `regulation_mapping` (object, required)

Which artifact field satisfies which clause of which regulation. Format:

```json
{
  "rbi.dl.6.1": { "artifact_field": "bound_policy_clauses", "satisfied": true },
  "rbi.dl.6.3": { "artifact_field": "appeal_path.options[].expected_redecision_latency_ms", "satisfied": true }
}
```

### `signature` (string, required)

Ed25519 signature of the canonicalised JSON of all other fields. Verifies that the artifact was issued by the named bank and has not been tampered with.

## Soundness invariant

For any contestation `C` valid against artifact `A` (with bound policy `P` and model `M`), the re-decision `D′` produced by the Re-Decisioning Runtime is consistent with what `M` would have returned given the contested inputs — without requiring `M` to be re-invoked.

This invariant is what the runtime guarantees. The proof depends on:

- The causal derivation tree being complete (every input the model used must appear).
- The bound policy clauses being exhaustive (every clause that could affect the decision must appear).
- The contestation being expressible as a change to inputs covered by some counterfactual.

If a contestation falls outside these conditions, the runtime escalates to manual review rather than producing an unsound re-decision.

## Open questions for v0.2

- How to handle PII-bearing fields in `inputs` (encrypt? tokenize?).
- Multi-applicant decisions (joint applications) — how to attribute fields.
- Time-bounded artifacts vs. perpetual ones (regulations vary).
- ZKP-amenable encoding (gestures at Kao 2026).

These are explicitly deferred. v0.1 ships without them.
