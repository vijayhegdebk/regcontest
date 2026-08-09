# 6. Algorithm Design and Formal Contribution

*Original prose + pseudocode. Detailed design: `RegContest-Phase1/second-review/detailed-algorithm-design.md`. This section gives the report-level treatment and the theorem.*

## 6.1 Notation

A decision pipeline `Π = (P, M, g)` combines policy evaluation `P`, a monotonicity-constrained scoring model `M`, and a decision rule `g` (hard constraints dominate the score). An artifact `A = generate(x)` carries inputs `x`, bound clauses with thresholds and monotone directions, model contributions, a derivation tree `T`, and a per-feature monotone-direction map `μ` over a feature subset `F_μ`. The **re-decidable region** is `R(A) = { x′ : x′ differs from x only on features in F_μ, each moved in the approval direction μ }`.

## 6.2 Core algorithms (summary)

- **Decision Generation.** Derive features; evaluate policy; score with the monotone model; reject on any hard violation, else threshold the score.
- **Artifact Generation.** Build and completeness-check the derivation tree; generate counterfactuals and appeal path for rejections; map RBI §6 and **refuse emission unless every required clause is satisfied**; sign; persist.
- **Counterfactual Construction.** DiCE genetic search constrained by `μ`, minimised to the smallest sufficient change set, annotated with actionability, temporal validity, and calibrated confidence.
- **Evidence Mapping.** Link each evidence type to the counterfactual(s) it satisfies and a service-level commitment.
- **Re-Decisioning Runtime.** Verify; test region membership; re-evaluate monotone hard predicates analytically; use the monotone model's guaranteed direction to determine cutoff clearance; decide inside the region, escalate outside it — never invoking the model.
- **Validation.** Signature + completeness + §6 coverage + schema conformance.

## 6.3 The re-decisioning algorithm (shown in full)

```
function redecide(A, changes):
    assert verify(A)
    x' = apply(A.inputs, changes)
    for f in features(changes):
        if f not in A.F_mu:          return ESCALATE("uncaptured/non-monotone feature")
        if sign(changes[f]) != A.mu[f]: return ESCALATE("adverse-direction change")
    policy' = reeval_monotone(A.bound_policy_clauses, x')
    if any hard clause violated in policy':  return DECISION(REJECTED, delta)   # sound
    if monotone_score_clears_cutoff(A, x'):  return DECISION(APPROVED, delta)   # sound, no model
    else:                                    return ESCALATE("margin not provably sufficient")
```

## 6.4 Formal contribution

**Definitions and assumptions.**
(A1) *Completeness:* every input on which `P` and `M` depend appears in `T`.
(A2) Hard policy predicates over `F_μ` are monotone threshold predicates.
(A3) `M` is monotone on `F_μ` in directions `μ` (enforced at training; verified on a held-out grid).
(A4) `g` is monotone in `M`'s score and in hard-constraint satisfaction.

**Theorem 1 (Soundness on the re-decidable region).** For every contestation yielding `x′ ∈ R(A)`, `redecide` returns `Π(x′)` without invoking `M`.
*Proof sketch.* By A2, each hard predicate's truth on `x′` follows from comparing the moved input to its stored threshold along `μ` — computable from `A`. If a hard predicate remains violated, A4 gives `Π(x′) = rejected`, which the runtime returns. Otherwise, by A3–A4, moving `F_μ` features in direction `μ` cannot decrease the score or flip `g` adversely; when the stored score plus the guaranteed monotone improvement provably clears the cutoff, `Π(x′) = approved`, returned without re-query. All quantities used reside in `A`. ∎(sketch)

**Theorem 2 (Completeness of escalation).** For every contestation with `x′ ∉ R(A)`, `redecide` escalates; it never emits an auto-decision unsupported by Theorem 1's premises.
*Proof sketch.* The region test rejects any change outside `F_μ` or in an adverse direction; the model-side check escalates whenever monotonicity does not provably clear the cutoff. Hence every non-escalated case satisfies Theorem 1. ∎(sketch)

**Corollary.** The runtime's auto-decisions are a subset of `Π`'s decisions on `R(A)`; outside `R(A)` it abstains. No unsound auto-decision is possible.

## 6.5 Limitations of the formalism (stated openly)
- Soundness is conditional on A1–A4; absent monotone training, Theorem 1 degrades to the trivial stored-point claim. Monotone training is therefore a requirement, not an option.
- `R(A)` is a subset of all valid contestations; the escalation rate is consequently non-trivial and is *measured*, not assumed.
- A3 is enforced and grid-verified, not symbolically proven for arbitrary `M`.
- Manual-review outcomes and soft-constraint weighted scores are treated conservatively (escalation) in v1.

## 6.6 Integrity classification
The algorithms and theorem are design artifacts [Fact]; the monotonicity property is an enforced [Assumption]; the empirical claims that Theorem 1 holds in practice (100% inside-region agreement; zero unsound auto-decisions) are [Hypotheses] to be tested under the framework in `RegContest-Phase1/third-review/`.
