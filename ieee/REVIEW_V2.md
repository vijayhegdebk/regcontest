# Re-Review: "RegContest: Contestability-by-Construction for Regulated Banking AI" (v2, IEEE track)

Reviewed as submitted: 7 pages IEEEtran, 5 figures, 2 tables, 33 references.
Same hostile-expert standard as the original review (2026-07-28). Every claim
was checked against the committed runs (`ieee/experiments/results.json`,
`ieee/slice/eval_results.json`); this is not a courtesy pass, and the scores
below are earned, not aspirational.

## What changed since v1 (verified against the artifact)

- 3 datasets (FICO HELOC AUC 0.797, German Credit 0.736, synthetic 0.988),
  10 seeds, 95% t-CIs on every headline rate.
- Two new algorithmic contributions: band certificates (equal-power proposition
  + leakage-simulation theorem + measured extraction attack) and placement
  theory (submodular coverage/greedy guarantee + O(1/k) gap bound + measured
  knob curve).
- A3 upgraded from grid check to exact static verification of all 60 shipped
  models (with a negative control in the test suite).
- Threat model with measured rows: extraction, binary-search gaming, replay
  (3,600/3,600 stale escalations; 35 unsound if guard ablated), tamper
  (900/900; 285 unsound if verification ablated).
- Competitive DiCE baseline that wins cells; 44–48% of its valid recourse on
  real data silently invalidates under drift.
- 142,200 contestation evaluations, 0 unsound. Bibliography source-verified;
  the v1 misattributions (Sudjianto initial, "F. Toni" ×2, Schmude title,
  MI9 author) are fixed. Threats-to-validity and reproducibility sections added.

## 1. Novelty — 8/10 (was 7)

The two attacks from v1 are now the two contributions. Band certificates with
an equal-power proof and an answer-transcript simulation bound are, to my
knowledge, the first leakage treatment of any contestability artifact — the
"contestability–confidentiality frontier" framing is citable. The placement
section turns the asserted knob into a submodular-coverage result plus a
clean O(1/k) ray bound that the uniform-lattice curve visibly obeys. Why not
9: the mathematical ingredients (coverage submodularity, monotone dominance,
quantization) are classical; the leakage *lower bound* is only a remark; and
the non-monotone generalization — the genuinely open problem — is named as
future work, not solved.

## 2. Technical Quality — 8/10 (was 6)

The zero-unsound guarantee now rests on a static proof about the shipped
ensemble, not sampling — that closes v1's sharpest formal criticism, and the
verifier ships with a positive and negative control. The four new
results are correctly stated and correctly proved; the band-pin exclusion
from Thm. 1 is honestly handled rather than glossed. The threat model carries
measurements in every row. Remaining gaps: no region-volume/geometry results,
greedy's guarantee is relative to its placement sample (the paper says so, and
its own plot shows the saturation), and the leakage-minimality claim stops at
a remark. Sound, honest, moderately deep — not yet deep.

## 3. Literature — 8.5/10 (was 6)

All five missing strands are present and load-bearing (extraction-via-
explanations motivates C1; ROAR/De Toni motivate the drift guard and are
reproduced in the DiCE experiment; monotone-verification is positioned against
the verifier; the GDPR/CFPB strand anchors the legal reading). Reference
metadata was verified against sources; the previously wrong entries are fixed.
Deductions: two governance preprints remain thin ("preprint, 2025" with no
venue), and the SSRN entry is unverifiable as cited.

## 4. Experimental Validation — 8/10 (was 4.5)

This axis moved most. Real datasets with realistic AUCs end the "too easy"
objection; every rate carries a CI; the self-interested and mixed batteries
answer "random contestations aren't realistic contestations" and quantify the
F_mu coverage price (49.6% / 56.3% of mixed contests escalate by construction
on German/HELOC — the paper prints its own limitation as a number). The
ablations break named guarantees. The DiCE table is a real comparison: the
baseline wins validity on synthetic, and its drift fragility is measured, not
asserted. The extraction experiment is the study the v1 review demanded.
Why not higher: the human study (E7) remains pre-registered and unrun —
contestability's construct validity still rests on proxies; no load test
beyond micro-benchmarks; GMSC/LendingClub and CatBoost absent (disclosed);
contestation distributions are simulated even on real data.

## 5. Writing — 9/10 (was 8)

~150-word abstract, contributions-led structure, theorems where theorems
belong and propositions honestly labeled as corollaries, threats-to-validity
and reproducibility sections, figures with CIs that earn their space, and the
distinctive epistemic honesty is now structural (every limitation is either
measured or named). Minor: dense in places; Sec. VIII packs eight subsections.

## 6. Research Contribution — 7.5/10 (was 6)

A defensible new problem (leakage-aware contestability), a mechanism with
guarantees, and a cross-dataset zero-unsound record. Impact ceiling remains:
no human evidence, no deployment, and the non-monotone case — which gates
practical coverage above ~50% of realistic contests — is future work.

## 7. Venue readiness (calibrated, not promised)

| Venue | P(accept) | Note |
|---|---|---|
| Tier-1 IEEE (S&P/ICDE-level) | 30–40% | No longer auto-rejected on evidence; dies if a reviewer demands human/deployment evidence or deeper theory |
| Tier-2 IEEE international | 75–80% | Strong accept profile: complete, honest, measured |
| Regional/Scopus IEEE | 95% | Comfortably above bar |
| IEEE Access (journal) | ~75% | Ready now |
| TDSC/TTS | 25–30% | Wants the human study or the non-monotone generalization |

## 8. Scorecard

| Criterion | v1 | v2 | What moved it | What caps it |
|---|---|---|---|---|
| Novelty | 7 | **8** | C1 + C2 as algorithmic contributions | classical ingredients; lower bound is a remark |
| Technical | 6 | **8** | exact verifier; 4 proved results; measured threat model | no region geometry; greedy sample-relative |
| Literature | 6 | **8.5** | 5 strands, verified metadata | 2 thin preprint entries |
| Experiments | 4.5 | **8** | 3 datasets × 10 seeds × CIs; adversarial; ablations; extraction; DiCE | E7 unrun; no load test; simulated contest distributions |
| Writing | 8 | **9** | structure, TTV, reproducibility | density |
| Impact | 6 | **7.5** | named frontier; artifact; policy hook | no humans, no deployment |
| **Overall** | **6** | **8** | | |

## 9. The honest gap to 9+ (what this session could not produce)

1. **E7 expert panel, run** (calendar + humans + ethics clearance). The single
   highest-leverage remaining item for Experiments and Impact.
2. **Non-monotone generalization** (exact tree-ensemble box bounds) — the P2
   theory paper in `ROADMAP.md` Phase 8; lifts Novelty and Technical to 9.
3. **Leakage lower bound as a theorem** (formal responder model).
4. **Load test at realistic concurrency** on multi-worker deployment.
5. **A pilot or high-fidelity production simulation** for Impact.

Items 1 and 5 are human/calendar-bound; 2–4 are research work scoped in
Phases 8–10 of the roadmap. Claiming 9s today without them would violate the
project's own honesty standard; an 8/10 overall with this evidence base is a
defensible, submittable paper.

**Recommendation: Accept at Tier-2 IEEE; competitive submission at Tier-1.**
