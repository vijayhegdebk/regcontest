# RegContest — Phase-2 **v2**

v2 is an **additive** layer over Phase-2. Nothing in the shipped Phase-2 surface was
changed: the v1 journey, the `/v1` API, the artifact schema and all 24 original tests are
untouched and still pass. See [`PHASE2.md`](PHASE2.md) for the Phase-2 record this builds on.

> **Code:** [`../regcontest-vertical-slice/`](../regcontest-vertical-slice/) ·
> **UI:** [`../webapp/`](../webapp/) → `/#/demo/journey-v2`
> All paths below are relative to those two folders.

## Why v2 exists

Two gaps in the Phase-2 demo, both presentation-level except one:

1. **The AI/ML content was invisible.** The v1 journey showed the model in one step, as a
   score plus three contributions. A viewer could not tell that the scorer is a trained
   monotone gradient-boosted ensemble, that the monotone constraint was chosen against a
   *measured* accuracy trade-off, or that the counterfactuals are verified recourse
   witnesses rather than post-hoc explanations. For a project examined as AI/ML work, that
   is the wrong thing to hide.
2. **Five of the six Phase-2 capabilities were not on screen at all** — region enlargement,
   drift, multi-agent flows, cryptographic verifiability and the second use case.
3. **ESA item 4 was genuinely half-done.** Merkle selective disclosure is a *commitment*
   scheme, not a zero-knowledge one. v2 builds the missing half (below).

## Status of the six ESA Phase-2 items after v2

| # | Item | Status | Where it is shown |
|---|---|---|---|
| 1 | Enlarge the re-decidable region | ✅ **done** — escalation 72.94% → 17.89%, **0** unsound in both modes | v2 step 7, `GET /v2/demo/region` |
| 2 | Policy-relevance drift detector | ✅ **done** — stale artifact escalates instead of replaying | v2 step 10, `POST /v2/demo/drift` |
| 3 | Multi-agent decision flows | ✅ **done** — typed agent trace, completeness checked, outcome bit-identical to the single pipeline | v2 step 4 |
| 4 | Cryptographic (ZKP) verifiability | ✅ **now real** — Merkle disclosure (v1) **+ a working zero-knowledge dominance proof** (v2) | v2 step 11, `POST /v2/zk/prove`·`/verify` |
| 5 | Second use case beyond personal loans | ✅ **done** — card-limit product through the identical code path | v2 step 13, `GET /v2/demo/second-use-case` |
| 6a | User study (E7) | ⛔ **NOT RUN** — pre-registered protocol only | v2 step 14, stated on screen |
| 6b | Real-bank integration | ⛔ **NOT DONE** — out of scope, needs an institutional partner | v2 step 14, stated on screen |

Items 6a/6b cannot be closed by code: one needs human participants and ethics clearance,
the other needs a bank. v2 therefore **puts them on screen as unfinished** (step 14,
`GET /v2/demo/gaps`) rather than letting a polished demo imply completeness.

## What v2 adds — ESA item 4b, the zero-knowledge half

### The predicate

The runtime auto-approves when the contested point `x'` dominates a score certificate `c`
whose verified score clears the approve cutoff. Dominance is a conjunction of per-feature
inequalities in the monotone directions:

```
for every monotone feature f:    d_f * x'_f  >=  d_f * c_f
```

Each conjunct compares a **secret** value against a **public** constant, which is exactly
the shape a sigma protocol can prove. `regcontest/zkp.py` proves the conjunction in zero
knowledge, so a third party can confirm the re-decision **without the model, without the
bank, and without the applicant's contested figures**.

### How it composes with what already existed

1. Bank signs the artifact including `merkle_root` — *unchanged, Phase-2*
2. Customer discloses **only** the `score_certificates` leaf + its inclusion proof — *unchanged, `merkle.py`*
3. Customer proves in zero knowledge that `x'` dominates a certificate — **new**
4. Verifier concludes the re-decision is APPROVE — **new**

`inputs` is never disclosed in this path.

### Construction

| Layer | Choice |
|---|---|
| Group | Schnorr group, 2048-bit `p`, 256-bit prime-order `q`. Parameters are **verified at import**, not trusted (`selftest_group()`: `p`,`q` prime, `q │ p−1`, `ord(g)=ord(h)=q`). |
| Second generator | `h` hashed into the subgroup from a fixed domain string, so `log_g h` is unknown to everyone — required for Pedersen binding. |
| Commitment | Pedersen `C = g^v · h^r`. Perfectly hiding, computationally binding. |
| Range proof | Bit decomposition; each bit proven `∈{0,1}` by a Chaum–Pedersen **OR-proof** (CDS disjunction); the verifier checks `∏ Cᵢ^(2^i) == C`, which pins the linear relation. |
| Non-interactive | Fiat–Shamir over a transcript containing the group **and the full public statement**, so a proof cannot be replayed against another certificate, decision, manifest or cutoff. |
| Dependencies | **None.** Pure stdlib (`hashlib`, `secrets`). |

**Quantisation.** Range proofs need integers; features are floats. Each feature declares a
public unit, and each side is rounded *against* the claim:

```
d=+1 :  floor(x'/u) >= ceil(c/u)   ==>   x' >= c
d=-1 :  ceil(x'/u)  <= floor(c/u)  ==>   x' <= c
```

Both implications are exact, so a verified proof always implies real-valued dominance. The
rounding is conservative: a point dominating by less than one unit may fail to prove and
therefore escalates. It can never certify a point that does not dominate. Asserted over
3,000 randomised points in `test_v2.py`.

### Measured cost — reported, not hidden

| Quantity | Value |
|---|---|
| Range bits (personal-loan manifest, 5 features) | **63** |
| Prove | **~0.5–0.9 s** |
| Verify | **~0.7–1.3 s** |
| Proof size | **~135 KiB** |
| Plain (non-ZK) re-decision, same contest | **~0.8 ms** |

**Zero knowledge costs roughly three orders of magnitude more than the plain re-decision.**
That contrast is a genuine engineering result and the demo shows both numbers side by side.
The dominant term is 126 variable-base 256-bit modular exponentiations at ~4.7 ms each,
inherent to the CDS-OR construction; batching does not help because the bases vary per bit.
Fixed-base windowed precomputation for `g`/`h` and caching `g⁻¹` gave ~5× over the naive
implementation and are already applied.

### Scope — what this does **not** claim

- **It does not hide the certificate point.** Certificate points are built by perturbing the
  applicant's own inputs (`cert_base` *is* the original input vector), so revealing one
  discloses the applicant's position **at decision time**. What stays hidden is her
  **contested** position `x'` and her **margin** over the certificate.
  *Closing this needs no new crypto:* the assembler would publish Pedersen commitments to
  the certificate coordinates instead of cleartext points, and dominance would be proved
  homomorphically against the committed point (`X_f · D_f⁻¹`), leaving the range-proof
  machinery unchanged. It needs an artifact-schema revision (v0.3) to carry the commitments
  and openings, so it is **named as the next step rather than quietly claimed**.
- Not constant-time; side channels are out of scope.
- The sigma protocol's soundness is standard (CDS-OR over Pedersen) but **not machine-checked
  here**. The tests assert completeness and rejection of forged, tampered, replayed,
  feature-dropped and unit-coarsened proofs.
- It does **not** establish that `x'` is truthful. The runtime already takes contested values
  as asserted, subject to the evidence catalog; the proof establishes the step from `x'` to
  APPROVE, not the veracity of `x'`.

## What v2 adds — making the ML visible

v2 step 3 shows the scorer for what it is and what constraining it cost, from the committed
run in [`../data/model_comparison_real.json`](../data/model_comparison_real.json) (real
Kaggle labels, n=4,269):

| Model | AUC | KS | Monotone? |
|---|--:|--:|---|
| Logistic Regression | 0.9732 | 0.8976 | n/a |
| XGBoost (unconstrained) | **0.9932** | 0.9348 | **no** — grid-verified violating |
| XGBoost (monotone) ← chosen | 0.9574 | 0.9197 | **yes** — grid-verified |

The headline: **monotonicity costs ≈3.6 AUC points and buys a model that is provably
re-decidable.** The unconstrained model is more accurate but empirically non-monotone, so no
sound bound can be derived from its certificates. `test_v2.py` asserts the trade-off is real
(unconstrained AUC > chosen AUC) so the claim cannot silently invert.

## Files added

| File | Purpose |
|---|---|
| `regcontest/zkp.py` | The zero-knowledge layer: group, Pedersen, CDS-OR bit proofs, range proofs, dominance prove/verify |
| `regcontest/journey_v2.py` | v2 step script, `OPEN_GAPS` honesty panel, `ZK_SCOPE` |
| `regcontest/service_v2.py` | `/v2` router — journey, model card, region, flow-decide, drift, ZK, second use case, gaps |
| `tests/test_v2.py` | 36 tests across 7 sections |
| `webapp/src/pages/DemoJourneyV2.jsx` | The 14-step v2 journey UI |

**Files touched (additively only):**

| File | Change |
|---|---|
| `regcontest/service.py` | +4 lines: bind and mount the v2 router |
| `webapp/src/App.jsx` | +2 lines: the `/demo/journey-v2` route |
| `webapp/src/components/Layout.jsx` | +1 line: nav entry |
| `webapp/src/lib/api.js` | +`api.v2.*` client methods; card-limit feature labels |
| `webapp/vite.config.js` | +1 proxy line for `/v2` |

## Verification

```bash
cd regcontest-vertical-slice
make test                     # 60 passed  (24 pre-existing + 36 new)
```

`test_v2.py` sections: **0.** v1 regression (the v2 mount changes no v1 route) · **1.** group
parameters verified · **2.** ZK completeness · **3.** ZK soundness (7 attack cases) ·
**4.** disclosure — contested values structurally absent from the wire format · **5.**
quantisation conservatism · **6.** every ESA item the v2 journey claims · **7.** measured cost.

Two tests are worth naming because they guard against overclaiming:

- `test_contested_values_absent_from_the_wire` walks the serialised proof's JSON **leaves**.
  A substring scan of the raw text is *not* a valid check here — group elements are ~617-digit
  decimals, so any short numeric string occurs inside one by coincidence (this produced a
  false positive during development).
- `test_gaps_endpoint_names_the_unfinished_work` asserts the ZK scope still carries
  `still_reveals` and a "learns nothing" non-claim, so the privacy limitation cannot be
  edited out of the demo without failing the suite.

## Running v2

```bash
# terminal 1
cd regcontest-vertical-slice && make serve
# terminal 2
cd webapp && npm run dev
# then open http://localhost:5180/#/demo/journey-v2
```

The v1 journey remains at `/#/demo/journey`, unchanged.
