"""Disclosed synthetic Indian-retail-credit generator.

Marginals are calibrated to be plausible for Indian retail credit (CIBIL mean
~720, FOIR around the 0.50 cap, income in Rs.25k-2.25L/month). This is a
*methodology* — metrics computed on it are real results on synthetic data, never
presented as production performance.
"""

from __future__ import annotations
import random
from typing import Dict, List


def generate(n: int = 1000, seed: int = 42) -> List[Dict]:
    rng = random.Random(seed)
    apps = []
    for i in range(n):
        income = round(rng.triangular(25000, 225000, 55000), -2)
        existing = round(max(0, rng.gauss(0.22, 0.12)) * income, -2)
        requested = round(rng.uniform(0.10, 0.35) * income, -2)
        cibil = int(min(900, max(300, rng.gauss(720, 60))))
        tenure = int(max(0, rng.gauss(36, 24)))
        apps.append({
            "monthly_income": float(income),
            "existing_emi_monthly": float(existing),
            "requested_emi": float(requested),
            "cibil_score": float(cibil),
            "employment_tenure_months": float(tenure),
            "subject_ref": f"cust_{seed}_{i}",
        })
    return apps
