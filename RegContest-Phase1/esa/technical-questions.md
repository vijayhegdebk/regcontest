# ESA Technical Questions (R2-4) — Implementation-level

Implementation-depth questions a hands-on GL panellist may ask during the code walkthrough/demo. Each: direct answer + where in the code it lives.

---

## Architecture & stack
**T1. Why XGBoost and not a neural net?**
SOTA on tabular credit, native monotone-constraint support (needed for the soundness theorem), strong DiCE compatibility. `decision/model.py`.

**T2. Why OPA/Rego for policy instead of Python `if`s?**
It is the engine bank MRM teams already trust, gives declarative, versioned, externally-auditable policy separate from code. `policy/`.

**T3. Why Ed25519?**
Fast, standard, small signatures, ZKP-amenable for v2. `assembler/sign.py`.

**T4. How is the artifact content-addressed?**
`decision_id = dec_<base36(hash(canonical_json))>`; the hash binds inputs+versions+outputs. `assembler/assemble.py`.

## The soundness-critical code
**T5. Show me where the model is *not* called during re-decisioning.**
`redecision/runtime.py` has no model import; it uses only `A` (thresholds, μ, stored score/contribs). This absence is the physical form of "no model re-query."

**T6. How do you re-evaluate policies analytically?**
`reeval_monotone()` compares the patched input to the stored threshold along `μ` for each hard clause — O(clauses), no solver. `policy/monotone.py`.

**T7. What is `monotone_score_clears_cutoff()` actually doing?**
Given a monotone model and an approval-direction change, the score cannot decrease; if `stored_score + guaranteed_monotone_gain ≥ cutoff` is provable from the constraint structure, it returns true; else escalate. `redecision/runtime.py`.

**T8. How do you verify the model is actually monotone?**
Training sets `monotone_constraints`; a grid-verification script perturbs each F_μ feature and asserts non-decreasing score. `eval/verify_monotone.py`.

## Counterfactuals
**T9. DiCE can be slow — how do you hit the latency budget?**
Genetic method with capped iterations; cache CFs for similar inputs; CF generation runs only on rejections and in parallel with derivation. `counterfactual/dice_adapter.py`. (Budget: 40 ms p95, deck.)

**T10. How do you guarantee a CF is minimal?**
Post-process to drop changes that don't affect the predicted flip; keep the smallest sufficient set. `counterfactual/minimise.py`.

**T11. How is `confidence` calibrated?**
Calibrated probability gap to the cutoff at the CF point (e.g., isotonic/Platt on a validation split). `counterfactual/confidence.py`.

## Data & reproducibility
**T12. How is the synthetic dataset reproducible?**
Seeded generator (`generator_seed.txt`), versioned `feature_schema.json`, deterministic `split_indices.json`. `code/eval` + `manifests/`.

**T13. How do I reproduce your numbers?**
`make eval` from a fresh clone; emits CSVs; tables render from CSV. CI runs it.

**T14. What's in the audit store and how is it append-only?**
Signed artifacts + contestations; append-only enforced at app layer + DB constraints; WORM/object-lock noted for production. `store/`.

## Testing & failure modes
**T15. How is the soundness invariant tested, not just asserted?**
Property-based tests (hypothesis) in `tests/test_soundness.py` / `test_escalation.py` generate random contestations and check `redecide` vs oracle.

**T16. What happens if the derivation tree is incomplete?**
Assembler raises and downgrades to MANUAL_REVIEW; no artifact emitted. `assembler/assemble.py`, `tests/test_completeness.py`.

**T17. A library deprecates (DiCE/OPA bump) — what protects you?**
Pinned versions in `pyproject.toml`; a working-environment snapshot; adapter isolation so a swap touches one module. (Premortem honourable-mention mitigation.)

## Limits (answer honestly)
**T18. What's the throughput at scale?**
Single-node only in Phase-1; design is horizontally scalable (stateless decisioning, append-only store, read-only re-decisioning) but scale is not load-tested — a v2 claim.

**T19. Which module is least mature right now?**
‹state truthfully at ESA time› — typically the CF latency tail or the cockpit wiring.
