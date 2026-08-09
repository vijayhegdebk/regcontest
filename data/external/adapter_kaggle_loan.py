"""Adapter: real Kaggle Indian loan dataset -> RegContest schema (enhance missing fields ONLY).

Source dataset: Kaggle `architsharma01/loan-approval-prediction-dataset` (4,269 rows, numeric CIBIL,
real `loan_status` label). Download it first (Kaggle requires auth):

    kaggle datasets download -d architsharma01/loan-approval-prediction-dataset -p data/external --unzip

Then:

    python data/external/adapter_kaggle_loan.py --in data/external/loan_approval_dataset.csv \
           --out data/external/applications_real_mapped.csv --rate 0.12 --term-unit years

What is REAL vs ENHANCED (see data/external/README.md §3):
  monthly_income       = income_annum / 12                  REAL (derived)
  requested_emi        = EMI(loan_amount, term, rate)        REAL (derived)
  cibil_score          = cibil_score                         REAL (direct)
  existing_emi_monthly = synthesised (nudged by dependents)  ENHANCED  -> existing_emi_is_enhanced=1
  employment_tenure_m  = synthesised (nudged by self_emp)    ENHANCED  -> tenure_is_enhanced=1
  label                = loan_status (Approved=1)            REAL

Only the two missing required fields are synthesised; everything else is real or real-derived.
Stdlib-only. Enhanced fields use a fixed seed so the mapping is reproducible.
"""

from __future__ import annotations
import argparse
import csv
import os
import random
import sys

FOIR_CAP = 0.50


def emi(principal: float, annual_rate: float, n_months: int) -> float:
    """Standard amortised EMI. annual_rate e.g. 0.12; n_months > 0."""
    if n_months <= 0:
        return 0.0
    r = annual_rate / 12.0
    if r == 0:
        return principal / n_months
    f = (1 + r) ** n_months
    return principal * r * f / (f - 1)


def _num(s, default=0.0):
    try:
        return float(str(s).strip())
    except (ValueError, TypeError):
        return default


def adapt(in_path: str, rate: float, term_unit: str, seed: int = 7):
    rng = random.Random(seed)
    out_rows = []
    with open(in_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        # Kaggle file has leading spaces in some headers — normalise.
        fieldmap = {h: h.strip() for h in (reader.fieldnames or [])}
        for raw in reader:
            row = {fieldmap[k]: v for k, v in raw.items()}

            income_annum = _num(row.get("income_annum"))
            loan_amount = _num(row.get("loan_amount"))
            loan_term = _num(row.get("loan_term"))
            cibil = _num(row.get("cibil_score"))
            dependents = int(_num(row.get("no_of_dependents")))
            self_employed = str(row.get("self_employed", "")).strip().lower() == "yes"
            education = str(row.get("education", "")).strip()
            status = str(row.get("loan_status", "")).strip().lower()

            # --- REAL (derived) ----------------------------------------------------------------
            monthly_income = round(income_annum / 12.0, 2)
            n_months = int(loan_term * 12) if term_unit == "years" else int(loan_term)
            requested_emi = round(emi(loan_amount, rate, n_months), 2)

            # --- ENHANCED: existing EMI burden (absent in source) ------------------------------
            # ~18% of monthly income, +2% per dependent, gaussian spread, clipped >= 0.
            mu = (0.18 + 0.02 * dependents) * monthly_income
            existing_emi = round(max(0.0, rng.gauss(mu, 0.10 * monthly_income)), 2)

            # --- ENHANCED: employment tenure months (absent in source) -------------------------
            base = 30 if self_employed else 42  # salaried tend to show longer recorded tenure
            tenure = int(max(0, rng.gauss(base, 24)))

            foir = round((existing_emi + requested_emi) / monthly_income, 4) if monthly_income > 0 else 1.0
            label = 1 if status == "approved" else 0

            out_rows.append({
                # 5 monotone model features
                "monthly_income": monthly_income,
                "existing_emi_monthly": existing_emi,
                "requested_emi": requested_emi,
                "cibil_score": cibil,
                "employment_tenure_months": tenure,
                # real context carried through
                "no_of_dependents": dependents,
                "education": education,
                "self_employed": int(self_employed),
                "loan_term_years": loan_term if term_unit == "years" else round(loan_term / 12, 2),
                "residential_assets_value": _num(row.get("residential_assets_value")),
                "commercial_assets_value": _num(row.get("commercial_assets_value")),
                "luxury_assets_value": _num(row.get("luxury_assets_value")),
                "bank_asset_value": _num(row.get("bank_asset_value")),
                # derived + provenance + label
                "foir": foir,
                "existing_emi_is_enhanced": 1,
                "tenure_is_enhanced": 1,
                "label": label,
                "subject_ref": str(row.get("loan_id", "")).strip(),
            })
    return out_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default=os.path.join(os.path.dirname(__file__), "loan_approval_dataset.csv"))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "applications_real_mapped.csv"))
    ap.add_argument("--rate", type=float, default=0.12, help="assumed annual interest rate for EMI derivation")
    ap.add_argument("--term-unit", choices=["years", "months"], default="years")
    args = ap.parse_args()

    if not os.path.exists(args.inp):
        print("Input CSV not found:", args.inp)
        print("\nDownload it first (Kaggle auth required):")
        print("  kaggle datasets download -d architsharma01/loan-approval-prediction-dataset \\")
        print("      -p data/external --unzip")
        print("Then re-run this adapter. See data/external/README.md.")
        sys.exit(2)

    rows = adapt(args.inp, args.rate, args.term_unit)
    if not rows:
        print("No rows produced — check the input schema.")
        sys.exit(1)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    n = len(rows)
    approvals = sum(r["label"] for r in rows)
    breaches = sum(1 for r in rows if r["foir"] > FOIR_CAP)
    print(f"Mapped {n} real records -> {args.out}")
    print(f"  approval_rate (real label): {approvals / n:.3f}")
    print(f"  foir_breach_rate (after EMI derivation): {breaches / n:.3f}")
    print("  REAL: monthly_income, requested_emi, cibil_score, label, asset/dependent/education context")
    print("  ENHANCED (2 fields): existing_emi_monthly, employment_tenure_months")


if __name__ == "__main__":
    main()
