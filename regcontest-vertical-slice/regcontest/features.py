"""Feature derivation (Algorithm 1, step 1)."""

from __future__ import annotations
from typing import Dict


def derive_features(app: Dict) -> Dict:
    """Normalise a raw application into the derived feature vector.

    FOIR = (existing EMIs + proposed EMI) / monthly income.
    """
    income = float(app["monthly_income"])
    if income <= 0:
        raise ValueError("monthly_income must be positive")
    existing = float(app["existing_emi_monthly"])
    requested = float(app["requested_emi"])

    x = {
        "monthly_income": income,
        "existing_emi_monthly": existing,
        "requested_emi": requested,
        "cibil_score": float(app["cibil_score"]),
        "employment_tenure_months": float(app["employment_tenure_months"]),
    }
    x["foir"] = round((existing + requested) / income, 6)
    return x


def foir(x: Dict) -> float:
    """FOIR as a pure function of inputs — used by the model-free runtime."""
    return round((x["existing_emi_monthly"] + x["requested_emi"]) / x["monthly_income"], 6)
