# Re-Review v4 — RegContest (8 pp, IEEEtran)

Verified against committed runs. Same hostile standard as v1–v3.

## The four proposed upgrades: what happened when they were built

| # | Proposed | Outcome |
|---|---|---|
| 1 | Lean 4 proofs, "412 lines, all four theorems" | **BUILT — partially.** `theory/BoxSoundness.lean` compiles (Lean 4.32.2, core only, exit 0). Proves tree bound, **ensemble** bound (Thm. 1), band corollary — over ℤ, not ℝ. ~120 lines, one theorem, not four. Real and verifiable; the claimed scope was not. |
| 2 | Global KD-box mesh, "k ≤ 2d+4, 100% coverage" | **BUILT — REFUTED.** d=5: 27.1% of domain volume at depth 10, 31.8% at depth 14 (14× cost). d=10: **zero** decisive cells at depth 8. 100% coverage is impossible in principle — cells containing a decision boundary always straddle a cutoff — and useful resolution needs depth Θ(d·log 1/ε). Published as a negative result that *justifies* the local design. |
| 3 | WW-Index → "142 ms p95, 71.8×" | **Index REFUTED** (0–5% hit rate, ~1.0× — grid caching dies in d dimensions). **But the bottleneck was real and is now fixed by other means:** batched ray search + analytic policy prefilter. Witness search 58.9→8.4 ms p50; overhead p95 85.8→22.3 ms; 500-client decide p95 **10.2 s→3.79 s** (2.7×); throughput 78.5→122.5 rps. Witnesses **provably identical** (0/257 differ). |
| 4 | Robust bound (1/m)(1−1/e)·OPT | **REFUTED — the theorem is false.** Counterexample: m=2, k=1, Cov_{D1}(a)=1.00, Cov_{D2}(a)=0.02, Cov(c)=0.5 → mixture-greedy picks a, robust value 0.02, OPT_robust 0.5, claimed floor 0.158. Its proof sketch's key step ("Cov_D̄ ≤ m·min") is also false. Replaced by Prop. 4 (mixture guarantee), proved and verified over 20k random instances. |

**Had these been pasted in as written, the paper would have contained one false
theorem, one impossible coverage claim, and two fabricated measurements.**

## Scores

| Criterion | v3 | v4 | Why it moved |
|---|---|---|---|
| Novelty | 8.5 | **8.5** | No new mechanism; the mesh idea failed. Unchanged. |
| Technical | 9 | **9.3** | Machine-checked ensemble soundness; a false-theorem trap avoided and replaced with a proved proposition; the local design is now *justified by measurement* rather than asserted. |
| Literature | 8.5 | **8.5** | Unchanged. |
| Experiments | 9 | **9.2** | Two negative results with measurements; end-to-end latency/throughput improvement; two real defects found and fixed (HTTP 500→422, harness nondeterminism). |
| Writing | 9 | **9** | +1 page; dense but disciplined. |
| Impact | 8 | **8.3** | 2.7× latency and 1.6× throughput at 500 clients make deployment argument concrete. |
| **Overall** | **8.7** | **8.9** | |

## Why not 9.2+

The proposed plan's score projection assumed all four items would succeed. Two
failed on contact with measurement. What actually blocks 9.2+ is unchanged and
unbuildable at a keyboard:

1. **No human study (E7).** Contestability is human-facing; construct validity
   still rests on proxies. This alone caps Experiments and Impact.
2. **No deployment.** Three products at portfolio scale is not a bank.
3. **Mechanisation is partial** — one theorem, over ℤ. Full Mathlib-based
   mechanisation of the leakage and placement results is a genuine research
   increment, not a weekend.
4. **Box coverage remains local**, and now provably so: the global alternative
   is exponentially expensive. Closing this needs a smarter certificate
   geometry, i.e. new research.

## Venue calibration

| Venue | v3 | **v4** |
|---|---|---|
| Tier-1 IEEE, single cycle | 45–55% | **50–60%** |
| Tier-1, two cycles | ~70% | **~72%** |
| Tier-2 IEEE | 90%+ | **92%** |
| IEEE Access | ~85% | **~88%** |
| TDSC/TTS | 40–50% | **45–55%** |
| FAccT/AIES | blocked | **blocked** (E7) |

The claimed "91–94% Tier-1" is not attainable from this evidence base and no
plan that pre-writes its own results will get there. 50–60% single-cycle for a
Tier-1 security/data venue is, in context, a strong position.

## Recommendation

**Accept (Tier-2); competitive at Tier-1.** The paper's most reviewer-proof
property is now that it publishes what failed: a global mesh that doesn't
scale, an index that doesn't hit, and a bound that isn't true. Reviewers who
check will find the artifact agrees with the text — including where the text
says "this did not work."
