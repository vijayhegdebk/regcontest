# Dataset — Next Action Item (Phase-1 → ESA / Journal)

**Question this folder answers:** *Is a dataset available, or must we enhance the existing one — and if so, how?*

**Short answer:** A dataset **is available and already works** — the disclosed synthetic generator
([`regcontest-vertical-slice/regcontest/synthetic.py`](../regcontest-vertical-slice/regcontest/synthetic.py))
produced the **real** E1/E3/E4/E5 numbers now sitting in
[`eval_results.json`](../regcontest-vertical-slice/eval_results.json). For the headline claims
(overhead, inside-region soundness, escalation completeness, RBI §6 coverage) the data is **sufficient and done**.

**But we should enhance it** — in a *scoped* way — to close four specific gaps that the Third Review,
the ESA panel, and the journal reviewers will press on. This is not a rebuild; it is an extension that
**keeps the existing 5 monotone model features unchanged** (so the soundness theorem still holds) and adds
realism + signal + external grounding around them.

> Grounded in prior discussions: **Premortem #3** ("dataset gets dismissed early and revenges later" —
> build a *synthetic-but-Indian-realistic* set, never Lending Club/US data) and **Premortem #4**
> ("model too simple to need governing"). See [`planning/premortem.md`](../planning/premortem.md).

---

## 0. Our base dataset vs what we enhanced (at a glance)

**There is no third-party dataset.** Our dataset is **100% our own disclosed synthetic generator** for the
`personal_loan_in_v1` use case. The enhancement is a **second layer on top of that same generator** — we did
not replace anything.

```
 BASE  (v1)  regcontest-vertical-slice/regcontest/synthetic.py   ──►  produced the real E1/E3/E4/E5 results
   5 monotone model features:
   monthly_income(+1), existing_emi_monthly(−1), requested_emi(−1), cibil_score(+1), employment_tenure_months(+1)
   label = FOIR ≤ 0.50 AND monotone-latent > 0      → monotone-SEPARABLE (clean)
                              │
                              │  ENHANCED ON TOP (additive, theorem-preserving)
                              ▼
 ENHANCED (v2)  data/generate.py   ──►  data/samples/applications_v2.csv
   • SAME 5 monotone features, unchanged (same marginals, same directions)  ← kept so the soundness theorem holds
   • + 10 Indian-realistic CONTEXT features:
       age_years, dependents, employment_type, num_open_loans, prior_default,
       residence_type, city_tier, loan_purpose, requested_tenure_months, joint_application
   • label NOW = FOIR-cap (hard) + monotone-latent + CONTEXT signal + 6% noise   → realistic, NOT trivially separable
   • + kept clean target `label_approvable_core` and derived `foir` for the soundness experiments
```

| | **Base (v1)** | **Enhanced (v2)** |
|---|---|---|
| File | `synthetic.py` | `data/generate.py` |
| Origin | Our own synthetic (no external data) | Same — second layer on top |
| Model features | 5 monotone | **same 5, untouched** |
| Context features | 0 | **+10** |
| Label | monotone-separable, clean | monotone core **+ context + noise** |
| Columns in CSV | (features only, label computed in trainer) | **19** (5 + 10 + foir + 2 labels + ref) |
| Purpose | soundness / latency / coverage (E1,E3,E4,E5) — **done** | Model Comparison (Axis A), external validity, E6 recourse |

**One line:** *Our dataset is a self-authored synthetic Indian-retail-credit generator; on top of its 5
monotone model features (left untouched so the soundness theorem still holds) we added 10 realistic context
features and a noisier, context-driven label so the model comparison and recourse evaluation become genuine
measured results instead of trivial ones.*

---

## 1. What we have today (the honest baseline)

| Item | State |
|---|---|
| Generator | `synthetic.py` — stdlib, disclosed, seeded; **5 features** only |
| Features | `monthly_income (+1)`, `existing_emi_monthly (−1)`, `requested_emi (−1)`, `cibil_score (+1)`, `employment_tenure_months (+1)` |
| Marginals | CIBIL ~N(720,60), income triangular ₹25k–2.25L, FOIR near the 0.50 cap |
| Label (training) | `build_label()` = FOIR ≤ 0.50 **and** monotone latent > 0 — i.e. **constructed to be monotone-separable** |
| Results produced | E1 overhead, E3 inside-region soundness, E4 escalation, E5 §6 coverage, redecision latency — **all real, all measured** |

## 2. Why this baseline is *not enough* for the full Third-Review / journal story

Four gaps, each tied to a specific deliverable or anticipated question:

| # | Gap | Hurts which deliverable | The reviewer line that lands |
|---|---|---|---|
| G1 | **Model Comparison (Axis A) is trivial.** With a monotone-separable label on 5 clean features, LogReg ≈ XGBoost ≈ XGBoost-monotone all hit near-perfect AUC. There is no *measured* gap to show. | R1-T5 Model Comparison | "Your data was generated to fit your model's assumptions, so of course it works." |
| G2 | **External validity is asserted, not shown.** The decks claim methodology was "cross-checked on German/Home Credit." Nothing in the repo does this. | Q4 (external validity), Premortem #3 | "Results are on synthetic data — what backs the realism claim?" |
| G3 | **E6 (recourse quality) has no data substrate.** There is no held-out rejection set + post-hoc adverse-action baseline to score counterfactuals against. | R1-T3 (E6) | "How do you *measure* that your counterfactuals beat a post-hoc reason list?" |
| G4 | **Calibration is claimed, never validated.** "Calibrated to RBI/CIBIL distributions" has no table behind it. | Integrity / Q4 | "Show me the marginals vs the cited statistics." |

## 3. Decision

**Enhance — scoped, additive, theorem-preserving.** Do **not** swap in a public US dataset
(Premortem #3) and do **not** touch the 5 monotone model inputs (would break the soundness theorem alignment in
[`config.py`](../regcontest-vertical-slice/regcontest/config.py)).

The enhancement has three layers:

1. **Enrich the synthetic generator** (`data/generate.py`, in this folder) — keep the 5 monotone features
   *identical*, add Indian-realistic **context features** (employment type, dependents, open loans, prior
   default, city tier, residence, loan purpose, requested tenure, joint-application flag, age), and make the
   label depend partly on those context features **plus tunable noise**. Effect: the 5-feature production
   model now has a *real, defensible* accuracy ceiling → **G1 solved** (Axis A becomes a genuine measured gap),
   and the data looks like real Indian retail credit → strengthens **G2**.

2. **Use a real Indian dataset as the external backbone** — primary choice
   **Kaggle `architsharma01/loan-approval-prediction-dataset`** (4,269 application-level rows with a *real
   numeric CIBIL score* and a *real `loan_status` label*). We map it onto our schema and **enhance only the 2
   fields it lacks** (existing EMI, employment tenure); the other 3 monotone features + the label are real.
   Indian-government data (data.gov.in / RBI) is **aggregate-only**, so it serves as *calibration anchors*,
   not training rows. UCI German Credit remains a secondary cross-check. See
   [`external/README.md`](external/README.md) + [`external/adapter_kaggle_loan.py`](external/adapter_kaggle_loan.py).
   → **G2 solved with real Indian data**.

3. **Carve an evaluation split for E6** — a held-out set of *rejected* applications plus a generated
   post-hoc adverse-action reason baseline, so DiCE counterfactuals can be scored on the rubric
   (specificity · actionability · domain-validity). → **G3 solved**.

Plus a **calibration report** (`data/datacard.md`) tabulating generated marginals against cited
RBI/CIBIL statistics → **G4 solved**.

## 4. How — concrete steps & acceptance criteria

| Step | Action | Output | Done when |
|---|---|---|---|
| S1 | Run enhanced generator | `samples/applications_v2.csv`, `samples/datacard.json` | CSV present; 5 monotone features byte-identical in spirit to `synthetic.py`; context features populated |
| S2 | Validate calibration | `datacard.md` table | Each marginal within stated tolerance of its cited source |
| S3 | Retrain Axis-A models on v2 (LogReg, XGBoost, XGBoost-monotone) | AUC/KS table | A **measured, non-trivial** AUC gap exists; monotone model passes the grid check |
| S4 | German Credit adapter + methodology re-run | `external/` results | Monotone-XGBoost + policy runs end-to-end on mapped German Credit |
| S5 | E6 split + post-hoc baseline | `eval/recourse/` | Rubric scores computed; preference count reported |
| S6 | Wire v2 into `make eval`; refresh `eval_results.json` and the Third-Review deck `‹measure›` cells | updated deck | `node scripts/build_third_review_deck.js` renders real numbers |

**S1–S2 are the immediate next action** (runnable now, no new dependencies). S3–S6 are the follow-on build
(need the venv: xgboost/sklearn) and feed the ESA + journal, not necessarily *today's* review.

## 5. Integrity guardrails (unchanged from frameworks)

- Synthetic numbers are **never** presented as production performance — the data card says so on its face.
- Seeds fixed; marginals disclosed; the generator is the methodology, auditable line-by-line.
- Any measured AUC gap, escalation rate, or rubric score is reported **as-is**, including unflattering values.

See also: [`experimental-results-framework.md`](../RegContest-Phase1/third-review/experimental-results-framework.md)
(E2/E6 protocols), [`model-comparison-framework.md`](../RegContest-Phase1/third-review/model-comparison-framework.md).
