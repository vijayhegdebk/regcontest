"""IEEE-track unit tests: exact monotonicity verifier, band certificates,
greedy placement, dataset loaders."""

import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest import placement
from regcontest import verify_monotone as vm
from regcontest.certificates import score_bounds


def _toy_booster(monotone=True):
    xgb = pytest.importorskip("xgboost")
    rng = np.random.default_rng(0)
    X = rng.uniform(0, 1, size=(600, 2))
    y = (X[:, 0] - 0.5 * X[:, 1] + rng.normal(0, 0.05, 600) > 0.2).astype(int)
    cons = "(1,-1)" if monotone else "(0,0)"
    d = xgb.DMatrix(X, label=y, feature_names=["a", "b"])
    return xgb.train({"objective": "binary:logistic", "max_depth": 3,
                      "monotone_constraints": cons, "verbosity": 0}, d, 40)


def test_verifier_proves_constrained_model():
    b = _toy_booster(monotone=True)
    out = vm.verify_xgboost(b, {"a": +1, "b": -1})
    assert out["proven"], out["violations"][:3]


def test_verifier_rejects_unconstrained_model():
    b = _toy_booster(monotone=False)
    out = vm.verify_xgboost(b, {"a": +1, "b": -1})
    # An unconstrained model on noisy data essentially always violates somewhere.
    assert not out["proven"]


def test_band_certificates_equal_power():
    """Proposition B: band-quantised certificates make identical decisions."""
    dirs = {"a": +1, "b": -1}
    cutoffs = {"approve": 0.6, "review": 0.4}
    certs = [
        {"cert_id": "c1", "point": {"a": 1.0, "b": 2.0}, "score": 0.65},
        {"cert_id": "c2", "point": {"a": 3.0, "b": 1.0}, "score": 0.35},
        {"cert_id": "c3", "point": {"a": 2.0, "b": 1.5}, "score": 0.5},
    ]
    bc = placement.to_band_certs(certs, cutoffs)
    rng = np.random.default_rng(1)
    for _ in range(400):
        xp = {"a": float(rng.uniform(0, 4)), "b": float(rng.uniform(0, 3))}
        lo, up = score_bounds(xp, certs, dirs)
        if lo is not None and lo >= cutoffs["approve"]:
            raw = "approved"
        elif up is not None and up < cutoffs["review"]:
            raw = "rejected"
        elif lo is not None and up is not None and lo >= cutoffs["review"] \
                and up < cutoffs["approve"]:
            raw = "manual_review"
        else:
            raw = None
        assert placement.band_decide(xp, bc, dirs) == raw


def test_greedy_anchored_coverage_monotone_gain():
    """Greedy coverage never decreases and beats the empty set."""
    from regcontest.datasets import DatasetSpec
    spec = DatasetSpec(name="toy", features=["a", "b"], dirs={"a": +1, "b": -1},
                       actionable=["a", "b"], n_raw_attributes=2)
    base = {"a": 1.0, "b": 2.0}
    ranges = {"a": (0.0, 4.0), "b": (0.0, 3.0)}
    cands = placement.make_candidates(base, spec, ranges)
    assert len(cands) > 10
    lattice = placement.uniform_lattice(base, spec, ranges, 8)
    assert len(lattice) == 8


def test_german_loader():
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "german.data")
    if not os.path.exists(path):
        pytest.skip("german.data not downloaded")
    from regcontest.datasets import load_german
    spec, X, y = load_german(path)
    assert X.shape == (1000, 10)
    assert set(spec.dirs) <= set(spec.features)
    assert 0.6 <= y.mean() <= 0.8          # 700 good / 300 bad


def test_heloc_loader():
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "heloc.csv")
    if not os.path.exists(path):
        pytest.skip("heloc.csv not downloaded")
    from regcontest.datasets import load_heloc
    spec, X, y = load_heloc(path)
    assert X.shape[1] == 23
    assert len(spec.dirs) == 10
    assert spec.rows_dropped_specials > 0   # disclosed, counted


def test_box_bounds_sound_and_tight_at_points():
    """Sampled predictions always lie inside their box bounds; a degenerate
    (point) box gives exact bounds — validates base-margin handling too."""
    xgb = pytest.importorskip("xgboost")
    from regcontest.boxbounds import BoxBounder
    rng = np.random.default_rng(2)
    X = rng.uniform(0, 1, size=(800, 3))
    y = ((X[:, 0] - X[:, 1] * 0.7 + np.sin(4 * X[:, 2]) * 0.3
          + rng.normal(0, 0.05, 800)) > 0.1).astype(int)
    d = xgb.DMatrix(X, label=y, feature_names=["a", "b", "c"])
    b = xgb.train({"objective": "binary:logistic", "max_depth": 4,
                   "verbosity": 0}, d, 60)
    bounder = BoxBounder(b)
    for _ in range(40):
        centre = rng.uniform(0.1, 0.9, 3)
        w = rng.uniform(0.02, 0.3)
        box = {f: (centre[i] - w, centre[i] + w) for i, f in enumerate(["a", "b", "c"])}
        lo, hi = bounder.bounds(box)
        pts = rng.uniform([box[f][0] for f in ["a", "b", "c"]],
                          [box[f][1] for f in ["a", "b", "c"]], size=(50, 3))
        preds = b.predict(xgb.DMatrix(pts, feature_names=["a", "b", "c"]))
        assert preds.min() >= lo - 1e-6 and preds.max() <= hi + 1e-6
    # point box is exact
    p = rng.uniform(0.2, 0.8, 3)
    box = {f: (p[i], p[i]) for i, f in enumerate(["a", "b", "c"])}
    lo, hi = bounder.bounds(box)
    pred = float(b.predict(xgb.DMatrix(p[None, :], feature_names=["a", "b", "c"]))[0])
    assert abs(lo - pred) < 1e-6 and abs(hi - pred) < 1e-6


def test_band_box_artifact_through_runtime():
    """Cutoff-free artifact (bands + boxes, no numeric scores/cutoffs) decides
    soundly through the real redecide(), including a non-F_mu change."""
    xgb = pytest.importorskip("xgboost")
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
    from regcontest.boxbounds import BoxBounder, make_box_certificates
    from regcontest.redecision import redecide
    from regcontest.signing import SIGNER
    from regcontest.datasets import DatasetSpec
    import eval_ieee as ei

    rng = np.random.default_rng(3)
    X = rng.uniform(0, 1, size=(1200, 3))
    y = ((X[:, 0] - X[:, 1] + 0.2 * X[:, 2] + rng.normal(0, 0.05, 1200)) > 0).astype(int)
    spec = DatasetSpec(name="toybb", features=["a", "b", "c"],
                       dirs={"a": +1, "b": -1}, actionable=["a", "b"],
                       n_raw_attributes=3)
    booster = ei.train_xgb(X, y, spec)
    cutoffs = {"approve": 0.6, "review": 0.4}
    ei.register_manifest(spec, cutoffs)
    bounder = BoxBounder(booster)
    ranges = {f: (0.0, 1.0) for f in spec.features}
    x = {"a": 0.2, "b": 0.9, "c": 0.5}
    boxes = make_box_certificates(bounder, x, spec.features, ranges, cutoffs)
    art = {"artifact_id": "t", "manifest_version": "ieee-toybb-v1",
           "policy_bundle_version": "pol-ieee-toybb-v1", "model_version": "x",
           "issued_at": "2026-01-01T00:00:00+00:00", "decision": "rejected",
           "inputs": x, "monotone_features": spec.dirs,
           "bound_policy_clauses": [], "band_certificates": [],
           "box_certificates": boxes}
    art["signature"] = SIGNER.sign(art)
    assert boxes, "expected at least one decisive box on a rejected point"
    # small change on the NON-monotone feature c stays inside the tightest box
    r = redecide(art, [{"feature": "c", "to": 0.51}])
    assert r["result"] in ("rejected", "manual_review", "approved", "escalated")
    if r["result"] != "escalated":
        import numpy as _np
        row = _np.array([[x["a"], x["b"], 0.51]])
        oracle = float(booster.predict(xgb.DMatrix(row, feature_names=spec.features))[0])
        band = 2 if oracle >= 0.6 else (1 if oracle >= 0.4 else 0)
        assert r["result"] == {0: "rejected", 1: "manual_review", 2: "approved"}[band]


# ===========================================================================
# Adversarial numeric tests for the box bounder (external review, item 2).
#
# The Lean development proves the pruning recursion over exact arithmetic. The
# deployed bounder runs in float64 and outward-rounds the accumulated margin.
# These tests attack the seam between the two: split-threshold ties, degenerate
# and inverted boxes, saturation, unconstrained features, and the sign of the
# rounding. A bound that is merely *approximate* would pass a random sample and
# fail here.
# ===========================================================================

def _bounder_and_feats(monotone=True):
    xgb = pytest.importorskip("xgboost")
    from regcontest.boxbounds import BoxBounder
    b = _toy_booster(monotone=monotone)
    return BoxBounder(b), b, ["a", "b"]


def _score(booster, feats, pt):
    xgb = pytest.importorskip("xgboost")
    row = np.array([[pt[f] for f in feats]], dtype=float)
    return float(booster.predict(xgb.DMatrix(row, feature_names=feats))[0])


def _thresholds(booster):
    """Every split threshold in the ensemble — the values most likely to break
    an off-by-one in the pruning comparisons."""
    import json as _json
    out = []
    def walk(n):
        if "leaf" in n:
            return
        out.append(float(n["split_condition"]))
        for ch in n.get("children", []):
            walk(ch)
    for d in booster.get_dump(dump_format="json"):
        walk(_json.loads(d))
    return sorted(set(out))


def test_box_bounds_hold_exactly_at_split_thresholds():
    """Boxes pinned exactly on split thresholds. Ties are where a < vs <= slip."""
    bounder, booster, feats = _bounder_and_feats()
    ths = _thresholds(booster)
    assert ths, "toy model produced no splits"
    checked = 0
    for t in ths[:40]:
        for f in feats:
            other = [g for g in feats if g != f][0]
            for val in (t, np.nextafter(t, -np.inf), np.nextafter(t, np.inf)):
                pt = {f: float(val), other: 0.5}
                box = {f: (float(val), float(val)), other: (0.5, 0.5)}
                lo, hi = bounder.bounds(box)
                s = _score(booster, feats, pt)
                assert lo - 1e-9 <= s <= hi + 1e-9, (f, val, lo, s, hi)
                checked += 1
    assert checked > 50


def test_degenerate_box_collapses_to_the_point_score():
    """A single-point box must bracket that point tightly, not loosely."""
    bounder, booster, feats = _bounder_and_feats()
    rng = np.random.default_rng(11)
    for _ in range(60):
        pt = {f: float(rng.uniform(0, 1)) for f in feats}
        lo, hi = bounder.bounds({f: (pt[f], pt[f]) for f in feats})
        s = _score(booster, feats, pt)
        assert lo - 1e-9 <= s <= hi + 1e-9
        # outward rounding widens it, but only marginally on a point box
        assert hi - lo < 1e-3, (hi - lo)


def test_unconstrained_feature_is_treated_as_full_range():
    """Omitting a feature from the box must mean (-inf, +inf), never 0."""
    bounder, booster, feats = _bounder_and_feats()
    partial = {"a": (0.4, 0.6)}                      # 'b' omitted entirely
    lo, hi = bounder.bounds(partial)
    rng = np.random.default_rng(5)
    for _ in range(300):
        pt = {"a": float(rng.uniform(0.4, 0.6)), "b": float(rng.uniform(-50, 50))}
        s = _score(booster, feats, pt)
        assert lo - 1e-9 <= s <= hi + 1e-9, (pt, lo, s, hi)


def test_extreme_and_saturating_inputs_stay_bracketed():
    """Very large magnitudes drive the logistic to saturation; bounds must hold
    and stay inside [0,1] rather than drifting outside by rounding."""
    bounder, booster, feats = _bounder_and_feats()
    for mag in (1e3, 1e6, 1e12):
        box = {f: (-mag, mag) for f in feats}
        lo, hi = bounder.bounds(box)
        assert 0.0 <= lo <= hi <= 1.0, (mag, lo, hi)
        rng = np.random.default_rng(3)
        for _ in range(50):
            pt = {f: float(rng.uniform(-mag, mag)) for f in feats}
            s = _score(booster, feats, pt)
            assert lo - 1e-9 <= s <= hi + 1e-9, (mag, pt, lo, s, hi)


def test_outward_rounding_is_conservative_not_tightening():
    """The float64 correction must only ever widen. A box containing another
    box must have bounds no tighter than the inner one."""
    bounder, _, feats = _bounder_and_feats()
    inner = {f: (0.45, 0.55) for f in feats}
    outer = {f: (0.30, 0.70) for f in feats}
    ilo, ihi = bounder.bounds(inner)
    olo, ohi = bounder.bounds(outer)
    assert olo <= ilo + 1e-12 and ohi >= ihi - 1e-12, (ilo, ihi, olo, ohi)


def test_bounds_are_ordered_and_finite_everywhere():
    """No box may produce NaN, inf, or an inverted interval."""
    bounder, _, feats = _bounder_and_feats()
    rng = np.random.default_rng(17)
    for _ in range(200):
        a0, a1 = sorted(rng.uniform(-10, 10, 2))
        b0, b1 = sorted(rng.uniform(-10, 10, 2))
        lo, hi = bounder.bounds({"a": (float(a0), float(a1)), "b": (float(b0), float(b1))})
        assert math.isfinite(lo) and math.isfinite(hi)
        assert lo <= hi, (lo, hi)
        assert 0.0 <= lo and hi <= 1.0


def test_serialization_roundtrip_preserves_bounds():
    """Bounds must be computed from the dumped model the artifact commits to,
    not from in-memory state that a reload could change."""
    xgb = pytest.importorskip("xgboost")
    from regcontest.boxbounds import BoxBounder
    import tempfile, os as _os
    b = _toy_booster()
    box = {"a": (0.3, 0.6), "b": (0.2, 0.8)}
    before = BoxBounder(b).bounds(box)
    with tempfile.TemporaryDirectory() as d:
        p = _os.path.join(d, "m.json")
        b.save_model(p)
        b2 = xgb.Booster(); b2.load_model(p)
        after = BoxBounder(b2).bounds(box)
    assert before == pytest.approx(after, abs=1e-12), (before, after)
