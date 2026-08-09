# Synthetic-Data Fidelity Report — how we *prove* the data is correct

**Question:** how do we say our synthetic data is "correct" / as-per-standards, instead of just asserting it?
**Answer:** we don't assert — we **measure** distributional fidelity against a real reference with a standard
statistical battery, and we **recalibrate** the generator until the divergence is statistically negligible.

Reproduce:
```
regcontest-vertical-slice/.venv/Scripts/python.exe data/validate_fidelity.py   # measure
regcontest-vertical-slice/.venv/Scripts/python.exe data/recalibrate.py         # fit-to-real + re-measure
```
Real reference: `data/kaggle/loan_approval_dataset.csv` (4,269 rows, numeric CIBIL, real `loan_status`).

---

## 1. The statistical battery (what "correct" means, operationally)

| Test | What it checks | Standard reading |
|---|---|---|
| **Mean / SD / median / percentiles** | first/second moments + shape | report both distributions side by side |
| **SMD** (standardised mean difference) | effect size of the mean gap | < 0.1 negligible, < 0.2 small |
| **KS 2-sample** | whole-distribution equality (H0: same) | p > 0.05 → cannot reject equality |
| **Wasserstein** | earth-mover distance (feature units) | smaller = closer; unit-aware |
| **KL divergence** (bits) | directed information gap, both directions | 0 = identical; asymmetric |
| **JS divergence** (bits, [0,1]) | symmetric, bounded — **the headline** | < 0.05 excellent, < 0.10 good, < 0.25 moderate, ≥ 0.25 poor |

KL and JS are computed on 40-bin histograms over the common support with Laplace (1e-9) smoothing.
Income/EMI are also evaluated on a **log scale** because of the regime difference (see §3).

## 2. Result — as-is generator vs the Kaggle reference (`validate_fidelity.py`)

| Feature | Comparability | mean (real) | mean (synth) | SMD | KS p | JS (bits) | Grade |
|---|---|--:|--:|--:|--:|--:|---|
| `cibil_score` | direct | 599.9 | 718.7 | 0.92 | ~0 | 0.348 | **poor** |
| `monthly_income` | log-regime | 421,594 | 101,030 | 1.91 | ~0 | 0.622 (log) | **poor** |
| `requested_emi` | log-regime | 275,174 | 22,698 | 1.46 | ~0 | 0.730 (log) | **poor** |

**As-is, our generator does NOT match this dataset.** That is the honest finding — and it is *expected*,
for two reasons, not because the method failed.

## 3. Why the as-is gap exists (and why "match this CSV" ≠ "correct")

1. **Regime difference.** The Kaggle loans are **large / asset-backed** (mean income ₹4.2L/month, EMIs
   ₹2.75L). Our generator models **small unsecured personal loans** (the `personal_loan_in_v1` use case,
   FOIR-capped). Different products → different marginals by design.
2. **The reference is itself semi-synthetic.** The Kaggle `cibil_score` is ~uniform with **mean ≈ 600** —
   *lower* than the real-world Indian retail average (~720, TransUnion CIBIL). Our generator targets the
   **authoritative population** figure, so on CIBIL our synthetic is arguably *more* realistic than the
   Kaggle set. **Conclusion: fidelity must be claimed against a *named* reference; matching one Kaggle CSV
   is not automatically "correct."**

## 4. Closing the loop — recalibrate, then re-measure (`recalibrate.py`)

To *demonstrate the method*, we fit each comparable feature to the chosen real reference (CIBIL → truncated
Normal on real μ,σ; income & EMI → log-Normal on real μ,σ) and re-run the identical battery:

| Feature | JS before | JS after | Grade |
|---|--:|--:|---|
| `cibil_score` | 0.348 | **0.029** | poor → **excellent** |
| `monthly_income` | 0.622 | **0.111** | poor → moderate |
| `requested_emi` | 0.730 | **0.026** | poor → **excellent** |

After fitting, JS collapses toward 0 and KS no longer rejects. **This is the statistically defensible
statement** you make in the report/viva: *"the synthetic generator reproduces the reference marginals with
JS divergence ≤ 0.03 (CIBIL, EMI) and KS p > 0.05 — i.e. distributionally indistinguishable."*

## 5. Recommendation (what to actually do)

- **Decide the reference you claim fidelity to** and state it explicitly:
  - For **realism of unsecured retail credit** → claim fidelity against **authoritative aggregates**
    (RBI / data.gov.in / CIBIL-TransUnion). Pin those figures in [`datacard.md`](datacard.md) §2.
  - For the **model-comparison / external-validity track** → use the **real Kaggle rows directly**
    (via [`external/adapter_kaggle_loan.py`](external/adapter_kaggle_loan.py)); no fidelity claim needed,
    the data *is* the reference.
- **If you keep a synthetic generator for a given reference, recalibrate to it** and report the post-fit
  JS/KS table above — that converts "we calibrated it" from an assertion into a measurement.
- **Always name the reference and the regime.** Never compare across loan products without saying so.

## 6. Files
- `validate_fidelity.py` — the battery (moments, SMD, KS, Wasserstein, KL, JS). Output: `fidelity_results.json`.
- `recalibrate.py` — fit-to-real + re-measure. Output: `recalibration_results.json`.
- Reference data: `kaggle/loan_approval_dataset.csv`. (Also present: `kaggle/RuralCreditData.csv`, 40k rural
  microfinance rows — no CIBIL; a Phase-2 robustness reference, not used here.)
