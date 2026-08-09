# E7 Expert-Panel Study — Pre-Registration (v2, IEEE track)

**Status: NOT RUN.** This document pre-registers the design. No sessions have
been conducted; no results exist. The paper discloses this explicitly. Running
the study requires human participants, university ethics clearance, and
recruiting — none of which can be produced by computation.

## Research questions

RQ1. Do domain experts judge artifact-served contestation answers more
*correct/defensible* than adverse-action reason-code letters for the same case?
RQ2. Do experts judge them more *actionable* for the customer?
RQ3. Do experts judge the escalation decisions (what the runtime refused to
auto-answer) appropriate?

## Design

Within-subjects, counterbalanced. Each rater sees N=12 contestation cases
(drawn from the committed evaluation runs: 6 auto-decided, 3 escalated,
3 drift-escalated), each in two conditions:
  A. RegContest artifact answer (decision + certificate bound + regulation
     binding + SLA), and
  B. Reason-code letter (industrial-practice proxy: top-3 adverse action
     reasons, no numeric target, no verification path).
Order of conditions randomized per case; case order randomized per rater.

## Participants & power

Target raters: credit-risk officers, compliance officers, loan officers,
auditors, finance faculty. A pilot panel (n = 5–8) estimates the effect size;
the full sample size is then computed for 80% power at alpha = .05 (paired
Wilcoxon on the primary outcome). Planning assumption d = 0.5 gives n ≈ 34;
the pilot may revise this. Recruiting channel: guide + institute network.

## Measures (7-point Likert unless stated)

Primary: perceived correctness/defensibility of the answer (RQ1).
Secondary: actionability (RQ2); appropriateness of escalation, binary + Likert
(RQ3); regulatory usefulness; trust; free-text comments.
Inter-rater reliability: Krippendorff's alpha over the escalation-
appropriateness judgments, reported with bootstrap CI.

## Analysis plan (locked)

Paired Wilcoxon signed-rank per outcome, Holm-corrected across the five
outcomes; effect sizes as matched-pairs rank-biserial correlation with 95%
bootstrap CIs. No subgroup analyses beyond rater profession (exploratory,
labeled as such). Missing responses dropped pairwise. Any deviation from this
plan will be reported as a deviation.

## Ethics

University IRB/ethics application before the first session; informed consent;
no customer PII (all cases come from public/synthetic data); anonymized
responses stored in `ieee/study/responses/` (excluded from the public artifact
until cleared).
