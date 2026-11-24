"""Exact tree-ensemble score bounds over feature boxes (Phase 7H, B2).

Removes the monotonicity assumption from the trust base: for an axis-aligned
tree, the min/max leaf value reachable from inputs constrained to a box
B = prod_f [lo_f, hi_f] is computable exactly by pruning unreachable branches.
Summing per-tree minima (maxima) gives a SOUND lower (upper) bound on the
ensemble margin over B — conservative for the ensemble, exact per tree.

At artifact-generation time (the only time the model is available) the
assembler evaluates a small set of boxes around the decision point and ships
each box whose bound interval maps into a single decision band as a signed
*box certificate* (box, band). At contest time, membership testing alone
yields a sound decision for ANY contested point inside the box — including
changes to non-monotone features, which the dominance construction always
escalated. Leakage is one band per box, the same as one contestation answer
(the Thm-3 simulation argument extends verbatim).

For binary:logistic boosters the margin offset (base_score, auto-estimated by
XGBoost >= 2.0) is read from the booster config; probability bounds follow by
the monotone sigmoid. Soundness of the implementation is asserted empirically
in tests (sampled points always score inside their box bounds).
"""

from __future__ import annotations
import json
import math
from typing import Dict, List, Tuple

import struct


def _f32(v: float) -> float:
    """Narrow to float32 and back, so comparisons match the scorer's precision.

    xgboost stores features and split thresholds as float32 and routes by
    comparing them there. Reproducing that narrowing is what makes branch
    pruning agree with the model at ties; see _tree_minmax.
    """
    if v == math.inf or v == -math.inf:
        return v
    return struct.unpack("f", struct.pack("f", v))[0]


def _tree_minmax(node, box: Dict[str, Tuple[float, float]]) -> Tuple[float, float]:
    if "leaf" in node:
        v = float(node["leaf"])
        return v, v
    f = node["split"]
    theta = float(node["split_condition"])
    kids = {ch["nodeid"]: ch for ch in node["children"]}
    yes, no = kids[node["yes"]], kids[node["no"]]      # yes: x_f < theta
    lo_f, hi_f = box.get(f, (-math.inf, math.inf))
    # Route the way the SCORER routes, rather than the way float64 would.
    #
    # `split_condition` is a decimal rendering of a float32 threshold, and
    # xgboost compares float32 values (DMatrix stores float32). Comparing the
    # float64 parse against a float64 box edge can therefore send a point down
    # a different branch than the model takes. Observed before this fix: a
    # point sitting exactly on a split scored 2.9e-4 BELOW its own lower bound
    # -- a real unsoundness, far too large to be rounding noise.
    #
    # Narrowing to float32 on both sides reproduces the model's own comparison
    # exactly, so ties resolve the same way the scorer resolves them. An
    # earlier version instead widened by a tolerance and descended both
    # branches near a threshold; that was sound but expensive, costing ~2.5x
    # the decisive certificates on Taiwan (16.2 -> 6.5 per artifact) for a
    # discrepancy that matching the arithmetic removes outright.
    theta32 = _f32(theta)
    hi32, lo32 = _f32(hi_f), _f32(lo_f)
    if hi32 < theta32:               # box entirely on the yes side
        return _tree_minmax(yes, box)
    if lo32 >= theta32:              # entirely on the no side
        return _tree_minmax(no, box)
    a1, b1 = _tree_minmax(yes, box)
    a2, b2 = _tree_minmax(no, box)
    return min(a1, a2), max(b1, b2)


def _base_margin(booster) -> float:
    cfg = json.loads(booster.save_config())
    raw = cfg["learner"]["learner_model_param"]["base_score"]
    # XGBoost >= 3 stores base_score as a vector string like "[6.675E-1]"
    p0 = float(str(raw).strip().strip("[]").split(",")[0])
    p0 = min(max(p0, 1e-9), 1 - 1e-9)
    return math.log(p0 / (1 - p0))


def _sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))


# Unit roundoff used for the outward-rounding correction.
#
# This is deliberately float32, not float64. The bounder reconstructs the
# margin in float64 from the booster's JSON dump, but the DEPLOYED scorer --
# the thing a bound has to be sound against -- evaluates in float32:
# xgboost's predict() returns a float32 array. Rounding outward by the float64
# unit roundoff (2.22e-16) therefore misses the dominant error term by about
# nine orders of magnitude, and the resulting interval can exclude the true
# score. Adversarial tests in tests/test_ieee.py caught exactly that: a
# saturating point scored 4.8e-8 ABOVE its own upper bound, which is ~0.4x the
# float32 epsilon below.
#
# Using the float32 epsilon makes the correction dominate the real error source.
# The bound stays a superset of the exact-arithmetic bound rather than an
# approximation of it, which is the property the soundness claim needs.
_MACHINE_EPS = 1.1920929e-07  # float32 ulp at 1.0 — the scorer's precision
_MARGIN_FLOOR = 1e-9          # guards boxes whose margin terms sum to ~0


class BoxBounder:
    """Parses the booster once; answers box-bound queries without the model."""

    def __init__(self, booster):
        self._trees = [json.loads(d) for d in booster.get_dump(dump_format="json")]
        self._m0 = _base_margin(booster)

    def bounds(self, box: Dict[str, Tuple[float, float]]) -> Tuple[float, float]:
        """Sound [lower, upper] on the predicted probability over the box.

        BoxSoundness.lean proves soundness of the pruning recursion over an
        ordered additive group. Two things separate that theorem from this
        code, and both are handled by widening the interval outward before the
        sigmoid is applied:

          1. accumulation is floating point, so the sum carries the standard
             forward error for sequential summation (Higham, "Accuracy and
             Stability of Numerical Algorithms", 2nd ed., Thm 4.2:
             error <= (n-1) * u * sum(|terms|) to first order); and
          2. more importantly, the scorer this bound must hold against
             evaluates in float32, so u is the float32 unit roundoff -- see
             the note on _MACHINE_EPS.

        The sigmoid is exactly monotone, so widening the margin interval
        widens the probability interval in the same direction. The result is a
        superset of the exact-arithmetic bound rather than an approximation of
        it, which is what the soundness claim requires.
        """
        lo = hi = self._m0
        abs_sum = abs(self._m0)
        n = 1
        for t in self._trees:
            a, b = _tree_minmax(t, box)
            lo += a
            hi += b
            abs_sum += max(abs(a), abs(b))
            n += 1
        # The floor matters for boxes whose terms cancel to nearly zero: a
        # purely relative bound would collapse to nothing exactly where the
        # margin is smallest and the band decision is most delicate.
        eps = n * _MACHINE_EPS * max(abs_sum, _MARGIN_FLOOR)
        p_lo, p_hi = _sigmoid(lo - eps), _sigmoid(hi + eps)

        # Widening the MARGIN is not sufficient on its own. Where the ensemble
        # saturates, the sigmoid is flat, so a margin-space pad maps to almost
        # no probability change -- yet that is exactly where the float32 scorer
        # and this float64 reconstruction diverge most in probability terms.
        # (The failing case that motivated this: a saturated point scored
        # 4.8e-8 above an upper bound that the margin pad had moved by ~3e-9.)
        # So pad again in probability space, where the band comparison is
        # actually made. p is in [0,1], so the float32 representation error is
        # at most _MACHINE_EPS; a few ulps of headroom covers the sigmoid's own
        # evaluation error as well. The pad is ~5e-7 -- four orders of magnitude
        # below any band separation, so it costs no coverage in practice.
        pad = 4.0 * _MACHINE_EPS
        return max(0.0, p_lo - pad), min(1.0, p_hi + pad)


def make_box_certificates(bounder: BoxBounder, x: Dict[str, float],
                          features: List[str], ranges: Dict[str, Tuple[float, float]],
                          cutoffs: Dict[str, float],
                          slab_radii=(1.0, 0.5, 0.25, 0.1),
                          cube_radii=(0.02, 0.05, 0.10)) -> List[Dict]:
    """Decisive box certificates around the decision point x.

    Two shapes: per-feature SLABS (the point x with a single dimension widened
    — exactly matching single-feature contestations, including non-monotone
    features), keeping the widest decisive slab per feature; and small
    all-dimension cubes for multi-feature perturbations. A box is shipped only
    when its exact ensemble interval lies inside one decision band, and the
    certificate stores the box and the BAND only (leakage-minimal, consistent
    with cutoff-free artifacts).
    """
    from .placement import band_of
    certs = []
    point = {f: (float(x[f]), float(x[f])) for f in features}
    for f in features:
        lo_r, hi_r = ranges[f]
        for r in slab_radii:                      # widest decisive slab wins
            w = (hi_r - lo_r) * r
            box = dict(point)
            box[f] = (float(x[f]) - w, float(x[f]) + w)
            p_lo, p_hi = bounder.bounds(box)
            b_lo, b_hi = band_of(p_lo, cutoffs), band_of(p_hi, cutoffs)
            if b_lo == b_hi:
                certs.append({"cert_id": f"slab_{f}_r{int(r * 100)}",
                              "box": {g: [a, b] for g, (a, b) in box.items()},
                              "band": int(b_lo)})
                break
    for r in cube_radii:
        box = {}
        for f in features:
            lo_r, hi_r = ranges[f]
            w = (hi_r - lo_r) * r
            box[f] = (float(x[f]) - w, float(x[f]) + w)
        p_lo, p_hi = bounder.bounds(box)
        b_lo, b_hi = band_of(p_lo, cutoffs), band_of(p_hi, cutoffs)
        if b_lo == b_hi:
            certs.append({"cert_id": f"cube_r{int(r * 100)}",
                          "box": {g: [a, b] for g, (a, b) in box.items()},
                          "band": int(b_lo)})
    return certs


def build_global_mesh(bounder: BoxBounder, features: List[str],
                      domain: Dict[str, Tuple[float, float]],
                      cutoffs: Dict[str, float], max_depth: int = 8,
                      max_boxes: int = 20000) -> Dict:
    """Global adaptive KD partition of the FULL feature domain (Phase 7H+).

    Recursively bisects the domain along its widest dimension. A cell whose
    exact ensemble interval lies inside one decision band becomes a decisive
    box certificate; a cell that still straddles a cutoff at max depth is
    *undecidable at this resolution* and escalates.

    Coverage is NOT 100% and cannot be: cells containing a genuine decision
    boundary always straddle a cutoff, so a nonzero escalation volume is
    forced by the geometry of the model, not by the algorithm. We therefore
    return the measured decided volume fraction alongside the mesh.
    """
    from .placement import band_of
    boxes: List[Dict] = []
    undecided_vol = 0.0
    total_vol = 1.0                 # work in normalised volume units
    n_calls = 0

    def widths(box):
        return {f: box[f][1] - box[f][0] for f in features}

    def rel_vol(box):
        v = 1.0
        for f in features:
            d = domain[f][1] - domain[f][0]
            if d > 0:
                v *= (box[f][1] - box[f][0]) / d
        return v

    stack = [(dict(domain), 0)]
    while stack:
        box, depth = stack.pop()
        nonlocal_guard = len(boxes) >= max_boxes
        if nonlocal_guard:
            undecided_vol += rel_vol(box)
            continue
        p_lo, p_hi = bounder.bounds(box)
        n_calls += 1
        b_lo, b_hi = band_of(p_lo, cutoffs), band_of(p_hi, cutoffs)
        if b_lo == b_hi:
            boxes.append({"cert_id": f"kd{len(boxes)}",
                          "box": {f: [box[f][0], box[f][1]] for f in features},
                          "band": int(b_lo)})
            continue
        if depth >= max_depth:
            undecided_vol += rel_vol(box)
            continue
        w = widths(box)
        f_split = max(features, key=lambda f: w[f])
        mid = 0.5 * (box[f_split][0] + box[f_split][1])
        left, right = dict(box), dict(box)
        left[f_split] = (box[f_split][0], mid)
        right[f_split] = (mid, box[f_split][1])
        stack.append((left, depth + 1))
        stack.append((right, depth + 1))

    decided_vol = max(0.0, total_vol - undecided_vol)
    return {"boxes": boxes, "n_boxes": len(boxes),
            "decided_volume_frac": decided_vol,
            "undecided_volume_frac": undecided_vol,
            "bound_calls": n_calls, "max_depth": max_depth}


def merge_mesh(mesh_boxes: List[Dict], features: List[str]) -> List[Dict]:
    """Merge adjacent same-band cells that share a face and agree on every
    other dimension (a sound simplification: the union of two adjacent boxes
    with the same band is decided by that band)."""
    boxes = [dict(b) for b in mesh_boxes]
    changed = True
    while changed:
        changed = False
        by_key: Dict[tuple, List[int]] = {}
        for i, b in enumerate(boxes):
            if b is None:
                continue
            for f in features:
                key = (f, b["band"]) + tuple(
                    (g, b["box"][g][0], b["box"][g][1]) for g in features if g != f)
                by_key.setdefault(key, []).append(i)
        for key, idxs in by_key.items():
            f = key[0]
            idxs = [i for i in idxs if boxes[i] is not None]
            idxs.sort(key=lambda i: boxes[i]["box"][f][0])
            for a, c in zip(idxs, idxs[1:]):
                if boxes[a] is None or boxes[c] is None:
                    continue
                if abs(boxes[a]["box"][f][1] - boxes[c]["box"][f][0]) < 1e-12:
                    boxes[a]["box"][f] = [boxes[a]["box"][f][0], boxes[c]["box"][f][1]]
                    boxes[c] = None
                    changed = True
    return [b for b in boxes if b is not None]


def box_decide(x_prime: Dict[str, float], box_certs: List[Dict]) -> int | None:
    """Sound decision from box certificates alone: membership test, no model.
    Returns band int or None (escalate)."""
    for c in box_certs:
        box = c["box"]
        if all(box[f][0] - 1e-9 <= float(v) <= box[f][1] + 1e-9
               for f, v in x_prime.items() if f in box):
            # membership requires EVERY box dimension to contain x'
            if all(f in x_prime for f in box):
                return int(c["band"])
    return None
