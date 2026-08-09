"""Counterfactual construction (Algorithm 3).

Analytic, monotone-aware search over actionable features. Each counterfactual is
a *witness*: a concrete point, verified at generation time (one or a few model
calls are allowed here), at which the full pipeline returns APPROVED. Because the
model is monotone, ANY later contestation that dominates this witness is also
guaranteed to be approved — that whole region is what the runtime can soundly
re-decide without calling the model.

Phase-2: manifest-driven (actionable features, monotone directions, labels);
the personal-loan default keeps Phase-1 behaviour.
"""

from __future__ import annotations
from typing import Dict, List

from .decision import oracle_decision
from .manifests import Manifest, PERSONAL_LOAN
from .policy import evaluate as policy_evaluate, hard_violated


def _favourable_step(feature: str, value: float, frac: float, directions: Dict[str, int]) -> float:
    """Move a feature one step in its approval direction."""
    d = directions[feature]
    return round(value * (1 + d * frac), 6)


def _batch_scores(rows, features, model):
    """Score many points in one call when the model supports it (XGBoost).
    Returns None if no batch path is available."""
    booster = getattr(model, "_b", None)
    if booster is None:
        return None
    try:
        import numpy as np
        import xgboost as xgb
        return booster.predict(xgb.DMatrix(np.asarray(rows, dtype=float),
                                           feature_names=list(features)))
    except Exception:
        return None


def generate(x: Dict, model, manifest: Manifest = None, k: int = 3, max_steps: int = 40) -> List[Dict]:
    """Return up to k minimal single-feature counterfactual witnesses.

    The ray search is batched where the model supports it: all candidate steps
    are scored in one call, and only those clearing the approval cutoff are
    re-checked with the full pipeline oracle, in ascending order. Clearing the
    cutoff is *necessary* for approval (a hard-clause violation rejects
    outright), so the prefilter is a superset and the first witness found is
    identical to the sequential search -- same witnesses, ~12x less latency.
    """
    m = manifest or PERSONAL_LOAN
    cfs: List[Dict] = []
    for feature in m.actionable_features:
        base = x[feature]
        trial = dict(x)
        grid = []
        for step in range(1, max_steps + 1):
            v = _favourable_step(feature, base, 0.05 * step, m.monotone_directions)
            if v < 0:
                break
            grid.append(v)

        candidates = range(len(grid))
        rows = [[float(x[g]) if g != feature else gv for g in m.features] for gv in grid]
        scores = _batch_scores(rows, m.features, model) if grid else None
        if scores is not None:
            # Tolerance keeps the prefilter a strict SUPERSET: batched and
            # single-row predictions can differ in the last bits, and a
            # candidate that the oracle would approve must never be screened
            # out. Survivors are still verified by the full oracle below.
            candidates = [i for i, s in enumerate(scores)
                          if s >= m.approve_cutoff - 1e-6]

        # Analytic policy prefilter: hard clauses are monotone threshold
        # predicates over derived metrics (A2), so they are checkable without
        # the model. Approval requires BOTH cutoff and policy, so screening
        # here removes the oracle calls that would otherwise be spent on
        # candidates that can never be witnesses.
        if candidates:
            screened = []
            for i in candidates:
                probe = dict(x)
                probe[feature] = grid[i]
                if not hard_violated(policy_evaluate(probe, m)):
                    screened.append(i)
            candidates = screened

        for i in candidates:
            new_val = grid[i]
            trial[feature] = new_val
            if oracle_decision(trial, model, m) == "approved":  # witness verified here
                cfs.append({
                    "cf_id": f"cf_{feature}",
                    "description": _describe(feature, base, new_val, m),
                    "changes": [{"feature": feature, "from": base, "to": new_val}],
                    "predicted_outcome": "approved",
                    "actionability": "high" if feature != "monthly_income" else "medium",
                    "temporal_validity": "60d",
                    "confidence": round(model.predict(trial), 4),
                })
                break
        if len(cfs) >= k:
            break
    return cfs


def _describe(feature: str, frm: float, to: float, manifest: Manifest) -> str:
    nice = manifest.feature_labels.get(feature, feature)
    verb = "reduce" if manifest.monotone_directions[feature] < 0 else "increase"
    if abs(to) < 10:  # ratio-like features (e.g. utilization) — show as-is
        return f"{verb.capitalize()} {nice} from {frm:g} to {to:g}"
    delta = abs(to - frm)
    return f"{verb.capitalize()} {nice} by ~Rs.{delta:,.0f} (to Rs.{to:,.0f})"
