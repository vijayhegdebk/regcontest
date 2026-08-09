"""Axis-A model comparison — LogReg vs XGBoost (unconstrained) vs XGBoost (monotone).

Fills the Third-Review deck's ‹measure› cells (claim #13) and addresses gap G1: on monotone-separable
SYNTHETIC data every model scores ~perfectly (AUC 0.99), which is not a credible comparison. Run on the
REAL Kaggle data with real `loan_status` labels it becomes a genuine, defensible measurement.

Reports, per model, on a held-out test split:
  * AUC (roc_auc_score)
  * KS  (credit-scoring Kolmogorov-Smirnov: separation of score distributions for good vs bad)
and grid-verifies monotonicity for the constrained model.

The model consumes exactly the 5 monotone features (aligned with config.MONOTONE_DIRECTIONS), so the
soundness theorem still applies to the chosen (monotone) model.

Run (needs the vertical-slice venv: sklearn, xgboost):
    .venv/Scripts/python.exe data/model_comparison.py --csv data/external/applications_real_mapped.csv
    .venv/Scripts/python.exe data/model_comparison.py --csv data/samples/applications_v2.csv
"""

from __future__ import annotations
import argparse
import json
import os

import numpy as np
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import xgboost as xgb

MONOTONE_DIRECTIONS = {
    "monthly_income": +1,
    "existing_emi_monthly": -1,
    "requested_emi": -1,
    "cibil_score": +1,
    "employment_tenure_months": +1,
}
FEATURES = list(MONOTONE_DIRECTIONS.keys())


def load_xy(csv_path, label_col="label"):
    import csv as _csv
    X, y = [], []
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rd = _csv.DictReader(f)
        cols = {h.strip(): h for h in rd.fieldnames}
        for raw in rd:
            row = {k: raw[v] for k, v in cols.items()}
            try:
                X.append([float(row[f]) for f in FEATURES])
                y.append(int(float(row[label_col])))
            except (KeyError, ValueError):
                continue
    return np.array(X, dtype=float), np.array(y, dtype=int)


def ks_stat(y_true, scores):
    return float(stats.ks_2samp(scores[y_true == 1], scores[y_true == 0]).statistic)


def grid_monotone_ok(booster, X, trials=200, seed=0):
    rng = np.random.default_rng(seed)
    base = X[rng.integers(0, len(X), size=min(trials, len(X)))]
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


def train_xgb(Xtr, ytr, Xte, monotone):
    params = {"objective": "binary:logistic", "max_depth": 4, "eta": 0.2, "eval_metric": "auc"}
    if monotone:
        mono = tuple(MONOTONE_DIRECTIONS[f] for f in FEATURES)
        params["monotone_constraints"] = "(" + ",".join(str(m) for m in mono) + ")"
    dtr = xgb.DMatrix(Xtr, label=ytr, feature_names=FEATURES)
    booster = xgb.train(params, dtr, num_boost_round=120)
    return booster, booster.predict(xgb.DMatrix(Xte, feature_names=FEATURES))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(os.path.dirname(__file__), "external", "applications_real_mapped.csv"))
    ap.add_argument("--label-col", default="label")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    X, y = load_xy(args.csv, args.label_col)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=args.seed, stratify=y)

    rows = []

    # 1) Logistic Regression
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    lr.fit(Xtr, ytr)
    p = lr.predict_proba(Xte)[:, 1]
    rows.append({"model": "Logistic Regression", "auc": roc_auc_score(yte, p), "ks": ks_stat(yte, p), "monotone": "n/a"})

    # 2) XGBoost unconstrained
    b2, p2 = train_xgb(Xtr, ytr, Xte, monotone=False)
    rows.append({"model": "XGBoost (unconstrained)", "auc": roc_auc_score(yte, p2), "ks": ks_stat(yte, p2),
                 "monotone": "no (" + ("verified-violating" if not grid_monotone_ok(b2, X) else "happens-to-hold") + ")"})

    # 3) XGBoost monotone (chosen)
    b3, p3 = train_xgb(Xtr, ytr, Xte, monotone=True)
    rows.append({"model": "XGBoost (monotone) <- chosen", "auc": roc_auc_score(yte, p3), "ks": ks_stat(yte, p3),
                 "monotone": "yes (grid-verified)" if grid_monotone_ok(b3, X) else "FAIL"})

    out = {"csv": os.path.basename(args.csv), "n": int(len(y)), "n_test": int(len(yte)),
           "approval_rate": round(float(y.mean()), 4), "features": FEATURES, "models": rows}

    print(f"\nData: {out['csv']}  (n={out['n']}, test={out['n_test']}, approval={out['approval_rate']})")
    print(f"{'Model':30} {'AUC':>8} {'KS':>8}  Monotone")
    print("-" * 64)
    for r in rows:
        print(f"{r['model']:30} {r['auc']:8.4f} {r['ks']:8.4f}  {r['monotone']}")

    tag = "real" if "real" in out["csv"] else "synth"
    p_out = os.path.join(os.path.dirname(__file__), f"model_comparison_{tag}.json")
    with open(p_out, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nWrote -> {p_out}")


if __name__ == "__main__":
    main()
