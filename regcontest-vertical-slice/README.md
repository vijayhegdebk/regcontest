# RegContest — Reference Implementation (Phase-1 slice + Phase-2)

A small, **runnable** implementation of the RegContest core, demonstrating the
end-to-end story:

```
decision  ->  signed contestability artifact  ->  sound, model-free re-decision
```

Phase-1 built the vertical slice for one use case (Indian retail personal
loan). Phase-2 (see **[../RegContest-Phase2/PHASE2.md](../RegContest-Phase2/PHASE2.md)**
for the ESA-item traceability)
adds: an enlarged re-decidable region (score-certificate bounds, escalation
72.9% → 17.9% at zero unsound auto-decisions), a policy-relevance drift
detector, Merkle selective disclosure, a multi-agent flow trace, and a second
use case (card-limit change) through the same manifest-driven pipeline.

This is a *vertical slice*, not the full system. It is self-contained in this
folder and has **zero mandatory ML dependencies** — the default scorer is a
transparent, strictly-monotone model so the demo runs anywhere. A real monotone
**XGBoost** model can be trained optionally (`scripts/train_xgb.py`).

## Why the re-decisioning is sound (and not circular)

The re-decisioning runtime (`regcontest/redecision.py`) **never calls the model**.
It auto-emits a decision only where monotonicity makes it provably correct:

1. **Region test** — a contestation may only touch monotone features
   (income↑, EMI↓, CIBIL↑, tenure↑); else **escalate**.
2. **Policy side** — hard monotone clauses (e.g. the FOIR cap) are re-checked
   analytically; if still breached → **reject** (sound).
3. **Model side (Phase-2)** — the artifact carries **score certificates**:
   points whose score was verified at generation time. Monotonicity turns each
   comparable certificate into a bound on the contested point's score; if the
   bounds pin the decision band → **approve / manual-review / reject**, no
   model call. Otherwise → **escalate** (conservative, sound).
   (Phase-1's witness-domination test is kept as `mode="witness"` and as the
   fallback for v0.1 artifacts.)

This is the region-based theorem from the report made executable; the Phase-2
region is measurably larger (E4: escalation 72.9% → 17.9%, zero unsound).

## Quick start

```bash
cd regcontest-vertical-slice
python -m venv .venv
# Windows:  .venv\Scripts\activate     |  Unix:  source .venv/bin/activate
pip install -r requirements.txt        # core deps install fast; xgboost optional

# 1) End-to-end demo (no server):
python scripts/demo.py

# 2) Run the soundness + assembler tests:
pytest -q

# 3) (optional) train a real monotone XGBoost; the service then prefers it:
python scripts/train_xgb.py

# 4) Run the API:
uvicorn regcontest.service:app --reload
#   POST /v1/decide  {monthly_income, existing_emi_monthly, requested_emi, cibil_score, employment_tenure_months}
#   POST /v1/contest {decision_id, proposed_changes:[{feature,to}]}
#   POST /v1/artifacts/{id}/verify
```

Minimal install (demo + tests only, no server/ML):
```bash
pip install pydantic cryptography pytest
```

## The v2 layer (additive)

`regcontest/zkp.py`, `journey_v2.py` and `service_v2.py` add a `/v2` surface backing the v2
journey UI. It introduces **no decision logic** — every route runs the same
`decision` / `flows` / `assembler` / `redecision` code — and leaves every `/v1` route
untouched (asserted by `tests/test_v2.py` section 0).

What it adds beyond presentation is **ESA item 4b**: a working zero-knowledge proof that a
*hidden* contested vector dominates a signed score certificate, so a third party can confirm the
re-decision without the model, without the bank, and without the applicant's contested figures.
Pure stdlib — no new dependencies.

```bash
#   POST /v2/zk/prove    {decision_id, proposed_changes}   -> proof (~0.7 s, ~135 KiB)
#   POST /v2/zk/verify   {proof}                           -> ok / reasons (~0.9 s)
#   GET  /v2/demo/model | /v2/demo/region | /v2/demo/gaps | /v2/demo/second-use-case
#   POST /v2/demo/drift  {decision_id, proposed_changes, scenario}
```

Read the scope limits before quoting the ZK work — in particular, the certificate point is
**not** hidden, and certificate points are applicant-derived. Full traceability, measured costs
and non-claims: [`../RegContest-Phase2/PHASE2_V2.md`](../RegContest-Phase2/PHASE2_V2.md).

## What maps to what (algorithms in the report)

| Module | Report algorithm |
|---|---|
| `decision.py` | Alg 1 — decision generation (also the evaluation oracle) |
| `assembler.py` | Alg 2 + Alg 7 — assemble, gates, sign, validate, disclose |
| `counterfactual.py` | Alg 3 — counterfactual witnesses (monotone, analytic) |
| `evidence.py` | Alg 4 — appeal-path composition |
| `derivation.py` | Alg 5 — causal derivation tree + completeness |
| `redecision.py` | **Alg 6 — re-decisioning runtime (no model call)** |
| `policy.py` | policy engine (manifest-driven hard monotone clauses) |
| `regulation.py` | RBI §6 mapping + assembler gate |
| `signing.py` | Ed25519 (HMAC fallback) |
| `manifests.py` | Phase-2 — use-case manifests (personal loan, card limit) |
| `certificates.py` | Phase-2 — score-certificate lattice (region enlargement) |
| `drift.py` | Phase-2 — policy-relevance drift detector |
| `merkle.py` | Phase-2 — Merkle selective disclosure (pre-ZKP) |
| `flows.py` | Phase-2 — multi-agent flow with per-agent provenance |

## What this implementation still deliberately omits

DiCE counterfactuals (here: analytic monotone search), OPA/Rego (here: inlined
declarative bundles), MLflow registry, Postgres/WORM store (here: in-memory),
zero-knowledge proofs (here: Merkle commitment + selective disclosure), real
bank integration, the E7 human study (protocol pre-registered in
`../RegContest-Phase2/e7_user_study_protocol.md`). See `../RegContest-Phase1/`
for the full design and `../RegContest-Phase2/PHASE2.md` for the Phase-2
traceability.

## Integrity

Synthetic data is a disclosed methodology; any metric computed is a real result
*on synthetic data*, never presented as production performance. No results are
fabricated.
