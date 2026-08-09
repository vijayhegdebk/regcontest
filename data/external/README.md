# External Real Dataset — Indian Retail Credit (chosen source + mapping)

**Goal of this folder:** replace the *fully* synthetic backbone with a **real, standard-source Indian
dataset**, and **enhance only the fields it is missing** — not invent everything. This directly answers
"search for the correct Indian nearest dataset from standard sources, and enhance required fields only."

---

## 1. What standard sources actually offer (the finding)

| Source | What it publishes | Usable as our training data? |
|---|---|---|
| **Indian Govt — data.gov.in / RBI (OGD Platform)** | **Aggregate macro** statistics only: year-wise growth of personal/housing/vehicle loans, state/district/occupation-wise credit totals (from RBI SIBC returns covering ~95% of bank credit). | **No** — application-level individual records are not released (privacy). **But ideal as *calibration anchors*** to validate our marginals (closes gap G4 with authoritative citations). |
| **Kaggle — `architsharma01/loan-approval-prediction-dataset`** | **4,269 application-level records, 13 columns, with a real numeric CIBIL score (300–900) and a real `loan_status` label.** Indian context (CIBIL, ₹ incomes, asset classes). | **Yes** — this is our chosen real backbone. |
| Kaggle — "Dream Housing Finance / Loan Prediction" (classic) | ApplicantIncome, CoapplicantIncome, LoanAmount, Loan_Amount_Term, **binary `Credit_History`** (no numeric CIBIL), Property_Area. | Weaker — no numeric CIBIL score, so it cannot drive our `cibil_score (+1)` monotone feature. Kept as a *secondary* cross-check option. |
| Kaggle — "Credit/Loan Dataset – Rural India" | Rural-creditworthiness fields. | Possible Phase-2 robustness check; schema not CIBIL-centric. |

**Decision:** primary real backbone = **`architsharma01/loan-approval-prediction-dataset`**; Indian government
aggregates = **calibration anchors only** (not training rows).

## 2. The chosen dataset — exact schema (13 columns)

`loan_id, no_of_dependents, education, self_employed, income_annum, loan_amount, loan_term,
cibil_score, residential_assets_value, commercial_assets_value, luxury_assets_value,
bank_asset_value, loan_status`

- `cibil_score`: numeric 300–900 (real). `income_annum`, `loan_amount`: ₹. `loan_term`: years.
- `loan_status`: **real label** — Approved / Rejected.
- License: **must be verified on the Kaggle page before any publication** (could not be machine-read;
  treat as an open action item — see §5).

## 3. Mapping to our 5 monotone model features — what is REAL vs ENHANCED

This is the crux of "enhance required fields only": **3 of our 5 features and the label come straight from
the real data; only 2 fields are missing and must be enhanced.**

| Our feature (monotone dir.) | Source in real dataset | Provenance |
|---|---|---|
| `monthly_income (+1)` | `income_annum ÷ 12` | **REAL** (derived) |
| `requested_emi (−1)` | EMI(`loan_amount`, `loan_term`, assumed rate) via amortisation formula | **REAL** (derived) |
| `cibil_score (+1)` | `cibil_score` | **REAL** (direct) |
| `existing_emi_monthly (−1)` | *absent in dataset* | **ENHANCED** (disclosed synthetic, nudged by `no_of_dependents`) |
| `employment_tenure_months (+1)` | *absent in dataset* | **ENHANCED** (disclosed synthetic, nudged by `self_employed`) |
| **label** | `loan_status` | **REAL** |

**Real context carried through (no synthesis):** `no_of_dependents`, `education`, `self_employed`,
`loan_term`, `residential/commercial/luxury/bank_asset_value`.

→ Only **2 required fields are enhanced** (existing EMI, employment tenure); everything else is real or
real-derived. The two enhanced fields are flagged per-row by `*_is_enhanced` columns the adapter emits.

## 4. How to produce the mapped dataset

The CSV must be downloaded first (Kaggle requires auth — cannot be fetched here):

```bash
# 1. Download the CSV (Kaggle API or manual) into this folder as: loan_approval_dataset.csv
#    kaggle datasets download -d architsharma01/loan-approval-prediction-dataset -p data/external --unzip
# 2. Map + enhance into our schema:
python data/external/adapter_kaggle_loan.py --in data/external/loan_approval_dataset.csv \
       --out data/external/applications_real_mapped.csv --rate 0.12 --term-unit years
```

Output columns match the v2 schema where possible, plus provenance flags. If the input CSV is absent the
adapter prints the exact download command and exits cleanly.

## 5. Open action items (integrity)

- [ ] **Verify the Kaggle licence** on the dataset page; record it here. Do not publish results on it until confirmed.
- [ ] **Pin Indian-government calibration anchors** (RBI/data.gov.in) with exact figures + URLs in
      [`../datacard.md`](../datacard.md) §2 (replaces the "plausibility range" placeholders).
- [ ] Decide the assumed interest **rate** for the EMI derivation (default 12% p.a.) and disclose it.
- [ ] Note that `loan_status` is the dataset author's label, not a regulator's — state this in the paper.
- [ ] **Loan-amount scale caveat (found during adapter test):** this dataset's `loan_amount`/`income_annum`
      are large (asset-backed scale, ₹ lakhs–crores), so the EMI-derived `requested_emi` makes most rows
      breach our 0.50 FOIR cap (which is tuned for *small unsecured* personal loans). Resolve before using
      these as personal-loan rows: either (a) re-scope to a secured/larger-ticket policy, (b) filter to the
      lower-ticket subset, or (c) re-tune the assumed rate / enhanced `existing_emi` parameters. Decide and
      disclose — do not silently rescale.

## Sources
- Kaggle: https://www.kaggle.com/datasets/architsharma01/loan-approval-prediction-dataset
- Govt (OGD) loan keyword: https://www.data.gov.in/keywords/loan
- RBI personal-loan growth (example): https://www.data.gov.in/resource/year-wise-growth-personal-loans-housing-and-vehicle-loans-during-may-2024
- Kaggle (secondary): https://www.kaggle.com/datasets/heydido/creditloan-dataset-rural-india
