"""Exact structural monotonicity verification for tree ensembles (IEEE track).

Replaces the grid check of assumption A3 with a static proof over the shipped
model: for an axis-aligned decision tree, per-feature monotonicity holds iff at
EVERY split on feature f the maximum leaf value reachable in the 'yes' branch
(x_f < threshold) does not exceed the minimum reachable in the 'no' branch
(for direction +1; reversed for -1).

Soundness argument (Lemma M in the paper): take x <= x' differing only in f.
Their root-to-leaf paths first diverge at some split on f, x taking 'yes' and
x' taking 'no'. Then leaf(x) <= max(yes-subtree) <= min(no-subtree) <= leaf(x'),
so each tree is monotone; a sum of monotone trees is monotone. The check is
sufficient (PASS => monotone), not necessary — a FAIL is 'not proven', reported
as such. Missing-value branches are irrelevant here because the feature
derivation layer rejects records with absent F_mu features before scoring.

Works on XGBoost (get_dump json) and LightGBM (dump_model) boosters.
"""

from __future__ import annotations
import json
from typing import Dict, List, Tuple


def _minmax_xgb(node) -> Tuple[float, float]:
    if "leaf" in node:
        v = float(node["leaf"])
        return v, v
    lo, hi = float("inf"), float("-inf")
    for ch in node["children"]:
        a, b = _minmax_xgb(ch)
        lo, hi = min(lo, a), max(hi, b)
    node["_minmax"] = (lo, hi)
    return lo, hi


def _check_xgb_node(node, dirs: Dict[str, int], violations: List[str], tree_i: int):
    if "leaf" in node:
        return
    f = node.get("split")
    kids = {ch["nodeid"]: ch for ch in node["children"]}
    yes, no = kids[node["yes"]], kids[node["no"]]
    if f in dirs:
        y_lo, y_hi = yes.get("_minmax") or _minmax_xgb(yes)
        n_lo, n_hi = no.get("_minmax") or _minmax_xgb(no)
        d = dirs[f]
        # 'yes' branch is x_f < threshold
        if d == +1 and y_hi > n_lo + 1e-12:
            violations.append(f"tree {tree_i}: split on {f}: max(yes)={y_hi} > min(no)={n_lo}")
        if d == -1 and y_lo < n_hi - 1e-12:
            violations.append(f"tree {tree_i}: split on {f}: min(yes)={y_lo} < max(no)={n_hi}")
    for ch in node["children"]:
        _check_xgb_node(ch, dirs, violations, tree_i)


def verify_xgboost(booster, dirs: Dict[str, int]) -> Dict:
    """Static per-tree verification. Returns {proven, trees, splits_checked, violations}."""
    dumps = booster.get_dump(dump_format="json")
    violations: List[str] = []
    for i, d in enumerate(dumps):
        root = json.loads(d)
        _minmax_xgb(root)
        _check_xgb_node(root, dirs, violations, i)
    return {"proven": not violations, "trees": len(dumps),
            "violations": violations[:10], "n_violations": len(violations)}


# ------------------------------------------------------------- LightGBM ----

def _minmax_lgb(node) -> Tuple[float, float]:
    if "leaf_value" in node:
        v = float(node["leaf_value"])
        return v, v
    a1, b1 = _minmax_lgb(node["left_child"])
    a2, b2 = _minmax_lgb(node["right_child"])
    node["_minmax"] = (min(a1, a2), max(b1, b2))
    return node["_minmax"]


def _check_lgb_node(node, feat_names, dirs, violations, tree_i):
    if "leaf_value" in node:
        return
    f = feat_names[node["split_feature"]]
    left, right = node["left_child"], node["right_child"]
    if f in dirs and node.get("decision_type", "<=") in ("<=", "<"):
        l_lo, l_hi = left.get("_minmax") or _minmax_lgb(left)
        r_lo, r_hi = right.get("_minmax") or _minmax_lgb(right)
        d = dirs[f]
        # left branch is x_f <= threshold
        if d == +1 and l_hi > r_lo + 1e-12:
            violations.append(f"tree {tree_i}: split on {f}: max(left)={l_hi} > min(right)={r_lo}")
        if d == -1 and l_lo < r_hi - 1e-12:
            violations.append(f"tree {tree_i}: split on {f}: min(left)={l_lo} < max(right)={r_hi}")
    _check_lgb_node(left, feat_names, dirs, violations, tree_i)
    _check_lgb_node(right, feat_names, dirs, violations, tree_i)


def verify_lightgbm(booster, dirs: Dict[str, int]) -> Dict:
    model = booster.dump_model()
    feat_names = model["feature_names"]
    violations: List[str] = []
    for i, t in enumerate(model["tree_info"]):
        root = t["tree_structure"]
        if "leaf_value" in root:
            continue
        _minmax_lgb(root)
        _check_lgb_node(root, feat_names, dirs, violations, i)
    return {"proven": not violations, "trees": len(model["tree_info"]),
            "violations": violations[:10], "n_violations": len(violations)}
