"""IEEE-track master evaluation harness.

Multi-seed (default 10), multi-dataset (synthetic / German Credit / FICO HELOC)
evaluation of the contestability runtime. Everything decision-critical goes
through the REAL redecision module (regcontest.redecision.redecide) on signed
artifact dicts; the harness never re-implements the soundness path.

Experiments produced (per dataset, mean +/- 95% CI over seeds):
  model        AUC, exact structural monotonicity verification (XGBoost + LightGBM)
  E4-random    escalation + unsoundness, witness vs certificate mode
  E4-selfint   the same under a self-interested (boundary-directed) distribution
  E4-mixed     contestations over ALL model features -> region-coverage escalations
  adversary    binary-search customer: escalation + bits of boundary localised
  sensitivity  k in {5,10,20,40,80} x {uniform, greedy} placement (C2)
  band-equiv   decision-bound certificates agree with raw-score certificates (C1)
  extraction   surrogate fidelity from raw certs vs band certs vs answers (C1)
  ablation     drift guard on/off (stale replay), signature on/off (tamper)
  baseline     DiCE post-hoc counterfactuals: validity + drift invalidation
  latency      redecide() latency percentiles

Writes ieee/experiments/results.json. Run:
  ../.venv/Scripts/python.exe scripts/eval_ieee.py --seeds 10
"""

from __future__ import annotations
import argparse
import dataclasses
import datetime as _dt
import json
import os
import sys
import time
import warnings

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
warnings.filterwarnings("ignore")

from regcontest import assembler
from regcontest import boxbounds
from regcontest import datasets as ds_mod
from regcontest import placement
from regcontest import verify_monotone as vm
from regcontest.manifests import Manifest, REGISTRY
from regcontest.redecision import redecide
from regcontest.signing import SIGNER

EPS = 1e-9


def wilson_upper(k: int, n: int, z: float = 1.96) -> float:
    """Upper end of the Wilson score interval for k/n (per-cent)."""
    if n == 0:
        return 100.0
    p = k / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    rad = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return round(100.0 * (centre + rad) / denom, 4)


import math


# ----------------------------------------------------------------- utils ----

def ci95(vals):
    """mean and 95% t-interval over seeds."""
    import scipy.stats as st
    a = np.asarray([v for v in vals if v is not None], dtype=float)
    if len(a) == 0:
        return None
    m = float(a.mean())
    if len(a) < 2 or a.std(ddof=1) == 0:
        return {"mean": round(m, 3), "ci95": [round(m, 3), round(m, 3)], "n_seeds": len(a)}
    h = st.t.ppf(0.975, len(a) - 1) * a.std(ddof=1) / np.sqrt(len(a))
    return {"mean": round(m, 3), "ci95": [round(m - h, 3), round(m + h, 3)], "n_seeds": len(a)}


class ModelW:
    """Uniform batch wrapper over an XGBoost or LightGBM booster."""

    def __init__(self, booster, features, kind):
        self._b, self.features, self.kind = booster, features, kind

    def batch(self, X2d: np.ndarray) -> np.ndarray:
        if self.kind.startswith("xgb"):
            import xgboost as xgb
            return self._b.predict(xgb.DMatrix(X2d, feature_names=self.features))
        return self._b.predict(X2d)

    def row(self, x: dict) -> np.ndarray:
        return np.array([float(x[f]) for f in self.features], dtype=float)

    def predict(self, x: dict) -> float:
        return float(self.batch(self.row(x)[None, :])[0])


def train_xgb(Xtr, ytr, spec):
    import xgboost as xgb
    mono = "(" + ",".join(str(spec.dirs.get(f, 0)) for f in spec.features) + ")"
    params = {"objective": "binary:logistic", "max_depth": 4, "eta": 0.1,
              "monotone_constraints": mono, "eval_metric": "auc", "verbosity": 0}
    d = xgb.DMatrix(Xtr, label=ytr, feature_names=spec.features)
    return xgb.train(params, d, num_boost_round=150)


def train_lgb(Xtr, ytr, spec):
    import lightgbm as lgb
    mono = [spec.dirs.get(f, 0) for f in spec.features]
    m = lgb.LGBMClassifier(n_estimators=150, max_depth=4, learning_rate=0.1,
                           monotone_constraints=mono, verbose=-1)
    m.fit(Xtr, ytr)

    class _W:
        def predict(self, X2d):
            return m.predict_proba(X2d)[:, 1]
    w = _W()
    w.booster_ = m.booster_
    return w


def decide_scores(scores: np.ndarray, cutoffs) -> np.ndarray:
    """0=rejected 1=review 2=approved"""
    out = np.zeros(len(scores), dtype=int)
    out[scores >= cutoffs["review"]] = 1
    out[scores >= cutoffs["approve"]] = 2
    return out


DECISION_NAME = {0: "rejected", 1: "manual_review", 2: "approved"}


def register_manifest(spec, cutoffs, bump=None):
    mv = f"ieee-{spec.name}-v1"
    man = Manifest(
        use_case_id=f"ieee_{spec.name}", manifest_version=mv,
        policy_bundle_version=(bump or f"pol-ieee-{spec.name}-v1"),
        features=list(spec.features), monotone_directions=dict(spec.dirs),
        actionable_features=list(spec.actionable), metrics={}, hard_clauses=[],
        approve_cutoff=cutoffs["approve"], review_cutoff=cutoffs["review"],
        evidence_catalog=[], scorer_params=None, derive=lambda a: a)
    if bump is None:
        REGISTRY[mv] = man
    return man


def sign_artifact(x: dict, score: float, spec, cutoffs, certs, cfs, model_kind):
    a = {
        "artifact_id": f"ieee-{spec.name}-{abs(hash(tuple(sorted(x.items())))) % 10**10}",
        "manifest_version": f"ieee-{spec.name}-v1",
        "policy_bundle_version": f"pol-ieee-{spec.name}-v1",
        "model_version": model_kind,
        "issued_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "decision": "rejected",
        "score": round(float(score), 6),
        "inputs": {k: float(v) for k, v in x.items()},
        "monotone_features": dict(spec.dirs),
        "decision_cutoffs": {"approve": float(cutoffs["approve"]),
                             "review": float(cutoffs["review"])},
        "bound_policy_clauses": [],
        "score_certificates": certs,
        "minimal_counterfactuals": cfs,
    }
    a["signature"] = SIGNER.sign(a)
    return a


# --------------------------------------------------- vectorised dominance ---

def dom_matrix(A, B, dvec):
    """A (n,d), B (m,d): out[i,j] = A[i] dominates B[j] under directions dvec."""
    diff = (A[:, None, :] - B[None, :, :]) * dvec[None, None, :]
    return (diff >= -EPS).all(axis=2)


def bounds_decide(contests_mu, certs_mu, cert_scores, dvec, cutoffs):
    """Vectorised score_bounds + decision for a fixed cert set.
    Returns array of -1 (escalate) or 0/1/2 decisions."""
    dl = dom_matrix(contests_mu, certs_mu, dvec)          # contest dominates cert -> lower
    du = dom_matrix(certs_mu, contests_mu, dvec).T        # cert dominates contest -> upper
    lo = np.where(dl, cert_scores[None, :], -np.inf).max(axis=1)
    up = np.where(du, cert_scores[None, :], np.inf).min(axis=1)
    out = np.full(len(contests_mu), -1, dtype=int)
    out[(lo > -np.inf) & (lo >= cutoffs["approve"])] = 2
    rej = (up < np.inf) & (up < cutoffs["review"]) & (out == -1)
    out[rej] = 0
    rev = (lo > -np.inf) & (up < np.inf) & (lo >= cutoffs["review"]) & \
          (up < cutoffs["approve"]) & (out == -1)
    out[rev] = 1
    return out


def robust_greedy_fast(base_mu, base_score, cand_mu, cand_scores, train_sets,
                       dvec, cutoffs, k):
    """DRO-flavoured placement: greedily maximise the WORST-CASE coverage over
    an ambiguity set of contestation distributions (subsets of the placement
    sample split by contest type and delta magnitude). Robust-submodular
    heuristic in the spirit of Krause et al.; no (1-1/e) claim is made for the
    min objective — the measured curves are the evidence."""
    all_mu = np.vstack([base_mu[None, :], cand_mu])
    all_sc = np.concatenate([[base_score], cand_scores])
    states = []
    for tm in train_sets:
        dl = dom_matrix(tm, all_mu, dvec)
        du = dom_matrix(all_mu, tm, dvec).T
        lo = np.where(dl[:, :1], all_sc[0], -np.inf).max(axis=1)
        up = np.where(du[:, :1], all_sc[0], np.inf).min(axis=1)
        states.append([dl, du, lo, up])

    def cov(l, u):
        c = (l >= cutoffs["approve"]) | ((u < np.inf) & (u < cutoffs["review"]))
        c |= (l >= cutoffs["review"]) & (u < cutoffs["approve"]) & \
             (l > -np.inf) & (u < np.inf)
        return float(c.mean()) if len(l) else 0.0

    chosen = []
    remaining = set(range(1, len(all_mu)))
    cur = min(cov(s[2], s[3]) for s in states)
    for _ in range(k):
        best, bj, blu = cur, None, None
        for j in remaining:
            worst, lus = 1.0, []
            for dl, du, lo, up in states:
                l2 = np.maximum(lo, np.where(dl[:, j], all_sc[j], -np.inf))
                u2 = np.minimum(up, np.where(du[:, j], all_sc[j], np.inf))
                lus.append((l2, u2))
                worst = min(worst, cov(l2, u2))
            if worst > best + 1e-12:
                best, bj, blu = worst, j, lus
        if bj is None:
            break
        chosen.append(bj - 1)
        for s, (l2, u2) in zip(states, blu):
            s[2], s[3] = l2, u2
        cur = best
        remaining.discard(bj)
    return chosen


def greedy_fast(base_mu, base_score, cand_mu, cand_scores, train_mu, dvec, cutoffs, k):
    """Numpy greedy anchored-coverage placement (C2). Returns chosen indices."""
    n = len(train_mu)
    all_mu = np.vstack([base_mu[None, :], cand_mu])
    all_sc = np.concatenate([[base_score], cand_scores])
    dl = dom_matrix(train_mu, all_mu, dvec)
    du = dom_matrix(all_mu, train_mu, dvec).T
    lo = np.where(dl[:, :1], all_sc[0], -np.inf).max(axis=1)
    up = np.where(du[:, :1], all_sc[0], np.inf).min(axis=1)

    def covered(l, u):
        c = (l >= cutoffs["approve"]) | ((u < np.inf) & (u < cutoffs["review"]))
        c |= (l >= cutoffs["review"]) & (u < cutoffs["approve"]) & (l > -np.inf) & (u < np.inf)
        return int(c.sum())

    cur = covered(lo, up)
    chosen = []
    remaining = set(range(1, len(all_mu)))
    for _ in range(k):
        best_gain, best_j, best_lu = 0, None, None
        for j in remaining:
            l2 = np.maximum(lo, np.where(dl[:, j], all_sc[j], -np.inf))
            u2 = np.minimum(up, np.where(du[:, j], all_sc[j], np.inf))
            g = covered(l2, u2) - cur
            if g > best_gain:
                best_gain, best_j, best_lu = g, j, (l2, u2)
        if best_j is None:
            break
        chosen.append(best_j - 1)
        lo, up = best_lu
        cur += best_gain
        remaining.discard(best_j)
    return chosen


def slim_e4(model, spec, X, te, fidx, mu_feats, ranges, cutoffs, rng,
            n_art=20, m_per=6):
    """Compact witness-vs-certificate E4 (random battery) for a given model
    and cutoff regime. Used for the full LightGBM replication (A4) and the
    cutoff-regime ablation (A7). Same artifact recipe, same real redecide()."""
    register_manifest(spec, cutoffs)

    def fullrow(x_dict):
        return np.array([float(x_dict[f]) for f in spec.features])

    te_dec = decide_scores(model.batch(X[te]), cutoffs)
    rej = te[te_dec == 0]
    rng.shuffle(rej)
    arts = []
    for ridx in rej[:n_art]:
        x = {f: float(X[ridx, fidx[f]]) for f in spec.features}
        cfs = []
        for f in spec.actionable:
            lo_r, hi_r = ranges[f]
            target = hi_r if spec.dirs[f] > 0 else lo_r
            steps = np.linspace(x[f], target, 25)[1:]
            rows = np.tile(fullrow(x), (len(steps), 1))
            rows[:, fidx[f]] = steps
            ok = np.nonzero(model.batch(rows) >= cutoffs["approve"])[0]
            if len(ok):
                cfs.append({"cf_id": f"cf_{f}", "predicted_outcome": "approved",
                            "temporal_validity": "60d",
                            "changes": [{"feature": f, "from": x[f],
                                         "to": round(float(steps[ok[0]]), 6)}]})
            if len(cfs) >= 3:
                break
        pts = [{ff: x[ff] for ff in mu_feats}]
        for cf in cfs:
            p = {ff: x[ff] for ff in mu_feats}
            p[cf["changes"][0]["feature"]] = cf["changes"][0]["to"]
            pts.append(p)
        acts = spec.actionable
        for i, fa in enumerate(acts):
            for fb in acts[i + 1:]:
                for frac in (0.25, 0.5):
                    p = {ff: x[ff] for ff in mu_feats}
                    for f2 in (fa, fb):
                        lo_r, hi_r = ranges[f2]
                        tgt = hi_r if spec.dirs[f2] > 0 else lo_r
                        p[f2] = round(x[f2] + frac * (tgt - x[f2]), 6)
                    pts.append(p)
        for frac in (0.35, 0.7):
            p = {ff: x[ff] for ff in mu_feats}
            for f2 in acts:
                lo_r, hi_r = ranges[f2]
                tgt = lo_r if spec.dirs[f2] > 0 else hi_r
                p[f2] = round(x[f2] + frac * (tgt - x[f2]), 6)
            pts.append(p)
        seen, uniq = set(), []
        for p in pts:
            key = tuple(p[f] for f in mu_feats)
            if key not in seen:
                seen.add(key)
                uniq.append(p)
        uniq = uniq[:12]
        rows = np.tile(fullrow(x), (len(uniq), 1))
        for j, p in enumerate(uniq):
            for f2 in mu_feats:
                rows[j, fidx[f2]] = p[f2]
        csc = model.batch(rows)
        certs = [{"cert_id": ("cert_base" if j == 0 else f"cert_{j}"),
                  "point": {k2: float(v2) for k2, v2 in p.items()},
                  "score": round(float(csc[j]), 6)} for j, p in enumerate(uniq)]
        arts.append({"x": x, "art": sign_artifact(x, float(model.predict(x)), spec,
                                                  cutoffs, certs, cfs, model.kind)})
    out = {m: {"n": 0, "auto": 0, "unsound": 0} for m in ("witness", "certificates")}
    for A in arts:
        x = A["x"]
        for _ in range(m_per):
            f = mu_feats[rng.integers(len(mu_feats))]
            lo_r, hi_r = ranges[f]
            to = float(np.clip(x[f] + rng.uniform(-0.9, 0.9) * (hi_r - lo_r), lo_r, hi_r))
            ch = [{"feature": f, "to": round(to, 6)}]
            row = fullrow(x)
            row[fidx[f]] = to
            od = int(decide_scores(model.batch(row[None, :]), cutoffs)[0])
            for mode in out:
                r = redecide(A["art"], ch, mode=mode)
                out[mode]["n"] += 1
                if r["result"] in ("approved", "rejected", "manual_review"):
                    out[mode]["auto"] += 1
                    if r["result"] != DECISION_NAME[od]:
                        out[mode]["unsound"] += 1
    return {m: {"n": v["n"],
                "escalation_pct": 100.0 * (v["n"] - v["auto"]) / max(1, v["n"]),
                "unsound": v["unsound"]} for m, v in out.items()}


# -------------------------------------------------------------- one seed ----

def run_seed(spec, X, y, seed, cfg):
    rng = np.random.default_rng(seed)
    t_seed = time.perf_counter()
    n = len(X)
    perm = rng.permutation(n)
    n_te = int(0.3 * n)
    tr, te = perm[n_te:], perm[:n_te]
    Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]

    import sklearn.metrics as skm
    booster = train_xgb(Xtr, ytr, spec)
    model = ModelW(booster, spec.features, "xgboost-monotone")
    str_scores = model.batch(Xtr)
    auc = float(skm.roc_auc_score(yte, model.batch(Xte)))
    verify = vm.verify_xgboost(booster, spec.dirs)

    cutoffs = {"approve": float(np.quantile(str_scores, 0.55)),
               "review": float(np.quantile(str_scores, 0.40))}
    register_manifest(spec, cutoffs)
    bounder = boxbounds.BoxBounder(booster)

    fidx = {f: i for i, f in enumerate(spec.features)}
    mu_feats = sorted(spec.dirs)
    mu_idx = [fidx[f] for f in mu_feats]
    dvec = np.array([spec.dirs[f] for f in mu_feats], dtype=float)
    ranges = {f: (float(np.quantile(Xtr[:, fidx[f]], 0.02)),
                  float(np.quantile(Xtr[:, fidx[f]], 0.98))) for f in spec.features}

    te_scores = model.batch(Xte)
    te_dec = decide_scores(te_scores, cutoffs)
    rej_rows = te[te_dec == 0]
    rng.shuffle(rej_rows)
    art_rows = rej_rows[:cfg["n_artifacts"]]

    def fullrow(x_dict):
        return np.array([float(x_dict[f]) for f in spec.features])

    def mu_of(x_dict):
        return np.array([float(x_dict[f]) for f in mu_feats])

    # ---- build artifacts -------------------------------------------------
    artifacts = []
    for ridx in art_rows:
        x = {f: float(X[ridx, fidx[f]]) for f in spec.features}
        base_score = float(model.predict(x))
        # counterfactual witnesses: additive ray search per actionable feature
        cfs = []
        for f in spec.actionable:
            lo_r, hi_r = ranges[f]
            target = hi_r if spec.dirs[f] > 0 else lo_r
            steps = np.linspace(x[f], target, 25)[1:]
            rows = np.tile(fullrow(x), (len(steps), 1))
            rows[:, fidx[f]] = steps
            sc = model.batch(rows)
            ok = np.nonzero(sc >= cutoffs["approve"])[0]
            if len(ok):
                to = float(steps[ok[0]])
                cfs.append({"cf_id": f"cf_{f}", "predicted_outcome": "approved",
                            "temporal_validity": "60d",
                            "changes": [{"feature": f, "from": x[f], "to": round(to, 6)}]})
            if len(cfs) >= 3:
                break
        # default certificate lattice (k = 12), favourable + adverse
        pts = [{ff: x[ff] for ff in mu_feats}]
        for cf in cfs:
            p = {ff: x[ff] for ff in mu_feats}
            p[cf["changes"][0]["feature"]] = cf["changes"][0]["to"]
            pts.append(p)
        acts = spec.actionable
        for i, fa in enumerate(acts):
            for fb in acts[i + 1:]:
                for frac in (0.25, 0.5):
                    p = {ff: x[ff] for ff in mu_feats}
                    for f2 in (fa, fb):
                        lo_r, hi_r = ranges[f2]
                        tgt = hi_r if spec.dirs[f2] > 0 else lo_r
                        p[f2] = round(x[f2] + frac * (tgt - x[f2]), 6)
                    pts.append(p)
        for frac in (0.35, 0.7):        # adverse certificates: make rejection provable
            p = {ff: x[ff] for ff in mu_feats}
            for f2 in acts:
                lo_r, hi_r = ranges[f2]
                tgt = lo_r if spec.dirs[f2] > 0 else hi_r
                p[f2] = round(x[f2] + frac * (tgt - x[f2]), 6)
            pts.append(p)
        seen, uniq = set(), []
        for p in pts:
            key = tuple(p[f] for f in mu_feats)
            if key not in seen:
                seen.add(key)
                uniq.append(p)
        uniq = uniq[:12]
        rows = np.tile(fullrow(x), (len(uniq), 1))
        for j, p in enumerate(uniq):
            for f2 in mu_feats:
                rows[j, fidx[f2]] = p[f2]
        cert_scores = model.batch(rows)
        certs = [{"cert_id": ("cert_base" if j == 0 else f"cert_{j}"),
                  "point": {k2: float(v2) for k2, v2 in p.items()},
                  "score": round(float(cert_scores[j]), 6)}
                 for j, p in enumerate(uniq)]
        art = sign_artifact(x, base_score, spec, cutoffs, certs, cfs, model.kind)
        # A1 + B2: cutoff-free artifact — band certificates + decisive box
        # certificates; NO raw scores, NO numeric cutoffs anywhere in it. The
        # strip lives in assembler.to_cutoff_free_artifact (single source of
        # truth) so this call site can't silently drift from what
        # assembler.assert_cutoff_free checks in tests.
        box_certs = boxbounds.make_box_certificates(bounder, x, spec.features,
                                                    ranges, cutoffs)
        band_certs = [{"cert_id": c["cert_id"], "point": c["point"],
                       "band": placement.band_of(c["score"], cutoffs)} for c in certs]
        band_art = assembler.to_cutoff_free_artifact(art, band_certs, box_certs)
        assembler.assert_cutoff_free(band_art)
        artifacts.append({"x": x, "art": art, "band_art": band_art,
                          "certs": certs, "cfs": cfs, "base_score": base_score,
                          "n_box_certs": len(box_certs)})

    # ---- contestation batteries ------------------------------------------
    def battery(kind, m_per):
        """returns list of (art_i, changes, x_prime_dict)"""
        out = []
        for ai, A in enumerate(artifacts):
            x = A["x"]
            for _ in range(m_per):
                if kind == "random":
                    f = mu_feats[rng.integers(len(mu_feats))]
                    lo_r, hi_r = ranges[f]
                    to = float(np.clip(x[f] + rng.uniform(-0.9, 0.9) * (hi_r - lo_r), lo_r, hi_r))
                    ch = [{"feature": f, "to": round(to, 6)}]
                elif kind == "selfint":
                    k2 = 1 if rng.random() < 0.6 else 2
                    feats2 = list(rng.choice(spec.actionable, size=k2, replace=False))
                    ch = []
                    for f in feats2:
                        wit = next((c for c in A["cfs"]
                                    if c["changes"][0]["feature"] == f), None)
                        if wit:
                            delta = abs(wit["changes"][0]["to"] - x[f])
                        else:
                            delta = 0.3 * abs(ranges[f][1] - ranges[f][0])
                        mag = rng.uniform(0.2, 1.4) * delta
                        lo_r, hi_r = ranges[f]
                        to = float(np.clip(x[f] + spec.dirs[f] * mag, lo_r, hi_r))
                        ch.append({"feature": f, "to": round(to, 6)})
                else:  # mixed: any model feature, incl. outside F_mu
                    f = spec.features[rng.integers(len(spec.features))]
                    lo_r, hi_r = ranges[f]
                    to = float(np.clip(x[f] + rng.uniform(-0.9, 0.9) * (hi_r - lo_r), lo_r, hi_r))
                    ch = [{"feature": f, "to": round(to, 6)}]
                xp = dict(x)
                for c in ch:
                    xp[c["feature"]] = c["to"]
                out.append((ai, ch, xp))
        return out

    def run_battery(contests, modes=("witness", "certificates"), art_key="art"):
        rows = np.array([fullrow(xp) for _, _, xp in contests])
        oracle = decide_scores(model.batch(rows), cutoffs)
        res = {}
        lat = []
        for mode in modes:
            auto = unsound = 0
            band_mismatch = 0
            for ci, (ai, ch, xp) in enumerate(contests):
                t0 = time.perf_counter()
                r = redecide(artifacts[ai][art_key], ch, mode=mode)
                lat.append((time.perf_counter() - t0) * 1000)
                if r["result"] in ("approved", "rejected", "manual_review"):
                    auto += 1
                    if r["result"] != DECISION_NAME[int(oracle[ci])]:
                        unsound += 1
                if mode == "certificates" and all(c["feature"] in spec.dirs for c in ch):
                    bc = placement.to_band_certs(artifacts[ai]["certs"], cutoffs)
                    bd = placement.band_decide({f: xp[f] for f in mu_feats}, bc, spec.dirs)
                    rd = r["result"] if r["result"] != "escalated" else None
                    if bd != rd:
                        band_mismatch += 1
            n_c = len(contests)
            res[mode] = {"n": n_c, "auto": auto,
                         "escalation_pct": 100.0 * (n_c - auto) / max(1, n_c),
                         "unsound": unsound,
                         "band_mismatch": band_mismatch if mode == "certificates" else None}
        res["latency_ms"] = lat
        return res

    rand_c = battery("random", cfg["m_random"])
    self_c = battery("selfint", cfg["m_selfint"])
    mixed_c = battery("mixed", cfg["m_mixed"])
    r_rand = run_battery(rand_c)
    r_self = run_battery(self_c)
    r_mixed = run_battery(mixed_c, modes=("certificates",))

    # A1/B2 end-to-end: the cutoff-free band+box artifact through the REAL
    # runtime, on every battery. Unsound must stay zero; mixed-battery
    # escalation should FALL because box certificates cover non-F_mu changes.
    rb_rand = run_battery(rand_c, modes=("certificates",), art_key="band_art")
    rb_self = run_battery(self_c, modes=("certificates",), art_key="band_art")
    rb_mixed = run_battery(mixed_c, modes=("certificates",), art_key="band_art")

    # region-test escalations in mixed battery (touching non-F_mu)
    non_mu_contests = sum(1 for _, ch, _ in mixed_c
                          if any(c["feature"] not in spec.dirs for c in ch))

    # ---- binary-search adversary ------------------------------------------
    adv_auto = adv_total = adv_unsound = 0
    bits = []
    for A in artifacts:
        x = A["x"]
        f = spec.actionable[0]
        lo_r, hi_r = ranges[f]
        a_lo = x[f]
        a_hi = hi_r if spec.dirs[f] > 0 else lo_r
        width0 = abs(a_hi - a_lo) or 1.0
        for _ in range(10):
            mid = 0.5 * (a_lo + a_hi)
            ch = [{"feature": f, "to": round(float(mid), 6)}]
            r = redecide(A["art"], ch)
            adv_total += 1
            xp_row = fullrow(x)
            xp_row[fidx[f]] = mid
            oracle_d = int(decide_scores(model.batch(xp_row[None, :]), cutoffs)[0])
            if r["result"] in ("approved", "rejected", "manual_review"):
                adv_auto += 1
                if r["result"] != DECISION_NAME[oracle_d]:
                    adv_unsound += 1
                if r["result"] == "approved":
                    a_hi = mid
                else:
                    a_lo = mid
            else:
                a_lo = mid      # adversary treats escalation as 'not provably approved'
        width = abs(a_hi - a_lo)
        bits.append(np.log2(width0 / max(width, 1e-9)) if width < width0 else 0.0)

    # ---- sensitivity grid (C2) ---------------------------------------------
    eval_pool = [(ai, ch, xp) for (ai, ch, xp) in rand_c + self_c
                 if all(c["feature"] in spec.dirs for c in ch)]
    # A2: properly powered placement sample (>=10x the evaluation draw)
    mt = cfg.get("m_greedy_train", 30)
    train_pool = battery("random", mt) + battery("selfint", mt)
    sens = {}
    for k in cfg["k_grid"]:
        esc_u, esc_g, esc_r, n_ev = 0, 0, 0, 0
        uns_u = uns_g = uns_r = 0
        for ai, A in enumerate(artifacts):
            x = A["x"]
            ev = [(ch, xp) for (aj, ch, xp) in eval_pool if aj == ai]
            trn_full = [(ch, xp) for (aj, ch, xp) in train_pool
                        if aj == ai and all(c["feature"] in spec.dirs for c in ch)]
            trn = [xp for _, xp in trn_full]
            if not ev:
                continue
            ev_mu = np.array([[xp[f] for f in mu_feats] for _, xp in ev])
            ev_rows = np.array([fullrow(xp) for _, xp in ev])
            oracle = decide_scores(model.batch(ev_rows), cutoffs)
            base_mu = mu_of(x)
            # uniform
            upts = placement.uniform_lattice(x, spec, ranges, k)
            urows = np.tile(fullrow(x), (len(upts), 1))
            for j, p in enumerate(upts):
                for f2 in mu_feats:
                    urows[j, fidx[f2]] = p[f2]
            u_mu = np.array([[p[f] for f in mu_feats] for p in upts])
            u_sc = model.batch(urows)
            u_mu = np.vstack([base_mu[None, :], u_mu])
            u_sc = np.concatenate([[A["base_score"]], u_sc])
            dec_u = bounds_decide(ev_mu, u_mu, u_sc, dvec, cutoffs)
            # greedy
            cands = placement.make_candidates(x, spec, ranges)
            crows = np.tile(fullrow(x), (len(cands), 1))
            for j, p in enumerate(cands):
                for f2 in mu_feats:
                    crows[j, fidx[f2]] = p[f2]
            c_mu = np.array([[p[f] for f in mu_feats] for p in cands])
            c_sc = model.batch(crows)
            trn_mu = np.array([[xp[f] for f in mu_feats] for xp in trn]) if trn else ev_mu
            gsel = greedy_fast(base_mu, A["base_score"], c_mu, c_sc, trn_mu, dvec, cutoffs, k)
            g_mu = np.vstack([base_mu[None, :], c_mu[gsel]]) if gsel else base_mu[None, :]
            g_sc = np.concatenate([[A["base_score"]], c_sc[gsel]]) if gsel else \
                np.array([A["base_score"]])
            dec_g = bounds_decide(ev_mu, g_mu, g_sc, dvec, cutoffs)
            # DRO-style robust arm: ambiguity set = placement-sample subsets by
            # contest type and delta magnitude
            if len(trn_full) >= 12:
                mags = []
                for ch, xp in trn_full:
                    m = sum(abs(float(c["to"]) - x[c["feature"]])
                            / max(1e-9, ranges[c["feature"]][1] - ranges[c["feature"]][0])
                            for c in ch)
                    mags.append(m)
                med = float(np.median(mags))
                subsets = [trn,
                           [xp for (ch, xp) in trn_full if len(ch) == 1],
                           [xp for (ch, xp) in trn_full if len(ch) > 1],
                           [xp for (ch, xp), m in zip(trn_full, mags) if m <= med],
                           [xp for (ch, xp), m in zip(trn_full, mags) if m > med]]
                train_sets = [np.array([[p[f] for f in mu_feats] for p in s])
                              for s in subsets if len(s) >= 4]
                rsel = robust_greedy_fast(base_mu, A["base_score"], c_mu, c_sc,
                                          train_sets, dvec, cutoffs, k)
            else:
                rsel = gsel
            r_mu = np.vstack([base_mu[None, :], c_mu[rsel]]) if rsel else base_mu[None, :]
            r_sc = np.concatenate([[A["base_score"]], c_sc[rsel]]) if rsel else \
                np.array([A["base_score"]])
            dec_r = bounds_decide(ev_mu, r_mu, r_sc, dvec, cutoffs)
            n_ev += len(ev)
            esc_u += int((dec_u == -1).sum())
            esc_g += int((dec_g == -1).sum())
            esc_r += int((dec_r == -1).sum())
            uns_u += int(((dec_u != -1) & (dec_u != oracle)).sum())
            uns_g += int(((dec_g != -1) & (dec_g != oracle)).sum())
            uns_r += int(((dec_r != -1) & (dec_r != oracle)).sum())
        sens[str(k)] = {"n": n_ev,
                        "uniform_escalation_pct": 100.0 * esc_u / max(1, n_ev),
                        "greedy_escalation_pct": 100.0 * esc_g / max(1, n_ev),
                        "robust_escalation_pct": 100.0 * esc_r / max(1, n_ev),
                        "uniform_unsound": uns_u, "greedy_unsound": uns_g,
                        "robust_unsound": uns_r}

    # ---- extraction (C1) ----------------------------------------------------
    from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier
    Xq, yq_raw, yq_band = [], [], []
    for A in artifacts:
        for c in A["certs"]:
            row = fullrow(A["x"]).copy()
            for f2, v2 in c["point"].items():
                row[fidx[f2]] = v2
            Xq.append(row)
            yq_raw.append(c["score"])
            yq_band.append(placement.band_of(c["score"], cutoffs))
    Xa, ya = [], []
    for (ai, ch, xp) in rand_c + self_c:
        r = redecide(artifacts[ai]["art"], ch)
        if r["result"] in ("approved", "rejected", "manual_review"):
            Xa.append(fullrow(xp))
            ya.append({"rejected": 0, "manual_review": 1, "approved": 2}[r["result"]])
    hold = te[rng.permutation(len(te))[:600]]
    Xh = X[hold]
    truth = decide_scores(model.batch(Xh), cutoffs)
    # A3: LOCAL evaluation set — perturbation neighbourhoods of the leaked
    # artifacts (the attacker's actual objective: the boundary near targets).
    loc_rows = []
    for A in artifacts:
        base = fullrow(A["x"])
        for _ in range(20):
            row = base.copy()
            for f in spec.features:
                lo_r, hi_r = ranges[f]
                row[fidx[f]] = np.clip(row[fidx[f]] + rng.uniform(-0.3, 0.3) * (hi_r - lo_r),
                                       lo_r, hi_r)
            loc_rows.append(row)
    loc_rows = np.array(loc_rows)
    loc_truth = decide_scores(model.batch(loc_rows), cutoffs)

    def fid_reg(Xs, ys, Xe, te_):
        if len(Xs) < 10:
            return None
        g = GradientBoostingRegressor(n_estimators=80, max_depth=3).fit(np.array(Xs), np.array(ys))
        pred = decide_scores(g.predict(Xe), cutoffs)
        return 100.0 * float((pred == te_).mean())

    def fid_clf(Xs, ys, Xe, te_):
        if len(Xs) < 10 or len(set(ys)) < 2:
            return None
        g = GradientBoostingClassifier(n_estimators=80, max_depth=3).fit(np.array(Xs), np.array(ys))
        return 100.0 * float((g.predict(Xe) == te_).mean())

    n_q = len(Xq)
    rand_rows = Xtr[rng.permutation(len(Xtr))[:n_q]]
    rand_scores = list(model.batch(rand_rows))
    extraction = {
        "n_leaked_certs": n_q,
        "fidelity_raw_certs_pct": fid_reg(Xq, yq_raw, Xh, truth),
        "fidelity_band_certs_pct": fid_clf(Xq, yq_band, Xh, truth),
        "fidelity_answers_only_pct": fid_clf(Xa, ya, Xh, truth),
        "fidelity_oracle_queries_pct": fid_reg(list(rand_rows), rand_scores, Xh, truth),
        "local_fidelity_raw_certs_pct": fid_reg(Xq, yq_raw, loc_rows, loc_truth),
        "local_fidelity_band_certs_pct": fid_clf(Xq, yq_band, loc_rows, loc_truth),
        "local_fidelity_answers_only_pct": fid_clf(Xa, ya, loc_rows, loc_truth),
        "local_fidelity_oracle_queries_pct": fid_reg(list(rand_rows), rand_scores,
                                                     loc_rows, loc_truth),
    }

    # ---- ablations -----------------------------------------------------------
    bumped_cut = {"approve": cutoffs["approve"] + 0.05, "review": cutoffs["review"]}
    bumped = register_manifest(spec, bumped_cut, bump=f"pol-ieee-{spec.name}-v2")
    guard_esc = guard_total = 0
    noguard_unsound = noguard_auto = 0
    sub = rand_c[: min(len(rand_c), 120)]
    rows = np.array([fullrow(xp) for _, _, xp in sub])
    new_oracle = decide_scores(model.batch(rows), bumped_cut)
    for ci, (ai, ch, xp) in enumerate(sub):
        r = redecide(artifacts[ai]["art"], ch,
                     current={"manifest": bumped, "model_kind": model.kind})
        guard_total += 1
        if r["result"] == "escalated":
            guard_esc += 1
        r2 = redecide(artifacts[ai]["art"], ch)     # guard ablated (no context)
        if r2["result"] in ("approved", "rejected", "manual_review"):
            noguard_auto += 1
            if r2["result"] != DECISION_NAME[int(new_oracle[ci])]:
                noguard_unsound += 1
    # tamper
    import copy
    tamper_esc = tamper_total = tamper_unsound_if_unchecked = 0
    for A in artifacts[: min(10, len(artifacts))]:
        bad = copy.deepcopy(A["art"])
        for c in bad["score_certificates"]:
            c["score"] = round(min(0.99, c["score"] + 0.30), 6)
        for (ai, ch, xp) in rand_c[:3]:
            r = redecide(bad, ch)
            tamper_total += 1
            if r["result"] == "escalated" and "signature" in r["reason"]:
                tamper_esc += 1
        bad2 = {k: v for k, v in bad.items() if k != "signature"}
        bad2["signature"] = SIGNER.sign(bad2)       # simulates disabled verification
        for (ai, ch, xp) in rand_c[:3]:
            r = redecide(bad2, ch)
            if r["result"] in ("approved", "rejected", "manual_review"):
                row = fullrow(artifacts[0]["x"]).copy()
                xp2 = dict(A["x"])
                for c in ch:
                    xp2[c["feature"]] = c["to"]
                od = int(decide_scores(model.batch(fullrow(xp2)[None, :]), cutoffs)[0])
                if r["result"] != DECISION_NAME[od]:
                    tamper_unsound_if_unchecked += 1

    # ---- DiCE baseline ---------------------------------------------------------
    dice_res = {"method": None}
    try:
        import pandas as pd
        import dice_ml
        from xgboost import XGBClassifier
        clf = XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.1,
                            monotone_constraints="(" + ",".join(
                                str(spec.dirs.get(f, 0)) for f in spec.features) + ")",
                            verbosity=0)
        clf.fit(Xtr, ytr)
        df = pd.DataFrame(Xtr, columns=spec.features)
        df["y"] = ytr
        d = dice_ml.Data(dataframe=df, continuous_features=list(spec.features),
                         outcome_name="y")
        mdl = dice_ml.Model(model=clf, backend="sklearn")
        exp = dice_ml.Dice(d, mdl, method="random")
        valid = total = drift_invalid = 0
        for A in artifacts[: min(10, len(artifacts))]:
            q = pd.DataFrame([[A["x"][f] for f in spec.features]], columns=spec.features)
            try:
                cf = exp.generate_counterfactuals(q, total_CFs=1, desired_class=1,
                                                  verbose=False)
                cfd = cf.cf_examples_list[0].final_cfs_df
                if cfd is None or len(cfd) == 0:
                    continue
                row = cfd[spec.features].values[0].astype(float)
                total += 1
                sc = float(model.batch(row[None, :])[0])
                if sc >= cutoffs["approve"]:
                    valid += 1
                    if sc < bumped_cut["approve"]:
                        drift_invalid += 1
            except Exception:
                continue
        dice_res = {"method": "dice-ml(random)", "n": total, "valid": valid,
                    "validity_pct": 100.0 * valid / max(1, total),
                    "silently_invalidated_by_drift": drift_invalid,
                    "drift_invalidation_pct": 100.0 * drift_invalid / max(1, valid)}
    except Exception as e:  # pragma: no cover
        dice_res = {"method": f"unavailable: {type(e).__name__}", "n": 0}

    # ---- LightGBM breadth: full E4 replication (A4) --------------------------
    lgb_out = None
    try:
        lw = train_lgb(Xtr, ytr, spec)
        lmodel = ModelW(lw, spec.features, "lightgbm-monotone")
        lauc = float(skm.roc_auc_score(yte, lmodel.batch(Xte)))
        lverify = vm.verify_lightgbm(lw.booster_, spec.dirs)
        lcut = {"approve": float(np.quantile(lmodel.batch(Xtr), 0.55)),
                "review": float(np.quantile(lmodel.batch(Xtr), 0.40))}
        le4 = slim_e4(lmodel, spec, X, te, fidx, mu_feats, ranges, lcut,
                      np.random.default_rng(seed + 1000))
        register_manifest(spec, cutoffs)   # restore the xgb regime
        lgb_out = {"auc": lauc, "monotone_proven": lverify["proven"],
                   "trees": lverify["trees"], "E4": le4}
    except Exception as e:  # pragma: no cover
        lgb_out = {"error": str(e)[:120]}

    # ---- Cutoff-regime ablation (A7): same model, shifted decision policy ----
    regimes = {}
    for qa, qr in ((0.45, 0.35), (0.65, 0.50)):
        rcut = {"approve": float(np.quantile(str_scores, qa)),
                "review": float(np.quantile(str_scores, qr))}
        regimes[f"q{int(qa * 100)}/{int(qr * 100)}"] = slim_e4(
            model, spec, X, te, fidx, mu_feats, ranges, rcut,
            np.random.default_rng(seed + 2000))
    register_manifest(spec, cutoffs)

    lat = np.array(r_rand["latency_ms"] + r_self["latency_ms"])
    return {
        "auc": auc, "monotone_proven": verify["proven"], "trees": verify["trees"],
        "n_artifacts": len(artifacts),
        "cutoffs": cutoffs,
        "E4_random": {m: r_rand[m] for m in ("witness", "certificates")},
        "E4_selfint": {m: r_self[m] for m in ("witness", "certificates")},
        "E4_mixed": {"certificates": r_mixed["certificates"],
                     "non_mu_share_pct": 100.0 * non_mu_contests / max(1, len(mixed_c))},
        "E4_band_artifact": {"random": rb_rand["certificates"],
                             "selfint": rb_self["certificates"],
                             "mixed": rb_mixed["certificates"]},
        "n_box_certs_mean": float(np.mean([A["n_box_certs"] for A in artifacts])),
        "regimes": regimes,
        "adversary": {"n": adv_total,
                      "escalation_pct": 100.0 * (adv_total - adv_auto) / max(1, adv_total),
                      "unsound": adv_unsound,
                      "bits_localised_mean": float(np.mean(bits)) if bits else None},
        "sensitivity": sens,
        "band_mismatches": r_rand["certificates"]["band_mismatch"]
        + r_self["certificates"]["band_mismatch"],
        "extraction": extraction,
        "ablation_drift": {"n": guard_total, "guard_escalated": guard_esc,
                           "guard_escalation_pct": 100.0 * guard_esc / max(1, guard_total),
                           "noguard_auto": noguard_auto,
                           "noguard_unsound_replays": noguard_unsound},
        "ablation_tamper": {"n": tamper_total, "tamper_escalated": tamper_esc,
                            "unsound_if_verification_disabled": tamper_unsound_if_unchecked},
        "dice": dice_res,
        "lightgbm": lgb_out,
        "redecide_p50_ms": float(np.percentile(lat, 50)),
        "redecide_p95_ms": float(np.percentile(lat, 95)),
        "seed_wall_s": round(time.perf_counter() - t_seed, 1),
    }


# ------------------------------------------------------------- aggregate ----

def aggregate(per_seed):
    ag = {}
    ag["auc"] = ci95([s["auc"] for s in per_seed])
    ag["monotone_proven_all_seeds"] = all(s["monotone_proven"] for s in per_seed)
    for batt in ("E4_random", "E4_selfint"):
        ag[batt] = {}
        for mode in ("witness", "certificates"):
            ag[batt][mode] = {
                "escalation_pct": ci95([s[batt][mode]["escalation_pct"] for s in per_seed]),
                "unsound_total": int(sum(s[batt][mode]["unsound"] for s in per_seed)),
                "n_total": int(sum(s[batt][mode]["n"] for s in per_seed)),
            }
        ag[batt]["reduction_pts"] = ci95(
            [s[batt]["witness"]["escalation_pct"] - s[batt]["certificates"]["escalation_pct"]
             for s in per_seed])
    ag["E4_mixed"] = {
        "escalation_pct": ci95([s["E4_mixed"]["certificates"]["escalation_pct"]
                                for s in per_seed]),
        "unsound_total": int(sum(s["E4_mixed"]["certificates"]["unsound"] for s in per_seed)),
        "non_mu_share_pct": ci95([s["E4_mixed"]["non_mu_share_pct"] for s in per_seed]),
    }
    ag["adversary"] = {
        "escalation_pct": ci95([s["adversary"]["escalation_pct"] for s in per_seed]),
        "unsound_total": int(sum(s["adversary"]["unsound"] for s in per_seed)),
        "bits_localised": ci95([s["adversary"]["bits_localised_mean"] for s in per_seed]),
    }
    ks = per_seed[0]["sensitivity"].keys()
    ag["sensitivity"] = {k: {
        "uniform_escalation_pct": ci95([s["sensitivity"][k]["uniform_escalation_pct"]
                                        for s in per_seed]),
        "greedy_escalation_pct": ci95([s["sensitivity"][k]["greedy_escalation_pct"]
                                       for s in per_seed]),
        "robust_escalation_pct": ci95([s["sensitivity"][k]["robust_escalation_pct"]
                                       for s in per_seed]),
        "unsound_total": int(sum(s["sensitivity"][k]["uniform_unsound"]
                                 + s["sensitivity"][k]["greedy_unsound"]
                                 + s["sensitivity"][k]["robust_unsound"] for s in per_seed)),
    } for k in ks}
    ag["E4_band_artifact"] = {b: {
        "escalation_pct": ci95([s["E4_band_artifact"][b]["escalation_pct"]
                                for s in per_seed]),
        "unsound_total": int(sum(s["E4_band_artifact"][b]["unsound"] for s in per_seed)),
        "n_total": int(sum(s["E4_band_artifact"][b]["n"] for s in per_seed)),
    } for b in ("random", "selfint", "mixed")}
    ag["n_box_certs_mean"] = ci95([s["n_box_certs_mean"] for s in per_seed])
    rk = per_seed[0]["regimes"].keys()
    ag["regimes"] = {r: {m: {
        "escalation_pct": ci95([s["regimes"][r][m]["escalation_pct"] for s in per_seed]),
        "unsound_total": int(sum(s["regimes"][r][m]["unsound"] for s in per_seed)),
    } for m in ("witness", "certificates")} for r in rk}
    # A8: paired stats across seeds (witness vs certificates escalation)
    import scipy.stats as st
    ag["paired_stats"] = {}
    for batt in ("E4_random", "E4_selfint"):
        w = np.array([s[batt]["witness"]["escalation_pct"] for s in per_seed])
        c = np.array([s[batt]["certificates"]["escalation_pct"] for s in per_seed])
        d = w - c
        t, p = st.ttest_rel(w, c)
        ag["paired_stats"][batt] = {
            "t": round(float(t), 3), "p_raw": float(p),
            "cohens_d": round(float(d.mean() / max(1e-12, d.std(ddof=1))), 2)}
    # Wilson upper bounds on the (zero) unsound rates
    for batt in ("E4_random", "E4_selfint"):
        k_u = ag[batt]["certificates"]["unsound_total"]
        n_u = ag[batt]["certificates"]["n_total"]
        ag[batt]["certificates"]["unsound_wilson95_upper_pct"] = wilson_upper(k_u, n_u)
    ag["band_mismatches_total"] = int(sum(s["band_mismatches"] for s in per_seed))
    ag["extraction"] = {k: ci95([s["extraction"][k] for s in per_seed])
                        for k in per_seed[0]["extraction"] if k != "n_leaked_certs"}
    ag["extraction"]["n_leaked_certs"] = ci95([s["extraction"]["n_leaked_certs"]
                                               for s in per_seed])
    ag["ablation_drift"] = {
        "guard_escalation_pct": ci95([s["ablation_drift"]["guard_escalation_pct"]
                                      for s in per_seed]),
        "noguard_unsound_replays_total": int(sum(s["ablation_drift"]["noguard_unsound_replays"]
                                                 for s in per_seed)),
        "noguard_auto_total": int(sum(s["ablation_drift"]["noguard_auto"] for s in per_seed)),
    }
    ag["ablation_tamper"] = {
        "tamper_escalated_total": int(sum(s["ablation_tamper"]["tamper_escalated"]
                                          for s in per_seed)),
        "tamper_n_total": int(sum(s["ablation_tamper"]["n"] for s in per_seed)),
        "unsound_if_verification_disabled_total": int(sum(
            s["ablation_tamper"]["unsound_if_verification_disabled"] for s in per_seed)),
    }
    dice_ok = [s for s in per_seed if s["dice"].get("n")]
    ag["dice"] = ({
        "method": dice_ok[0]["dice"]["method"],
        "validity_pct": ci95([s["dice"]["validity_pct"] for s in dice_ok]),
        "drift_invalidation_pct": ci95([s["dice"]["drift_invalidation_pct"]
                                        for s in dice_ok]),
        "n_total": int(sum(s["dice"]["n"] for s in dice_ok)),
    } if dice_ok else {"method": "unavailable"})
    lgb_ok = [s for s in per_seed if s.get("lightgbm") and "auc" in s["lightgbm"]]
    ag["lightgbm"] = ({
        "auc": ci95([s["lightgbm"]["auc"] for s in lgb_ok]),
        "monotone_proven_all_seeds": all(s["lightgbm"]["monotone_proven"] for s in lgb_ok),
    } if lgb_ok else {"error": per_seed[0].get("lightgbm")})
    ag["redecide_p95_ms"] = ci95([s["redecide_p95_ms"] for s in per_seed])
    return ag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--data-dir", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data"))
    ap.add_argument("--out", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "experiments", "results.json"))
    ap.add_argument("--datasets", default="synthetic,german,heloc,taiwan")
    args = ap.parse_args()

    cfg = {"n_artifacts": 30, "m_random": 6, "m_selfint": 6, "m_mixed": 4,
           "m_greedy_train": 30, "k_grid": [5, 10, 20, 40, 80]}

    loaded = ds_mod.load_all(args.data_dir)
    wanted = [d for d in args.datasets.split(",") if d in loaded]
    results = {"config": cfg, "seeds": args.seeds, "datasets": {}}
    for name in wanted:
        spec, X, y = loaded[name]
        print(f"=== {name}: n={len(X)}, features={len(spec.features)}, "
              f"|F_mu|={len(spec.dirs)} ===", flush=True)
        per_seed = []
        for seed in range(args.seeds):
            s = run_seed(spec, X, y, seed, cfg)
            per_seed.append(s)
            print(f"  seed {seed}: auc={s['auc']:.3f} mono={s['monotone_proven']} "
                  f"esc_w={s['E4_random']['witness']['escalation_pct']:.1f}% "
                  f"esc_c={s['E4_random']['certificates']['escalation_pct']:.1f}% "
                  f"uns={s['E4_random']['certificates']['unsound']} "
                  f"band_mm={s['band_mismatches']} ({s['seed_wall_s']}s)", flush=True)
        results["datasets"][name] = {
            "spec": {"features": spec.features, "f_mu": sorted(spec.dirs),
                     "actionable": spec.actionable,
                     "n_raw_attributes": spec.n_raw_attributes,
                     "rows_dropped_specials": spec.rows_dropped_specials,
                     "f_mu_share_of_model_features":
                         round(100.0 * len(spec.dirs) / len(spec.features), 1),
                     "f_mu_share_of_raw_attributes":
                         round(100.0 * len(spec.dirs) / spec.n_raw_attributes, 1)},
            "aggregate": aggregate(per_seed),
            "per_seed": per_seed,
        }
    # Holm-Bonferroni step-down correction across all paired witness-vs-certificate
    # tests. Statistical unit: one paired observation per (dataset, battery, seed) --
    # the witness-mode vs certificate-mode escalation rate on that seed's fixed
    # contestation draw. n=10 seeds per test; Cohen's d below is d_z (mean paired
    # difference / SD of paired differences), which is why effect sizes run large
    # (d=5-13.8): the intervention is consistent across seeds, so between-seed
    # variance is small relative to the mean effect -- not a sign of a miscomputed d.
    import scipy.stats as st  # noqa: F401
    tests = []
    for name, dsn in results["datasets"].items():
        for batt in ("E4_random", "E4_selfint"):
            tests.append((name, batt, dsn["aggregate"]["paired_stats"][batt]["p_raw"]))
    tests.sort(key=lambda t: t[2])
    m = len(tests)
    running_max = 0.0
    for rank, (name, batt, p) in enumerate(tests):
        # Step-down Holm: adjusted p must be non-decreasing in rank, so each step
        # takes the max with the previous adjusted value (plain (m-rank)*p without
        # this can violate monotonicity and is not a valid Holm adjustment).
        running_max = max(running_max, min(1.0, (m - rank) * p))
        adj = running_max
        results["datasets"][name]["aggregate"]["paired_stats"][batt]["p_holm"] = float(adj)
        results["datasets"][name]["aggregate"]["paired_stats"][batt]["significant_at_0.01"] = \
            bool(adj < 0.01)
    results["holm_family_note"] = (
        f"Holm correction family = {m} tests (4 datasets x 2 batteries: "
        "E4_random, E4_selfint paired witness-vs-certificate escalation). "
        "Regime, LightGBM-replication, and band+box-vs-dominance comparisons "
        "reported elsewhere are descriptive (CIs only), not in this Holm family.")

    # ---- grand totals -------------------------------------------------------
    # The headline "N evaluations, unsound = M" was previously present in
    # results.json but produced by nothing in this script: no code path wrote
    # it, so the figure every document quotes did not trace to the run it
    # claimed to come from. Compute it here from the per-seed counters instead.
    #
    # An "evaluation" is one contested point put through a runtime and given an
    # answer, counted once per (seed, dataset, battery, runtime mode). Cells
    # that report only a rate and no denominator are excluded rather than
    # guessed at.
    # Counters that record a runtime ANSWERING a contestation. The sensitivity
    # study runs three placement arms over the same n, so all three count.
    _LIVE = ("unsound", "greedy_unsound", "robust_unsound", "uniform_unsound")
    # Ablation counters deliberately measure what happens with a guard turned
    # OFF. They are non-zero BY DESIGN -- that is the point of the ablation --
    # and folding them into a soundness total would misreport the system as
    # unsound. Kept separately so the number stays visible rather than dropped.
    _ABLATION = ("noguard_unsound_replays", "unsound_if_verification_disabled")

    def _walk_counts(node, out):
        if isinstance(node, dict):
            n = node.get("n")
            if isinstance(n, (int, float)):
                hit = [k for k in _LIVE if k in node]
                if hit:
                    # every arm present is its own set of n evaluations
                    out["evaluations"] += int(n) * len(hit)
                    out["unsound"] += sum(int(node[k] or 0) for k in hit)
                    out["cells"] += len(hit)
                for k in _ABLATION:
                    if k in node:
                        out["ablation_evaluations"] += int(n)
                        out["ablation_unsound"] += int(node[k] or 0)
            for v in node.values():
                _walk_counts(v, out)
        elif isinstance(node, list):
            for v in node:
                _walk_counts(v, out)

    tot = {"evaluations": 0, "unsound": 0, "cells": 0,
           "ablation_evaluations": 0, "ablation_unsound": 0}
    for name in results["datasets"]:
        for s in results["datasets"][name]["per_seed"]:
            _walk_counts(s, tot)
    results["grand_totals"] = {
        "evaluations": tot["evaluations"],
        "unsound": tot["unsound"],
        "counted_cells": tot["cells"],
        "ablation_evaluations": tot["ablation_evaluations"],
        "ablation_unsound_by_design": tot["ablation_unsound"],
        "definition": ("evaluations = one contested point answered by a runtime, "
                       "summed over (seed, dataset, battery, runtime mode, "
                       "placement arm). Ablation cells, which disable a guard on "
                       "purpose and are non-zero by design, are counted "
                       "separately and are NOT part of the soundness total."),
    }
    print(f"grand totals: {tot['evaluations']:,} evaluations, unsound = {tot['unsound']} "
          f"({tot['cells']} cells); ablations {tot['ablation_evaluations']:,} evals, "
          f"{tot['ablation_unsound']} unsound by design")

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(results, fh, indent=1, default=float)
    print("Saved ->", args.out)


if __name__ == "__main__":
    main()
