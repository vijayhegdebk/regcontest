"""Score certificates — re-decidable region enlargement (Phase-2, ESA item 1).

Phase-1 auto-approved only contestations that dominate a counterfactual
witness: a one-sided test against at most three points. Phase-2 generalises
the witnesses into a small lattice of *score certificates*: points in
F_mu-space whose model score was verified at artifact-generation time (when
model calls are allowed). At contest time, monotonicity gives two-sided
bounds on the score of any contested point comparable to a certificate:

    x' dominates c        =>  score(x') >= score(c)   (lower bound)
    c  dominates x'       =>  score(x') <= score(c)   (upper bound)

If the bounds pin the decision band (approve / manual_review / reject), the
runtime auto-decides soundly — still without invoking the model. The region
R(A) grows from "union of witness upper-sets" to "every point whose bounds
are conclusive", and adverse-direction changes become decidable too (e.g. a
still-rejected outcome can be proven instead of escalated).
"""

from __future__ import annotations
from typing import Dict, List

from .manifests import Manifest, PERSONAL_LOAN

MAX_CERTIFICATES = 12


def _dominates(p: Dict[str, float], q: Dict[str, float], dirs: Dict[str, int]) -> bool:
    """True if point p is at least as favourable as point q on every monotone feature."""
    return all(p[f] * d >= q[f] * d - 1e-9 for f, d in dirs.items())


def _step(feature: str, value: float, frac: float, dirs: Dict[str, int]) -> float:
    return round(value * (1 + dirs[feature] * frac), 6)


def generate(x: Dict, score: float, model, cfs: List[Dict],
             manifest: Manifest = None) -> List[Dict]:
    """Build the certificate set for an artifact. Model calls happen HERE
    (generation time), never at re-decision time."""
    m = manifest or PERSONAL_LOAN
    dirs = m.monotone_directions
    base = {f: float(x[f]) for f in dirs}

    certs = [{"cert_id": "cert_base", "point": base, "score": round(float(score), 6)}]

    def add(cert_id: str, point: Dict[str, float]):
        if len(certs) >= MAX_CERTIFICATES:
            return
        if any(c["point"] == point for c in certs):
            return
        trial = dict(x)
        trial.update(point)
        certs.append({"cert_id": cert_id, "point": point,
                      "score": round(float(model.predict(trial)), 6)})

    # Witness points (already verified as approvals during CF search).
    for cf in cfs:
        p = dict(base)
        for ch in cf["changes"]:
            p[ch["feature"]] = float(ch["to"])
        add(f"cert_{cf['cf_id']}", p)

    # Probe lattice: joint favourable moves over pairs of actionable features,
    # plus one strong all-actionable point — these anchor the bounds between
    # and beyond the single-feature witnesses.
    acts = m.actionable_features
    for i, fa in enumerate(acts):
        for fb in acts[i + 1:]:
            for frac in (0.15, 0.30):
                p = dict(base)
                p[fa] = _step(fa, base[fa], frac, dirs)
                p[fb] = _step(fb, base[fb], frac, dirs)
                add(f"cert_{fa}+{fb}@{int(frac * 100)}", p)
    strong = dict(base)
    for f in acts:
        strong[f] = _step(f, base[f], 0.40, dirs)
    add("cert_strong", strong)

    return certs


def score_bounds(x_prime: Dict[str, float], certs: List[Dict],
                 dirs: Dict[str, int]):
    """(lower, upper) bounds on score(x') from the certificate lattice.
    Pure lattice comparison — no model access."""
    lower = upper = None
    for c in certs:
        if _dominates(x_prime, c["point"], dirs):
            lower = c["score"] if lower is None else max(lower, c["score"])
        if _dominates(c["point"], x_prime, dirs):
            upper = c["score"] if upper is None else min(upper, c["score"])
    return lower, upper
