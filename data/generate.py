"""Enhanced disclosed synthetic Indian-retail-credit generator (v2).

Why this file exists
--------------------
The v1 generator (`regcontest-vertical-slice/regcontest/synthetic.py`) produces the 5 monotone
model features and a *monotone-separable* label. That is correct for the soundness theorem but makes
Model Comparison (Axis A) trivial and leaves external-validity / recourse evaluation without a substrate.

This v2 generator is **additive and theorem-preserving**:
  * the 5 monotone model features keep IDENTICAL names, directions, and plausible marginals;
  * it adds Indian-realistic CONTEXT features (employment type, dependents, open loans, prior default,
    city tier, residence, loan purpose, requested tenure, joint application, age);
  * the label depends on the monotone core PLUS context signal PLUS tunable noise, so a 5-feature
    model has a real (defensible) accuracy ceiling -> Axis A becomes a genuine measured gap.

Stdlib-only (no numpy/pandas) so it runs from a fresh clone with zero install. Emits a CSV and a
machine-readable data card. Synthetic numbers are NEVER production performance — see datacard.md.

Run:
    python data/generate.py --n 8000 --seed 7 --out data/samples
"""

from __future__ import annotations
import argparse
import csv
import json
import os
import random
from typing import Dict, List

# --- The 5 monotone model features (must stay aligned with config.MONOTONE_DIRECTIONS) -------------
MONOTONE_DIRECTIONS = {
    "monthly_income": +1,
    "existing_emi_monthly": -1,
    "requested_emi": -1,
    "cibil_score": +1,
    "employment_tenure_months": +1,
}
MODEL_FEATURES = list(MONOTONE_DIRECTIONS.keys())
FOIR_CAP = 0.50

EMPLOYMENT_TYPES = ["salaried", "self_employed", "gig"]
RESIDENCE_TYPES = ["owned", "rented", "family"]
LOAN_PURPOSES = ["medical", "education", "consumer_durable", "travel", "debt_consolidation", "other"]


def _foir(existing_emi: float, requested_emi: float, income: float) -> float:
    return (existing_emi + requested_emi) / income if income > 0 else 1.0


def generate(n: int = 8000, seed: int = 7, noise: float = 0.06) -> List[Dict]:
    """Return n synthetic applications. `noise` = label flip probability (keeps AUC < 1.0)."""
    rng = random.Random(seed)
    apps: List[Dict] = []
    for i in range(n):
        # --- 5 monotone model features: same marginals as v1 synthetic.py -------------------------
        income = round(rng.triangular(25000, 225000, 55000), -2)
        existing = round(max(0, rng.gauss(0.22, 0.12)) * income, -2)
        requested = round(rng.uniform(0.10, 0.35) * income, -2)
        cibil = int(min(900, max(300, rng.gauss(720, 60))))
        tenure = int(max(0, rng.gauss(36, 24)))

        # --- Indian-realistic context features (Premortem #3) -------------------------------------
        age = int(min(65, max(21, rng.gauss(34, 8))))
        dependents = max(0, min(5, int(rng.gauss(1.6, 1.1))))
        employment_type = rng.choices(EMPLOYMENT_TYPES, weights=[0.62, 0.26, 0.12])[0]
        num_open_loans = max(0, min(8, int(abs(rng.gauss(1.3, 1.2)))))
        # prior default correlates (weakly) with lower CIBIL — realistic, not deterministic
        p_default = 0.30 if cibil < 650 else (0.12 if cibil < 730 else 0.04)
        prior_default = 1 if rng.random() < p_default else 0
        residence_type = rng.choices(RESIDENCE_TYPES, weights=[0.34, 0.46, 0.20])[0]
        city_tier = rng.choices([1, 2, 3], weights=[0.4, 0.35, 0.25])[0]
        loan_purpose = rng.choices(LOAN_PURPOSES, weights=[0.18, 0.16, 0.22, 0.12, 0.20, 0.12])[0]
        requested_tenure_months = rng.choice([12, 18, 24, 36, 48, 60])
        joint_application = 1 if rng.random() < 0.18 else 0

        # --- Label: monotone core + context signal + noise ---------------------------------------
        foir = _foir(existing, requested, income)
        latent = (
            1.2 * (income - 60000) / 40000
            - 1.0 * (existing - 15000) / 10000
            - 0.8 * (requested - 12000) / 8000
            + 1.5 * (cibil - 720) / 60
            + 0.6 * (tenure - 36) / 24
        )
        # context contribution — signal a 5-feature model cannot see -> creates the Axis-A gap
        context = (
            -1.4 * prior_default
            - 0.25 * num_open_loans
            - 0.30 * (1 if employment_type == "gig" else 0)
            - 0.12 * (1 if employment_type == "self_employed" else 0)
            - 0.10 * dependents
            - 0.15 * (1 if city_tier == 3 else 0)
            + 0.20 * joint_application
        )
        approvable_core = (foir <= FOIR_CAP) and (latent > 0.0)
        # final label blends core decision with context; FOIR cap is a hard floor (never approve over cap)
        score = latent + context
        label = int((foir <= FOIR_CAP) and (score > 0.0))
        # inject label noise so no model reaches AUC ~1.0
        if rng.random() < noise:
            label = 1 - label if foir <= FOIR_CAP else 0  # never flip a FOIR-breach into approve

        apps.append({
            # 5 monotone model features (order matches MODEL_FEATURES)
            "monthly_income": float(income),
            "existing_emi_monthly": float(existing),
            "requested_emi": float(requested),
            "cibil_score": float(cibil),
            "employment_tenure_months": float(tenure),
            # context features
            "age_years": age,
            "dependents": dependents,
            "employment_type": employment_type,
            "num_open_loans": num_open_loans,
            "prior_default": prior_default,
            "residence_type": residence_type,
            "city_tier": city_tier,
            "loan_purpose": loan_purpose,
            "requested_tenure_months": requested_tenure_months,
            "joint_application": joint_application,
            # derived + label
            "foir": round(foir, 4),
            "label_approvable_core": int(approvable_core),
            "label": label,
            "subject_ref": f"cust_{seed}_{i}",
        })
    return apps


def _datacard(apps: List[Dict], seed: int, noise: float) -> Dict:
    n = len(apps)
    def mean(k):
        return round(sum(a[k] for a in apps) / n, 2)
    approvals = sum(a["label"] for a in apps)
    foir_breach = sum(1 for a in apps if a["foir"] > FOIR_CAP)
    defaults = sum(a["prior_default"] for a in apps)
    return {
        "generator": "data/generate.py (v2)",
        "is_synthetic": True,
        "disclaimer": "Synthetic. Calibrated to Indian-retail-credit marginals. NEVER production performance.",
        "n": n,
        "seed": seed,
        "label_noise": noise,
        "model_features_monotone": MONOTONE_DIRECTIONS,
        "context_features": [
            "age_years", "dependents", "employment_type", "num_open_loans", "prior_default",
            "residence_type", "city_tier", "loan_purpose", "requested_tenure_months", "joint_application",
        ],
        "marginals": {
            "mean_monthly_income": mean("monthly_income"),
            "mean_cibil_score": mean("cibil_score"),
            "mean_employment_tenure_months": mean("employment_tenure_months"),
            "approval_rate": round(approvals / n, 4),
            "foir_breach_rate": round(foir_breach / n, 4),
            "prior_default_rate": round(defaults / n, 4),
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=8000)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--noise", type=float, default=0.06)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples"))
    args = ap.parse_args()

    apps = generate(n=args.n, seed=args.seed, noise=args.noise)
    os.makedirs(args.out, exist_ok=True)

    csv_path = os.path.join(args.out, "applications_v2.csv")
    cols = list(apps[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(apps)

    card = _datacard(apps, args.seed, args.noise)
    card_path = os.path.join(args.out, "datacard.json")
    with open(card_path, "w", encoding="utf-8") as f:
        json.dump(card, f, indent=2)

    print(f"Wrote {len(apps)} rows -> {csv_path}")
    print(f"Data card -> {card_path}")
    print(json.dumps(card["marginals"], indent=2))


if __name__ == "__main__":
    main()
