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


def _favourable_step(feature: str, value: float, frac: float, directions: Dict[str, int]) -> float:
    """Move a feature one step in its approval direction."""
    d = directions[feature]
    return round(value * (1 + d * frac), 6)


def generate(x: Dict, model, manifest: Manifest = None, k: int = 3, max_steps: int = 40) -> List[Dict]:
    """Return up to k minimal single-feature counterfactual witnesses."""
    m = manifest or PERSONAL_LOAN
    cfs: List[Dict] = []
    for feature in m.actionable_features:
        base = x[feature]
        trial = dict(x)
        new_val = base
        for step in range(1, max_steps + 1):
            new_val = _favourable_step(feature, base, 0.05 * step, m.monotone_directions)
            if new_val < 0:
                break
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
