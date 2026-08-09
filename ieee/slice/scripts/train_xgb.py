"""OPTIONAL: train a real monotone XGBoost model on the synthetic dataset.

    python scripts/train_xgb.py

Saves models/xgb_monotone.json. After training, model.load_model() will prefer
it over the analytic scorer. The monotone_constraints are aligned with
config.MONOTONE_DIRECTIONS, so the soundness theorem still holds. A grid check
verifies monotonicity after training.

Requires: xgboost, numpy, scikit-learn (see requirements.txt).
"""

from __future__ import annotations
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest.config import FEATURES, MONOTONE_DIRECTIONS, APPROVE_CUTOFF
from regcontest.synthetic import generate
from regcontest.features import foir, derive_features


def build_label(app):
    """A monotone-consistent synthetic label: approvable iff FOIR ok and a
    monotone latent score is high enough. Keeps training data consistent with
    the policy + monotone assumptions."""
    x = derive_features(app)
    latent = (
        1.2 * (x["monthly_income"] - 60000) / 40000
        - 1.0 * (x["existing_emi_monthly"] - 15000) / 10000
        - 0.8 * (x["requested_emi"] - 12000) / 8000
        + 1.5 * (x["cibil_score"] - 720) / 60
        + 0.6 * (x["employment_tenure_months"] - 36) / 24
    )
    return int(foir(x) <= 0.50 and latent > 0.0)


def main():
    import numpy as np
    import xgboost as xgb
    from sklearn.metrics import roc_auc_score

    apps = generate(n=8000, seed=7)
    X = np.array([[float(a[f]) for f in FEATURES] for a in apps], dtype=float)
    y = np.array([build_label(a) for a in apps], dtype=int)

    n_test = 1600
    Xtr, ytr, Xte, yte = X[:-n_test], y[:-n_test], X[-n_test:], y[-n_test:]

    mono = tuple(MONOTONE_DIRECTIONS[f] for f in FEATURES)
    params = {
        "objective": "binary:logistic",
        "max_depth": 4,
        "eta": 0.2,
        "monotone_constraints": "(" + ",".join(str(m) for m in mono) + ")",
        "eval_metric": "auc",
    }
    dtr = xgb.DMatrix(Xtr, label=ytr, feature_names=FEATURES)
    dte = xgb.DMatrix(Xte, label=yte, feature_names=FEATURES)
    booster = xgb.train(params, dtr, num_boost_round=120, evals=[(dte, "test")], verbose_eval=False)

    auc = roc_auc_score(yte, booster.predict(dte))
    print(f"Test AUC (monotone XGBoost): {auc:.4f}")

    # Grid monotonicity verification.
    print("Verifying monotonicity on a grid...")
    ok = _verify_monotone(booster, X)
    print("Monotonicity verified:" if ok else "WARNING: monotonicity violated:", ok)

    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "xgb_monotone.json")
    booster.save_model(path)
    print(f"Saved -> {path}\nmodel.load_model() will now prefer this model.")


def _verify_monotone(booster, X, trials: int = 200):
    import numpy as np
    import xgboost as xgb
    rng = np.random.default_rng(0)
    base = X[rng.integers(0, len(X), size=trials)]
    for j, f in enumerate(FEATURES):
        d = MONOTONE_DIRECTIONS[f]
        bumped = base.copy()
        step = (np.std(X[:, j]) + 1e-6) * 0.5
        bumped[:, j] = bumped[:, j] + d * step
        s0 = booster.predict(xgb.DMatrix(base, feature_names=FEATURES))
        s1 = booster.predict(xgb.DMatrix(bumped, feature_names=FEATURES))
        if np.any(s1 + 1e-6 < s0):
            return False
    return True


if __name__ == "__main__":
    main()
