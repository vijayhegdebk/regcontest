# ESA Code Walkthrough (R2-3)

A guided tour of the codebase for the ESA panel's code-walkthrough requirement. Organised so a panel member can follow the *control flow of a single decision and contestation* through the modules, mapped to the algorithms in `second-review/detailed-algorithm-design.md`.

> This walkthrough matches the **actual implemented code** in `regcontest-vertical-slice/` (Phase-1 slice + Phase-2 additions). Everything below exists and runs; nothing is a target layout. The full-platform layout (OPA/Rego, DiCE, Postgres) remains the `code/` design target — say so if asked, and name the substitution (inlined declarative policy for OPA; analytic monotone witnesses for DiCE).

---

## 1. Repository map (as implemented)
```
regcontest-vertical-slice/
  regcontest/
    features.py       # Alg 1: feature derivation (FOIR)
    model.py          # Alg 1: monotone scorer; prefers trained monotone XGBoost
    policy.py         # Alg 1: declarative hard monotone clauses (manifest-driven)
    decision.py       # Alg 1: pipeline g(P, M) — also the evaluation oracle
    derivation.py     # Alg 5: typed tree + is_input_complete()
    counterfactual.py # Alg 3: analytic monotone witnesses (DiCE substitute)
    evidence.py       # Alg 4: appeal-path composer
    assembler.py      # Alg 2 + 7: assemble, two gates, sign, validate, disclose
    redecision.py     # Alg 6: region test -> decide | escalate  (NO model import)
    regulation.py     # RBI §6 mapping + assembler gate
    signing.py        # Ed25519 (HMAC fallback)
    schema.py         # Pydantic v2 models (artifact v0.2)
    synthetic.py      # disclosed synthetic generator
    service.py        # FastAPI: /v1/decide, /v1/contest, /v1/artifacts/{id}/...
    manifests.py      # Phase-2: use-case manifests (personal loan + card limit)
    certificates.py   # Phase-2: score-certificate lattice (region enlargement)
    drift.py          # Phase-2: policy-relevance drift detector
    merkle.py         # Phase-2: Merkle selective disclosure (pre-ZKP)
    flows.py          # Phase-2: multi-agent flow trace
  scripts/            # demo.py, eval.py, eval_recourse.py, train_xgb.py, locustfile.py
  tests/              # test_soundness.py, test_assembler.py, test_phase2.py (24 tests)
  Makefile            # make demo | eval | eval-recourse | test | serve
```

## 2. Follow one decision (5 min)

1. **`features.py`** — `derive_features()` computes FOIR. *Point out:* FOIR = (existing EMI + proposed EMI)/income.
2. **`model.py`** — `load_model()` prefers the trained monotone XGBoost (`models/xgb_monotone.json`, loaded via `xgb.Booster`); fallback is the transparent strictly-monotone logistic scorer. *Point out:* `monotone_constraints` in `scripts/train_xgb.py` match `MONOTONE_DIRECTIONS` — this is what makes Alg 6 sound.
3. **`policy.py`** — `evaluate()` binds each hard clause from the manifest (FOIR ≤ 0.50) with outcome/actual/threshold/weight. In production this is OPA/Rego; here the bundle is inlined and declarative.
4. **`derivation.py`** — `build()` makes the typed tree; `is_input_complete()` asserts every model/policy feature is a leaf. *Point out:* the assembler refuses emission if this fails.
5. **`counterfactual.py`** — (rejections) analytic monotone search producing verified **witnesses**; each is a point the oracle confirmed as APPROVED. (DiCE is the full-build substitute.)
6. **`evidence.py`** — maps evidence types → counterfactuals → SLAs.
7. **`assembler.py`** — combines, runs the **RBI §6 gate** (`regulation.assert_coverage`), builds **score certificates** (Phase-2), computes the **Merkle root**, Ed25519-signs. *Point out:* §6 enforced in code, not docs — `RegulationCoverageError` refuses emission.

## 3. The contestation path (the research-bearing 3 min)

- **`redecision.py`** — `redecide(A, changes)` implements Alg 6. *Point out first:* **the module imports no model.**
  - Region test: only monotone features may change.
  - Policy side: hard clauses re-evaluated analytically.
  - Model side (Phase-2): certificate lattice bounds — lower bound ≥ approve cutoff ⇒ APPROVE; upper bound < review cutoff ⇒ REJECT; band pinned ⇒ MANUAL-REVIEW; otherwise ESCALATE. Phase-1 witness mode kept as `mode="witness"` for the E4 comparison.
  - Drift guard: `current=...` escalates stale artifacts (`drift.py`).
- **`decision.oracle_decision()`** — full-pipeline re-run that *does* re-invoke the model; the ground truth for E3/E4.
- **`scripts/eval.py`** — produces E1/E1b/E2/E3/E4/E5 into `eval_results.json`; `make eval` reproduces from a fresh clone. `scripts/eval_recourse.py` produces E6.

## 4. Tests to show live

- **`tests/test_soundness.py`** — inside-region contestations: `redecide == oracle`; randomized no-unsound-auto-decision property; witness-mode escalation semantics.
- **`tests/test_phase2.py`** — region enlargement (certificates strictly reduce escalation, never unsound), drift blocks replay, flow trace completeness, Merkle disclosure round-trip + forgery rejection, card-limit use case end-to-end.
- **`tests/test_assembler.py`** — §6 gate and completeness gate refusals; tamper detection.

## 5. Live checklist

- [ ] Run one test live (e.g., `pytest tests/test_phase2.py -q`).
- [ ] Run `make demo` — the 9-step story prints `model_invoked: false` on every re-decision.
- [ ] Show `make eval` regenerating `eval_results.json`; quote the fresh numbers, not the slide.
