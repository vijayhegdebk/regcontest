# Dataset & Validation — Consolidated Record

**Compiled:** 2026-06-21 (Third-Review day) · **Owner:** RegContest (personal_loan_in_v1)

Single entry point to all dataset, fidelity-validation, and review-claims work. Read top-to-bottom; each
section links to the detailed artifact. Nothing here is asserted that a linked script/file does not back.

---

## 0. TL;DR

- **Our dataset = our own disclosed synthetic generator.** It already produced the real E1/E3/E4/E5 results.
- **We enhanced it additively** (kept the 5 monotone model features; added 10 context features + a noisier,
  context-driven label) so Model Comparison and recourse evaluation become non-trivial.
- **We added a real Indian dataset** (Kaggle, numeric CIBIL + real labels) as the external backbone and map
  it onto our schema, **enhancing only the 2 fields it lacks**.
- **We can now *measure* synthetic-data correctness** (KL/JS divergence, KS, SMD, Wasserstein, moments) and
  **recalibrate** the generator to any named reference until divergence is statistically negligible.
- **We audited the Third-Review deck:** core claims are backed by real measurements; a few captions overclaim
  (Locust load, `make` targets, "calibrated") and must be fixed or evidenced before presenting.

## 1. What is our dataset, and what we enhanced

| Layer | Artifact | Summary |
|---|---|---|
| **Base (v1)** | `../regcontest-vertical-slice/regcontest/synthetic.py` | Own synthetic; 5 monotone features; monotone-separable label. Produced the real E1/E3/E4/E5 numbers. |
| **Enhanced (v2)** | [`generate.py`](generate.py) → [`samples/applications_v2.csv`](samples/applications_v2.csv) | Same 5 features untouched **+ 10 Indian-realistic context features + context-driven noisy label**. 19 columns. |
| **Decision + plan** | [`README.md`](README.md) | Why enhance, the 4 gaps (G1–G4), the 6-step plan, acceptance criteria. |
| **Data card** | [`datacard.md`](datacard.md) | Schema, calibration table, known limitations, intended-use. |

Full base-vs-enhanced breakdown: [`README.md` §0](README.md).

## 2. Real Indian dataset (standard source) + mapping

| Artifact | Summary |
|---|---|
| [`external/README.md`](external/README.md) | Source comparison (Govt = aggregate-only; Kaggle = the trainable one), chosen dataset, **real-vs-enhanced mapping table**, licence + scale caveats. |
| [`external/adapter_kaggle_loan.py`](external/adapter_kaggle_loan.py) | Maps the real Kaggle CSV → our schema; **only `existing_emi_monthly` + `employment_tenure_months` are synthesised**, the rest (incl. label) is real/derived. |
| `kaggle/loan_approval_dataset.csv` | **4,269 rows, numeric CIBIL (300–900), real `loan_status`.** Chosen real backbone. |
| `kaggle/RuralCreditData.csv` | 40,000 rural-microfinance rows (no CIBIL). Phase-2 robustness reference. |

**Mapping at a glance:** `monthly_income`, `requested_emi`, `cibil_score`, **label** = REAL/derived;
`existing_emi_monthly`, `employment_tenure_months` = ENHANCED (flagged per-row). 3 of 5 features + label are real.

## 3. Proving the synthetic data is correct (statistical fidelity)

| Artifact | Summary |
|---|---|
| [`fidelity_report.md`](fidelity_report.md) | The method (moments, SMD, KS, Wasserstein, KL, **JS divergence**), the numbers, the interpretation, the recommendation. |
| [`validate_fidelity.py`](validate_fidelity.py) → `fidelity_results.json` | Measures synthetic vs real reference. |
| [`recalibrate.py`](recalibrate.py) → `recalibration_results.json` | Fits generator to real moments, **re-measures** → JS collapses. |

**Key numbers:** as-is generator vs Kaggle → JS *poor* (CIBIL 0.35, income 0.62, EMI 0.73) due to regime
difference (large asset-backed loans) and the Kaggle set's own ~uniform CIBIL (mean 600 vs our real-world
target ~720). **After fitting to a named reference → JS 0.03 / 0.11 / 0.03 (excellent–moderate), KS no longer
rejects.** Lesson: *claim fidelity against a named reference and report the JS/KS — never just say "calibrated."*

## 4. Review-claims audit (Third Review)

Full matrix: [`../RegContest-Phase1/review-analysis/claims-status.md`](../RegContest-Phase1/review-analysis/claims-status.md).

- ✅ **Backed by real measurements:** overhead 79.8 ms (<100), e2e 81.4 ms (<250), inside-region soundness
  100%, 0 unsound auto-decisions, RBI §6 coverage 100%, sub-ms model-free re-decision, signing, §6 gate,
  monotone model + grid check, journal draft, theorem.
- ⚠️ **Overclaims to fix before presenting:** "Locust load (~100 users/30 min)" (no load test),
  "`make demo`/`make eval`" (no Makefile), "AUC 0.9956" (synthetic monotone-separable → trivially high),
  "calibrated to RBI/CIBIL" (now testable — name the reference + report JS).
- ⛔ **Pending → ESA/journal:** E6 recourse quality, Axis-A LogReg/unconstrained-XGB AUC/KS (now runnable on
  real Kaggle data), per-stage latency, 30-min stability, backup screencast.

## 5. Open action items (owner: us)

- [ ] Verify the Kaggle dataset **licence** before publishing results on it.
- [ ] Pin **authoritative RBI/CIBIL/data.gov.in** figures into `datacard.md` §2 (replace plausibility ranges).
- [ ] Resolve the **loan-amount scale caveat** (Kaggle loans breach the 0.50 FOIR cap) — re-scope, filter, or re-tune.
- [ ] Fix the Third-Review deck **overclaims** (Locust, `make`, AUC caveat, "calibrated").
- [ ] Run **Axis-A** model comparison on the real Kaggle rows; fill the deck `‹measure›` cells.
- [ ] Build **E6** rejection split + post-hoc baseline.

## 6. Reproduce everything

```bash
# enhanced synthetic dataset
python data/generate.py --n 8000 --seed 7

# map the real Kaggle dataset onto our schema (CSV already in data/kaggle/)
python data/external/adapter_kaggle_loan.py --in data/kaggle/loan_approval_dataset.csv \
       --out data/external/applications_real_mapped.csv

# statistical fidelity + recalibration (needs numpy/scipy from the vertical-slice venv)
regcontest-vertical-slice/.venv/Scripts/python.exe data/validate_fidelity.py
regcontest-vertical-slice/.venv/Scripts/python.exe data/recalibrate.py
```
