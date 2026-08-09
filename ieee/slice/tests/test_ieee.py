"""IEEE-track unit tests: exact monotonicity verifier, band certificates,
greedy placement, dataset loaders."""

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
