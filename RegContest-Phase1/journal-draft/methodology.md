# Journal Draft — 3. Methodology (System and Formalism)

*Original prose + formal statements. This is the paper's technical core.*

## 3.1 Problem setting
We consider a regulated retail-credit decision pipeline `Π = (P, M, g)`: a policy evaluation `P` over derived inputs, a scoring model `M`, and a decision rule `g` that rejects on any hard-constraint violation and otherwise thresholds `M`'s score into approve / manual-review / reject. We require that each decision be accompanied by an artifact `A` sufficient to (i) explain the decision, (ii) bind it to regulation, and (iii) support a re-decision under a customer contestation.

## 3.2 The contestability artifact
`A` records: pinned versions (model, policy bundle, manifest); derived inputs; bound policy clauses (id, regulation reference, predicate, threshold, evaluated value, weight, monotone direction); minimal counterfactuals (change set, predicted outcome, actionability, temporal validity, calibrated confidence); a pre-computed appeal path (evidence → counterfactual → SLA, with an escalation route); a typed causal derivation tree `T`; an RBI §6 mapping; and an Ed25519 signature over the canonicalised content. The artifact is content-addressed and persisted to an append-only store.

## 3.3 Derivation tree and completeness
`T` is a typed tree with node kinds {feature, policy_check, model_score, decision}. We require **input-completeness**: every input on which `P` or `M` depends appears as a feature leaf. The assembler refuses to emit `A` unless completeness holds (downgrading to manual review). Completeness is the structural property on which soundness rests.

## 3.4 The re-decidable region
Let `F_μ` be the set of policy-relevant features carrying a monotone approval direction `μ`. Define
`R(A) = { x′ : x′ differs from the artifact's inputs only on features in F_μ, each moved in direction μ }`.
`R(A)` is the region over which re-decisions are served without the model.

## 3.5 Soundness and escalation (formal)
**Assumptions.** (A1) completeness; (A2) hard predicates over `F_μ` are monotone thresholds; (A3) `M` is monotone on `F_μ` in directions `μ`, enforced by constrained training and verified on a held-out grid; (A4) `g` is monotone in the score and in hard-constraint satisfaction.

**Theorem 1 (Soundness on `R(A)`).** For every contestation with `x′ ∈ R(A)`, the runtime returns `Π(x′)` without invoking `M`. *Proof sketch:* A2 makes each hard predicate's truth on `x′` computable from stored thresholds and `μ`; if any remains violated, A4 yields rejection. Otherwise A3–A4 guarantee the score does not move adversely, and when the stored score plus the guaranteed monotone gain provably clears the cutoff, the outcome is approval. All quantities lie in `A`. ∎

**Theorem 2 (Escalation completeness).** For every contestation with `x′ ∉ R(A)`, the runtime escalates and never emits an auto-decision unsupported by Theorem 1. *Proof sketch:* the region test rejects out-of-region or adverse-direction changes; the model-side check escalates unless monotonicity provably clears the cutoff. ∎

**Corollary.** Auto-decisions ⊆ `Π`'s decisions on `R(A)`; no unsound auto-decision is possible.

## 3.6 Re-decisioning algorithm
```
redecide(A, changes):
  verify(A); x' = apply(A.inputs, changes)
  region test on F_μ and μ        # else ESCALATE
  reeval monotone hard predicates # if violated → REJECTED (sound)
  monotone cutoff clearance       # provable → APPROVED (sound, no model) else ESCALATE
```

## 3.7 Regulatory binding
We map RBI Digital Lending §6 clause-by-clause to artifact fields and enforce the mapping at assembly (refusal on missing coverage), at manifest validation (each use case declares its bound regulation), and via a periodic compliance report that flags populated-but-empty fields.

## 3.8 Implementation
Python 3.11, FastAPI, Pydantic v2; monotonicity-constrained XGBoost; DiCE-ML (genetic) for counterfactuals; Open Policy Agent (Rego) for policy; Ed25519 signing; PostgreSQL + content-addressed store; MLflow registry; Docker Compose. All dependencies install without licensing. The system runs end-to-end from a fresh clone.

## 3.9 Data
A disclosed synthetic Indian-retail-credit generator calibrates marginal distributions (CIBIL, FOIR, income, employment tenure) to published RBI/CIBIL statistics, with documented correlations and a transparent default-labelling function. Synthetic data is used to exercise the *mechanism* and its properties; production performance is not claimed. Methodology is cross-validated on public datasets (German Credit, Home Credit) for sanity. Synthetic data is a disclosed methodology, not fabricated evidence.

## 3.10 Threats to validity (stated)
Synthetic-data external validity; conditional soundness under A1–A4; grid-verified (not symbolic) monotonicity; non-trivial escalation rate as the region is a subset; rater subjectivity in recourse-quality assessment. Each is addressed or disclosed.
