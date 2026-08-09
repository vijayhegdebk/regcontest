# Re-Review v3 — "RegContest: Contestability-by-Construction for Regulated Banking AI"

Reviewed as submitted: 7 pp IEEEtran, 5 figures, 3 tables, 34 references, 5 theorems + 2
propositions + 2 lemmas. Every number verified against committed runs
(`experiments/results.json`, `multiproduct.json`, `load_test.json`, `heloc_drops.json`).
Same hostile standard as v1/v2.

## Delta from v2 (all verified)

| Item | v2 | v3 |
|---|---|---|
| Datasets | 3 (2 real) | **4 (3 real)** — + UCI Taiwan 30k |
| Evaluations / unsound | 142,200 / 0 | **309,600 / 0** (Wilson 95% upper 0.21%) |
| Non-monotone coverage | ~50% of mixed contests escalate structurally | **box certificates**: mixed escalation 69–82% → 13–28% |
| Leakage | Thm. + remark; cutoffs still in artifact | **cutoff-free artifact**; leakage *lower bound* proved |
| Placement | greedy underpowered, lost at k≥20 | greedy **dominates uniform at every k**; + DRO-robust arm |
| Extraction | global metric only | **global + local** (attacker's true objective) |
| Statistics | CIs | CIs + **Holm-corrected paired tests, d = 5.0–13.8, Wilson bounds** |
| Products | 2 | **3** (overdraft added), 8,342 artifacts at portfolio scale |
| Load | none | **25/100/500 concurrency, 4 workers**; found+fixed a real 500-vs-422 bug |
| Coverage | unmeasured | 80% (re-decision core 82%) |

## Scores

| Criterion | v2 | v3 | Reasoning |
|---|---|---|---|
| Novelty | 8 | **8.5** | Box certificates remove the monotonicity assumption — the limitation that defined the paper's ceiling. But IBP over trees is known technique; novelty is the *application* (certificate-shaped, signed, leakage-bounded), not the bound |
| Technical | 8 | **9** | 5 proved results incl. a leakage lower bound; A3 proven for 80 models; cutoff gap closed by construction, not argument; geometry side channel disclosed as a Remark rather than hidden |
| Literature | 8.5 | **8.5** | Unchanged strands, +Krause/Yeh. Two preprints still thin |
| Experiments | 8 | **9** | 4 datasets, 309.6k evals, paired stats with effect sizes, local+global extraction, 3 products, load curve, ablations that break named guarantees, dropped-population fairness analysis. Still no humans, no production |
| Writing | 9 | **9** | Contributions-led, honest, dense |
| Impact | 7.5 | **8** | Named frontier now *measured* as a curve; artifact + DOI-ready; still no deployment/human evidence |
| **Overall** | **8** | **8.7** | |

## What is genuinely strong

1. **The box-certificate result is the real advance.** v2's honest confession — half of realistic
   contestations escalate because features aren't monotone — is now a solved problem with a proof
   (Thm. 1, exact per tree) and a 4-dataset measurement. That is the difference between "a system
   for monotone models" and "a system."
2. **The leakage story is complete.** Equal power (Prop. 3), upper bound (Thm. 2), lower bound
   (Thm. 3), a measured frontier in bits, and — critically — the numeric cutoffs are *gone from
   the artifact*, so the gap I flagged in v2 is closed structurally rather than argued away.
3. **Zero unsound at 309,600 evaluations** across 4 datasets, 2 model families, 3 cutoff regimes,
   4 contestation distributions, 3 placements, and 3 products. With Wilson bounds reported.
4. **The load test found a bug and the paper says so.** Emission-gate refusals returned HTTP 500
   instead of 422. Reporting your own defect is what separates measurement from marketing.

## Remaining weaknesses (honest)

1. **E7 is still unrun.** Contestability is human-facing; every construct claim rests on proxies.
   This alone keeps FAccT/AIES out of reach and caps Impact.
2. **Box coverage is local.** Slabs and cubes around x*, not the whole space; a contestation far
   from the decision point still escalates. The paper says this.
3. **Geometry side channel.** Which boxes were decisive is model-dependent (≤1 bit per candidate).
   Bounded and disclosed, but a determined reviewer will ask for it in the frontier's x-axis.
4. **Robust placement underperforms greedy on mean** — correct behaviour for a worst-case
   objective, but the ambiguity set is our construction, not a principled Wasserstein ball. The
   paper claims no optimality for it; a theory reviewer may still push.
5. **No production data, no pilot, no mechanized proofs, no CatBoost, no Kaggle-gated datasets.**
   All disclosed.
6. **Decision cutoffs are still constructed** (percentiles), though the regime ablation now bounds
   their influence.

## Venue calibration

| Venue | v2 | **v3** |
|---|---|---|
| Tier-1 IEEE (S&P/ICDE-class), single cycle | 30–40% | **45–55%** |
| Tier-1 across two cycles | ~55% | **~70%** |
| Tier-2 IEEE | 75–80% | **90%+** |
| IEEE Access | ~75% | **~85%** |
| TDSC/TTS | 25–30% | **40–50%** |
| FAccT/AIES | blocked | **still blocked** (E7) |
| Standalone PhD contribution | ~20% | **~30%** |

**The 80–90% Tier-1 single-cycle target is not reached and cannot be reached by computation.**
What remains between 55% and 90% is: the run human study, a deployment or pilot, and mechanized
proofs — the three items the roadmap flags as human/calendar/skill-bound. Reviewer draw at S&P-class
venues is irreducible; base rates there are 10–20%.

## Recommendation

**Accept (Tier-2); genuinely competitive at Tier-1.** The paper now answers all six required
revisions from the v2 review, plus the two structural criticisms (monotonicity restriction,
cutoff leakage). What is left is not fixable at a keyboard.

---

## Addendum (same day): required revisions 1–4 applied

The five revisions this review demanded were then executed, except the one that needs a human:

| # | Revision | Status |
|---|---|---|
| 1 | Fold the geometry channel into the frontier's disclosure axis | **DONE** — Remark 1 now bounds it as $\|F\|\log_2(\rho{+}1)+\gamma$ bits; the frontier x-axis includes it. This *strengthened* the result: with geometry priced in, the band+box artifact still sits above the dominance-only curve on all four datasets (synthetic 83.2% @ 42 bits vs 59.0% @ 127; HELOC 91.2% @ 112 vs 66.8% @ 127). Box certificates move the frontier, not just the operating point. |
| 2 | Rename the DRO arm or make it principled | **DONE** — now stated as a "robust placement *heuristic*" with an explicit no-optimality disclaimer (the min of submodular functions is not submodular; the ambiguity set is a practitioner's construction, not a Wasserstein ball). A principled DRO formulation is named as future work. |
| 3 | Align Thm. 4's coverage definition with the plotted metric | **DONE** — the text and Fig. 4 caption now state that plotted total escalation *upper-bounds* the conclusive approve/reject coverage the theorem governs, and that the figure is not a literal instantiation. |
| 4 | Complete the two thin preprint entries | **DONE** — and this surfaced a real citation error: the SSRN runtime-governance paper's first author is **L. Szpruch** (with Sudjianto, Bhatti, Ang, Apr. 2026), not Sudjianto. GaaS is Gaurav, Heikkonen & Chaudhary, arXiv:2508.18765. |
| 5 | Resolve the co-author affiliation flag | **BLOCKED (human)** — the guide's name spelling and affiliation remain unconfirmed; must be settled before any submission. |

Post-addendum: 7 pp, clean compile, 32 tests green. Revisions 1–3 remove the three technical
objections a Tier-1 reviewer would most plausibly raise; revision 4 removes an embarrassment.
**Scores unchanged at Overall 8.7** — these were correctness and honesty fixes, not new evidence.
Tier-1 single-cycle nudges to the upper end of 45–55%. The distance to 9.5/90% is still E7,
a pilot, and mechanized proofs.
