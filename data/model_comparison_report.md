# Model Comparison (Axis A) — real measured results

**Fills:** Third-Review deck claim #13 (was ‹measure›) and fixes gap **G1** (the old "AUC 0.9956" was on
monotone-separable synthetic data — trivially high, no visible trade-off).
**Reproduce:** `.venv/Scripts/python.exe data/model_comparison.py --csv <data.csv>` → `model_comparison_*.json`.

All three models consume the **same 5 monotone features** (`config.MONOTONE_DIRECTIONS`), 75/25 stratified
split. KS is the credit-scoring Kolmogorov–Smirnov (separation of good/bad score distributions).

---

## 1. On the REAL Kaggle data (real `loan_status` labels, n=4,269, approval 62%)

| Model | AUC | KS | Monotone? |
|---|--:|--:|---|
| Logistic Regression | 0.9732 | 0.8976 | n/a |
| XGBoost (unconstrained) | **0.9932** | 0.9348 | **no** — grid-verified *violating* |
| **XGBoost (monotone) ← chosen** | 0.9574 | 0.9197 | **yes** — grid-verified |

**The headline for the viva:** the monotone constraint costs **≈ 3.6 AUC points** vs the unconstrained model
(0.9932 → 0.9574) — *a real, measured price*. That is exactly the thesis trade-off: **a small, quantified
accuracy cost buys soundness.** The unconstrained model is empirically *non-monotone* (fails the grid check),
so it cannot support the model-free re-decision theorem; the chosen model can, and still scores well
(AUC 0.957, KS 0.92).

## 2. On our SYNTHETIC v2 data (n=8,000, approval 29%)

| Model | AUC | KS | Monotone? |
|---|--:|--:|---|
| Logistic Regression | 0.9420 | 0.7763 | n/a |
| XGBoost (unconstrained) | 0.9477 | 0.7727 | no |
| **XGBoost (monotone) ← chosen** | 0.9505 | 0.7998 | yes (grid-verified) |

On synthetic data the three are nearly tied (the monotone model is even marginally best, because v2's label
has a monotone core). **This is precisely why the comparison must be reported on real data** — the synthetic
set does not expose a governance trade-off, so quoting a synthetic AUC alone (the old 0.9956) overstates the
model and hides the cost-of-soundness story.

## 3. What to put on the deck (Axis A)

- Use the **real-data** table in §1. State n, the split, and that labels are the dataset's real `loan_status`.
- Lead with the one sentence: *"monotonicity costs 3.6 AUC points and buys a model that is provably
  re-decidable; the unconstrained model is more accurate but empirically non-monotone."*
- Keep the synthetic table in backup to show the contrast if asked (defends against "your data was built to
  fit your model").

## 4. Honesty notes

- The Kaggle set is semi-synthetic and CIBIL-dominated, so absolute AUCs are high for all models; the
  **gap between models**, not the absolute value, is the result that matters.
- Two of the five features (`existing_emi_monthly`, `employment_tenure_months`) are enhanced (synthetic) on
  the real-data run — disclosed; they are largely uninformative for the real label, so the signal is carried
  by the real `cibil_score`, `monthly_income`, `requested_emi`.
