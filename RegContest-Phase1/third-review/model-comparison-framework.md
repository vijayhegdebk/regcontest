# Model / System Comparison Framework — Third Review (R1-T5)

**Maps to:** PES Third-Review deliverable "Model Comparison."
**Important framing:** the PES rubric phrases this as "Model Comparison," which usually means comparing predictive models. For RegContest that framing is a **trap** — the contribution is not a better credit model. We therefore compare on **two axes** and say so explicitly to the panel:

1. **Axis A — Underlying model variants** (a small, honest ML comparison, because the rubric asks for it).
2. **Axis B — System/approach comparison** (the comparison that actually matters: RegContest vs the contestability baselines).

No measurements here; targets [H], assumptions [A].

---

## Axis A — Underlying credit-model comparison (rubric-satisfying)

Purpose: show the chosen model is a reasonable, *governable* base — not to claim ML novelty.

| Model | Why included | Metrics to report |
|---|---|---|
| Logistic Regression | interpretable floor | AUC, KS, accuracy |
| XGBoost (unconstrained) | strong tabular baseline | AUC, KS, accuracy |
| **XGBoost (monotone-constrained)** ← chosen | enables the soundness theorem | AUC, KS, accuracy, **monotonicity-verified** |

Table (fill, do not pre-fill):
| Model | AUC | KS | Acc | Monotone? | Notes |
|---|---|---|---|---|---|
| LogReg | ‹› | ‹› | ‹› | n/a | too simple to need governing (Premortem #4) |
| XGB unconstrained | ‹› | ‹› | ‹› | no | best raw accuracy |
| XGB monotone | ‹› | ‹› | ‹› | **yes (grid-verified)** | small accuracy cost; **buys soundness** |

**Expected message [H]:** monotone XGBoost is within a small margin of unconstrained, and the margin is justified by the soundness guarantee. Report the actual gap honestly.

## Axis B — System/approach comparison (the real contribution)

Purpose: position RegContest against how contestability is handled today and in the literature.

| Approach | Artifact at decision time? | Sound re-decision w/o model? | Regulation-bound? | Time-to-resolution |
|---|---|---|---|---|
| **Status-quo grievance loop** | No | No (manual) | Procedurally | ~14 days [A, motivation] |
| **CAS (post-hoc scoring)** [base] | Score only | No | No | n/a (assessment) |
| **Sudjianto 2026 (bank-side gov)** [base] | No (bank audit) | No | Partial | bank-internal |
| **RegContest (this work)** | **Yes** | **Yes (region) + escalation** | **Yes (RBI §6 in code)** | **sub-second common case [H]** |

This is the table that should anchor the Third-Review comparison slide and the journal paper's results section.

## Comparison protocol
- Axis A: train all three models on the identical synthetic split (`split_indices.json`); report on held-out test; verify monotonicity on a grid.
- Axis B: implement the **CAS baseline** scoring on RegContest decisions (satisfies the GL base-paper replication); contrast capabilities + measured E1/E2/E3/E6 where applicable. Status-quo "14 days" is cited as motivation [A], not measured.

## What must NOT be claimed in comparison
- ❌ "RegContest beats CAS" on a shared metric — they do different things (enact vs measure). Compare *capabilities*, not a single score.
- ❌ Time-to-resolution savings as a deployment result — it is a design property on synthetic flows [H], with the 14-day figure as motivation [A].
- ❌ Accuracy superiority of the credit model — not the point.

## Integrity classification
Axis-A numbers [F] once measured; the 14-day status-quo [A] (motivation, uncited deployment); RegContest capability claims [H] pending E1–E6; CAS baseline results [F] once run.
