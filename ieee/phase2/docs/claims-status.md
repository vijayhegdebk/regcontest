# IEEE Phase-2 — Claims Ledger

**Rule (project-wide):** no claim appears in any report, deck, or paper unless
it traces to a committed, seeded run in `ieee/experiments/`. This file is the
index reviewers and examiners should check first. Regenerate everything with
`ieee/artifact/reproduce.sh`.

Legend: ✅ measured · ⚠ measured with stated scope · ⛔ **not claimed** (no evidence)

## A. Core guarantee

| # | Claim | Value | Source |
|---|---|---|---|
| A1 | Unsound automatic decisions across all guarantee-mode evaluations | **0 / 309,600** | `results.json → grand_totals` |
| A2 | Per-dataset evaluations (4 × 77,400) | 0 unsound each | `results.json → datasets.*.aggregate.guarantee_mode_totals` |
| A3 | Wilson 95% upper bound on unsound rate (per battery) | ≤ 0.213% | `results.json → E4_*.certificates.unsound_wilson95_upper_pct` |
| A4 | Scorer monotonicity proven statically (not sampled) | 80/80 models | `verify_monotone.py`; tests `test_verifier_*` |
| A5 | Box-soundness theorem machine-checked | Lean 4.32.2, exit 0 | `ieee/theory/BoxSoundness.lean` |

## B. Escalation / coverage

| # | Claim | Value (mean [95% CI]) | Source |
|---|---|---|---|
| B1 | Random battery, witness → certificate mode | 88.9/96.8/100/97.8% → 34.5/39.3/43.4/40.6% | `results.json → E4_random` |
| B2 | Self-interested battery | 76.8/91.3/99.4/93.9% → 64.4/60.9/49.0/35.1% | `results.json → E4_selfint` |
| B3 | Band+box artifact, random battery | 16.8/18.6/8.8/7.1% | `results.json → E4_band_artifact.random` |
| B4 | Band+box artifact, mixed-feature battery | 17.7/28.3/12.7/15.1% (vs 36.2/69.2/75.3/82.3% dominance-only) | `E4_band_artifact.mixed` vs `E4_mixed` |
| B5 | Statistical significance of B1/B2 | Holm-adj. p < 10⁻⁷, Cohen's d 5.0–13.8 | `results.json → paired_stats` |
| B6 | Contestations touching non-F_μ features | 0/49.6/56.2/69.8% | `results.json → E4_mixed.non_mu_share_pct` |

## C. Leakage / security

| # | Claim | Value | Source |
|---|---|---|---|
| C1 | Band certificates preserve decisions exactly | 0 mismatches / 14,400 | `results.json → band_mismatches_total` |
| C2 | Extraction fidelity, global (real data) | certs 42–53% vs oracle queries 75–84% | `results.json → extraction` |
| C3 | Extraction fidelity, local neighbourhoods | all channels converge (e.g. HELOC 76.6–79.8%) | `results.json → extraction.local_*` |
| C4 | Drift guard blocks stale replay | 4,800/4,800 escalate; 55 unsound if ablated | `results.json → ablation_drift` |
| C5 | Tamper detection | 1,200/1,200 escalate; 373 unsound if verification disabled | `results.json → ablation_tamper` |
| C6 | Binary-search adversary | ≈10 bits localised, 0 unsound | `results.json → adversary` |

## D. Systems

| # | Claim | Value | Source |
|---|---|---|---|
| D1 | Re-decision latency (artifact-only) | ≤ 0.73 ms p95 | `results.json → redecide_p95_ms` |
| D2 | Artifact-generation overhead after optimisation | 85.8 → **22.3 ms p95** | `slice/eval_results.json → E1_overhead` |
| D3 | Witness search after batching + policy prefilter | 58.9 → **8.4 ms p50** | `slice/eval_results.json → E1b_per_stage_ms` |
| D4 | Optimisation preserves emitted artifacts | witnesses identical, 0/257 differ | A/B in §Phase-2 report ch. 5 |
| D5 | Load, 25 clients (4 workers, 1 host) | 175.9 rps, decide p95 401 ms, contest p95 18.7 ms | `load_test.json` |
| D6 | Load, 500 clients | 122.5 rps, decide p95 3.79 s, contest p95 1.89 s | `load_test.json` |
| D7 | Three products at portfolio scale | 9,000 apps → 8,342 artifacts, 100% clause coverage, 0 unsound | `multiproduct.json` |
| D8 | Statement coverage | 80% package / 82% re-decision core | `pytest --cov` |
| D9 | Test suite | 34 tests pass | `pytest tests` |

## E. Negative results (published, not hidden)

| # | Finding | Value | Source |
|---|---|---|---|
| E1 | Global KD-box mesh does **not** scale | 27–32% domain volume at d=5; **0 decisive cells at d=10, depth 8** | `mesh.json` |
| E2 | Grid witness index does **not** work | hit rate 0–5%, speed-up 0.92–1.04× | `index.json` |
| E3 | Proposed (1/m)(1−1/e) robust bound is **false** | counterexample: greedy 0.02 vs claimed floor 0.158 | `REVIEW_V4.md`; replaced by proved mixture guarantee |
| E4 | HELOC monotone region excludes thin-file applicants | 32.2% rows dropped; 44.5% vs 49.4% approvable | `heloc_drops.json` |
| E5 | Defects found by our own load test | HTTP 500→422 on gate refusal; set-iteration nondeterminism (±2 pts) | fixed in `service.py`, `eval.py` |

## F. NOT claimed (⛔ — no evidence exists)

| Item | Status |
|---|---|
| Expert-panel / human-subject study (E7) | **Pre-registered, NOT RUN.** `ieee/study/PREREGISTRATION.md` |
| Bank pilot / regulatory sandbox deployment | Not started |
| Production performance | Never claimed; all figures are single-host or synthetic/public data |
| Mechanised proofs of leakage & placement theorems | Only box soundness is mechanised, over ℤ |
| Zero-knowledge certificate verification | Designed, not built |
| CatBoost; Kaggle-gated datasets (GMSC, Lending Club) | Not evaluated (credential / environment gated) |
