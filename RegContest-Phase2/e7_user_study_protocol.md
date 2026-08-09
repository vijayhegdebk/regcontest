# E7 — User / Expert-Panel Study Protocol (Phase-2, human half of recourse quality)

**Status:** protocol only — no study has been run; no human data exists. This
document pre-registers the design so results, when collected, cannot be
retro-fitted. The mechanical half (E6) is
`../regcontest-vertical-slice/scripts/eval_recourse.py`.

## Question

Do banking-domain assessors judge RegContest artifact counterfactuals more
*actionable, specific and trustworthy* than the post-hoc adverse-action notice
a rejected applicant receives today?

## Design

- **Participants:** 8–12 assessors: retail-credit officers, grievance/nodal
  officers, or M.Tech/industry practitioners with lending exposure. No
  customers (no real rejection data — synthetic vignettes only; disclosed).
- **Materials:** 10 rejection vignettes sampled from the synthetic generator
  (seeded, published). For each vignette, two treatments:
  - **A (baseline):** adverse-action notice with top-2 reason codes, as issued
    today (no numeric targets, no evidence route).
  - **B (RegContest):** the artifact's counterfactual list + appeal path
    rendered in plain language (feature labels, numeric targets, evidence
    types, SLA).
- **Procedure:** within-subject, order-randomised, treatment labels blinded
  ("Notice 1"/"Notice 2"). Per vignette, assessors rate each treatment on a
  7-point Likert scale for: actionability, specificity, perceived fairness,
  and confidence that following it changes the outcome; then a forced-choice
  preference.
- **Analysis (pre-registered):** Wilcoxon signed-rank on per-assessor mean
  Likert differences (B − A) per criterion; binomial test on preference;
  report effect sizes and all raw distributions. Significance level 0.05,
  Holm-corrected across the four criteria.
- **Success criterion (H4):** B preferred at p < 0.05 with median Likert
  advantage ≥ 1 point on actionability. A null result is reported as-is.

## Ethics / integrity

Synthetic vignettes only — no PII, no real applicants. Assessor participation
is voluntary and anonymised. Results reported with the full instrument and
seeds so the study is reproducible.
