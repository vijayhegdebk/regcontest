"""The scoring model (Algorithm 1, step 2).

Default: a transparent, strictly-monotone logistic scorer with fixed weights
whose signs equal the configured monotone directions. This guarantees the
monotonicity assumption (A3) holds exactly, with zero ML dependencies, so the
slice runs anywhere.

Optional: if a monotone XGBoost model trained by `scripts/train_xgb.py` is found
at models/xgb_monotone.json, `load_model()` will prefer it. That model is trained
with monotone_constraints matching MONOTONE_DIRECTIONS, so soundness still holds.
"""

from __future__ import annotations
import math
import os
from typing import Dict, List, Tuple

from .config import FEATURES, MONOTONE_DIRECTIONS

# Fixed standardisation centres/scales and weights (sign = monotone direction).
_CENTER = {
    "monthly_income": 60000.0, "existing_emi_monthly": 15000.0, "requested_emi": 12000.0,
    "cibil_score": 720.0, "employment_tenure_months": 36.0,
}
_SCALE = {
    "monthly_income": 40000.0, "existing_emi_monthly": 10000.0, "requested_emi": 8000.0,
    "cibil_score": 60.0, "employment_tenure_months": 24.0,
}
_WEIGHT_MAG = {
    "monthly_income": 1.2, "existing_emi_monthly": 1.0, "requested_emi": 0.8,
    "cibil_score": 1.5, "employment_tenure_months": 0.6,
}


def _sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))


class MonotoneScorer:
    """Strictly monotone logistic scorer. predict() returns P(approve).

    With no arguments this is the Phase-1 personal-loan scorer. Passing a
    manifest's `scorer_params` dict instantiates a scorer for another use case
    (Phase-2), with monotonicity guaranteed by construction the same way.
    """

    def __init__(self, params: Dict = None):
        p = params or {}
        self.kind = p.get("kind", "monotone-logistic-v1")
        self._features = p.get("features", FEATURES)
        self._directions = p.get("directions", MONOTONE_DIRECTIONS)
        self._center = p.get("center", _CENTER)
        self._scale = p.get("scale", _SCALE)
        self._weight_mag = p.get("weight_mag", _WEIGHT_MAG)

    def _terms(self, x: Dict) -> List[Tuple[str, float]]:
        terms = []
        for f in self._features:
            w = self._weight_mag[f] * self._directions[f]
            z = w * (float(x[f]) - self._center[f]) / self._scale[f]
            terms.append((f, z))
        return terms

    def predict(self, x: Dict) -> float:
        return _sigmoid(sum(t for _, t in self._terms(x)))

    def contributions(self, x: Dict, top: int = 3) -> List[Dict]:
        terms = self._terms(x)
        terms.sort(key=lambda kv: abs(kv[1]), reverse=True)
        return [
            {"feature": f, "direction": "+" if z >= 0 else "-", "magnitude": round(abs(z), 4)}
            for f, z in terms[:top]
        ]


class _XGBWrapper:
    kind = "xgboost-monotone"

    def __init__(self, booster):
        self._b = booster

    def predict(self, x: Dict) -> float:
        import numpy as np  # local import; only used when XGBoost present
        import xgboost as xgb
        row = np.array([[float(x[f]) for f in FEATURES]], dtype=float)
        return float(self._b.predict(xgb.DMatrix(row, feature_names=FEATURES))[0])

    def contributions(self, x: Dict, top: int = 3) -> List[Dict]:
        # Fall back to the analytic contributions for explanation purposes.
        return MonotoneScorer().contributions(x, top)


_MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "xgb_monotone.json")


def load_model():
    """Prefer a trained monotone XGBoost if present; else the analytic scorer."""
    if os.path.exists(_MODEL_PATH):
        try:
            import xgboost as xgb
            b = xgb.Booster()
            b.load_model(_MODEL_PATH)
            return _XGBWrapper(b)
        except Exception:
            pass
    return MonotoneScorer()


def scorer_for(manifest):
    """Model for a use-case manifest: the personal loan keeps load_model()
    (XGBoost preferred); other manifests get their declared analytic scorer."""
    if manifest is None or manifest.scorer_params is None:
        return load_model()
    return MonotoneScorer(manifest.scorer_params)
