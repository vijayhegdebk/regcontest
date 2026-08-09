# Detailed Algorithm Design — Second Review (R1-S2)

**Maps to:** PES Second-Review deliverable "Detailed Algorithm Design."
**Source material:** `planning/phase1_submission_plan.md §6, §9`; First Review deck p5–8; schema v0.1.
**Integrity note:** this is *design*. No runtime numbers below are measurements; latency figures are budgets from the First Review deck.

This document upgrades the First-Review "Algorithms / Techniques" (which were high-level) to the *detailed* design the Second Review expects, with explicit data structures, invariants, complexity, and the corrected (region-based) soundness logic that resolves the circularity flagged in `review-analysis/gap-analysis.md` Q1.

---

## 0. Data structures

```
Application      = { raw fields per manifest.feature_spec }
DerivedInputs x  = Application + { foir, joint_foir, cibil_band, employment_band }
Clause           = { clause_id, regulation_ref, predicate, threshold, weight∈{HARD,SOFT}, monotone_dir }
PolicyResult     = [ Clause + { actual_value, outcome∈{satisfied,violated} } ]
Contribution     = { feature, direction, magnitude }            # from model
DerivationNode   = feature | policy_check | model_score | decision   # typed tree
Counterfactual   = { changes:[{feature,from,to}], predicted, actionability, temporal_validity, confidence }
Artifact A       = (schema v0.1 top-level) + signature
MonotoneMap μ    = { feature -> {↑|↓} }   # approval direction; subset F_μ of features
```

**Key design decision (resolves Q1/Q2):** the model is trained with **monotone constraints** on `F_μ` (income↑, EMI↓, CIBIL↑, tenure↑). `μ` and `F_μ` are persisted into the artifact so the re-decisioning runtime can reason over a *region*, not just stored points.

---

## Algorithm 1 — Decision Generation
**Purpose.** Produce the primary decision and the raw materials for the artifact.
```
function decide(app, manifest):
    x        ← derive_features(app, manifest.feature_spec)          # O(f)
    policy   ← OPA.evaluate(x, manifest.policy_bundle)              # O(c)
    score, contribs ← Model.predict(x)                             # monotone XGBoost, O(trees·depth)
    if ∃ cl∈policy: cl.weight=HARD ∧ cl.outcome=violated:
        decision ← REJECTED
    else if score ≥ manifest.approve_cutoff:  decision ← APPROVED
    else if score ≥ manifest.review_cutoff:   decision ← MANUAL_REVIEW
    else:                                     decision ← REJECTED
    return decision, x, policy, score, contribs
```
**Invariant.** A HARD violation always yields REJECTED regardless of score (lexicographic policy-over-score).
**Complexity.** O(f + c + model). Dominated by model inference (deck budget 140 ms p95).

## Algorithm 2 — Artifact Generation (Assembler)
**Purpose.** Assemble, validate, regulation-gate, sign, persist.
```
function generate_artifact(decision, x, policy, score, contribs, manifest):
    tree ← build_derivation(x, policy, score, contribs)            # Alg 4
    assert tree.is_input_complete(model_features ∪ policy_features)  # else REFUSE→MANUAL_REVIEW
    cfs  ← (decision=REJECTED) ? gen_counterfactuals(x, policy) : []   # Alg 3
    appeal ← (decision=REJECTED) ? compose_appeal(cfs, manifest) : null  # Alg 5
    regmap ← map_rbi6(policy, appeal, tree)
    assert regmap.all_required_clauses_nonempty_and_satisfied()    # HARD GATE; else REFUSE
    A ← assemble(decision, x, policy, cfs, appeal, tree, regmap, μ, versions)
    A.signature ← Ed25519.sign(canonical_json(A))
    AuditStore.append(A)                                           # WORM/append-only
    return A
```
**Invariants.** (i) No artifact emitted without input-complete tree. (ii) No artifact emitted unless every required RBI §6 clause maps to a non-empty satisfied field (enforces `rbi_dl_section_6_mapping.md`). (iii) Artifact is signed and content-addressed.

## Algorithm 3 — Counterfactual Construction
```
function gen_counterfactuals(x, policy):
    targets ← violated_hard(policy) ∪ near_miss_soft(policy)
    raw ← DiCE.generate(x, Model, desired=APPROVED, k=K,
                        vary=manifest.actionable_features,
                        monotone=μ)                                # genetic search (deck: 40 ms)
    out ← []
    for r in raw:
        r ← minimise_change_set(r)                                # smallest |changes|
        out.add({changes=r.delta, predicted=APPROVED,
                 actionability=score_actionability(r, manifest),
                 temporal_validity=horizon(r, drift_profile),     # cite Toni 2025
                 confidence=calibrated_margin(Model, r)})          # def: prob gap at r
    return drop_dominated(out)
```
**Definitions (closing schema gap Q4).** `confidence` = calibrated probability gap between predicted class and cutoff at `r`; `temporal_validity` = horizon after which drift may invalidate `r` (from monitored drift profile). `actionability` = manifest-defined feasibility (e.g., "close existing EMI" = high; "increase income" = low).

## Algorithm 4 — Evidence Mapping / Appeal-Path Composition
```
function compose_appeal(cfs, manifest):
    options ← []
    for ev in manifest.evidence_catalog:
        sat ← [cf.id for cf in cfs if ev.affects ⊇ features(cf.changes)]
        if sat: options.add({ev.type, would_satisfy=sat,
                             expected_redecision_latency_ms=ev.proc_cost})
    return { options, escalation="manual_review_after_2_failures",
             escalation_sla_hours=manifest.sla }
```
**Invariant.** Every appeal option resolves to ≥1 counterfactual (no dead options).

## Algorithm 5 — Causal Derivation Tree Builder
```
function build_derivation(x, policy, score, contribs):
    root ← Node(decision)
    for cl in policy: root.add( Node(policy_check, cl,
                                     children=[Node(feature,f,x[f]) for f in cl.features]) )
    ms ← Node(model_score, score, children=[Node(feature,c.feature,x[c.feature]) for c in top(contribs)])
    root.add(ms)
    return Tree(root)
function is_input_complete(tree, required_features):
    return required_features ⊆ {leaf.feature for leaf in tree.leaves}
```
**Invariant (basis of soundness).** Completeness check guarantees every feature the decision depended on is represented; the assembler refuses otherwise.

## Algorithm 6 — Re-Decisioning Runtime (the corrected, non-circular core)
```
function redecide(A, changes):
    assert Ed25519.verify(A)
    x' ← apply(A.inputs, changes)
    # (1) Region membership test — is x' in the re-decidable region R(A)?
    for f in features(changes):
        if f ∉ A.F_μ:                       return ESCALATE("non-monotone/uncaptured feature")
        if sign(changes[f]) ≠ A.μ[f]:       return ESCALATE("adverse-direction change")
    # (2) Policy side — recompute monotone hard predicates analytically from thresholds in A
    policy' ← reeval_monotone(A.bound_policy_clauses, x')
    if ∃ cl∈policy': cl.weight=HARD ∧ cl.outcome=violated:
        return DECISION(REJECTED, delta(A,x',policy'))            # still blocked → sound
    # (3) Model side — monotone model ⇒ score moves in known direction; check provable cutoff clearance
    if monotone_score_clears_cutoff(A, x'):                       # uses μ + stored score/contribs
        return DECISION(APPROVED, delta(A,x',policy'))            # sound, no model re-query
    else:
        return ESCALATE("clears policy but model margin not provably sufficient")
```
**This is the algorithm that must replace First-Review slide 7's circular wording.** Soundness no longer rests on "the tree stores M's answer"; it rests on monotonicity giving an *analytically known* outcome over a region, with escalation everywhere else.
**Complexity.** O(|changes| + c). No model inference. (Deck budget: sub-second; realistically ms.)

## Algorithm 7 — Artifact Validation
```
function validate(A):
    return Ed25519.verify(A)
       ∧ is_input_complete(A.causal_derivation, A.required_features)
       ∧ rbi6_coverage(A).all_satisfied()
       ∧ schema_conformant(A, A.artifact_version)
```

---

## Soundness logic summary (for the Second-Review panel)

| Claim | Old (circular) basis | New (defensible) basis |
|---|---|---|
| Re-decision sound w/o re-invoking M | "tree stores M's response" (trivial) | x'∈R(A): monotone policy + monotone model ⇒ outcome analytically determined |
| Coverage of contestations | implied total | **partial by design**; outside R(A) ⇒ escalate |
| Failure handling | unspecified | escalation is *proven complete* (Alg 6 lines 1,3) |

Full formal statement, assumptions, and proof sketch: `phase1-report/algorithms.md` and `journal-draft/methodology.md`.

## Pseudocode-to-module map (for the 80% code milestone)

| Algorithm | Module | Status target by Second Review |
|---|---|---|
| 1 Decision | `code/decision/` | implemented |
| 2 Assembler | `code/assembler/` | implemented |
| 3 Counterfactual | `code/counterfactual/` | implemented (DiCE adapter) |
| 4 Evidence/Appeal | `code/evidence/` | implemented |
| 5 Derivation | `code/derivation/` | implemented + completeness test |
| 6 Re-decisioning | `code/redecision/` | implemented + escalation tests |
| 7 Validation | `code/assembler/validate.py` | implemented |
