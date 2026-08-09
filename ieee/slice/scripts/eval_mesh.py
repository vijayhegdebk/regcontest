"""Global KD-box mesh evaluation (Phase 7H+).

Measures what a GLOBAL adaptive box partition of the full feature domain
actually buys, versus the local slab/cube certificates in the shipped
artifact. Reports, per dataset and per depth budget:

  * number of decisive boxes (before and after face-merging)
  * decided volume fraction of the domain  (NOT 100% -- boundary cells
    straddle a cutoff by construction; this is the honest coverage number)
  * escalation and unsoundness on a global contestation battery drawn from
    the WHOLE domain, not just near the decision point
  * build cost (bound evaluations) and contest-time lookup latency

Writes ieee/experiments/mesh.json.
"""

from __future__ import annotations
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from regcontest import boxbounds
from regcontest import datasets as ds_mod
from regcontest.placement import band_of
from eval_ieee import ModelW, decide_scores, train_xgb

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "experiments", "mesh.json")
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "data")


def run_dataset(name, spec, X, y, seed=0, depths=(6, 8, 10, 12)):
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(X))
    n_te = int(0.3 * len(X))
    tr, te = perm[n_te:], perm[:n_te]
    booster = train_xgb(X[tr], y[tr], spec)
    model = ModelW(booster, spec.features, "xgboost-monotone")
    scores_tr = model.batch(X[tr])
    cutoffs = {"approve": float(np.quantile(scores_tr, 0.55)),
               "review": float(np.quantile(scores_tr, 0.40))}
    bounder = boxbounds.BoxBounder(booster)
    fidx = {f: i for i, f in enumerate(spec.features)}
    domain = {f: (float(np.quantile(X[:, fidx[f]], 0.01)),
                  float(np.quantile(X[:, fidx[f]], 0.99))) for f in spec.features}

    # global contestation battery: uniform over the domain (worst case for a
    # local construction -- these points are nowhere near any decision point)
    n_probe = 2000
    probes = np.array([[rng.uniform(*domain[f]) for f in spec.features]
                       for _ in range(n_probe)])
    truth = decide_scores(model.batch(probes), cutoffs)

    out = {"cutoffs": cutoffs, "n_features": len(spec.features), "depths": {}}
    for d in depths:
        t0 = time.perf_counter()
        mesh = boxbounds.build_global_mesh(bounder, spec.features, domain,
                                           cutoffs, max_depth=d)
        build_s = time.perf_counter() - t0
        merged = boxbounds.merge_mesh(mesh["boxes"], spec.features) \
            if len(mesh["boxes"]) <= 4000 else mesh["boxes"]
        auto = unsound = 0
        t0 = time.perf_counter()
        for i, row in enumerate(probes):
            xp = {f: float(row[fidx[f]]) for f in spec.features}
            b = boxbounds.box_decide(xp, merged)
            if b is not None:
                auto += 1
                if b != truth[i]:
                    unsound += 1
        lookup_ms = (time.perf_counter() - t0) * 1000 / n_probe
        out["depths"][str(d)] = {
            "n_boxes": mesh["n_boxes"], "n_boxes_merged": len(merged),
            "decided_volume_frac": round(mesh["decided_volume_frac"], 4),
            "bound_calls": mesh["bound_calls"],
            "build_s": round(build_s, 2),
            "global_probes": n_probe,
            "global_auto_decided_pct": round(100.0 * auto / n_probe, 2),
            "global_escalation_pct": round(100.0 * (n_probe - auto) / n_probe, 2),
            "unsound": unsound,
            "lookup_ms_per_query": round(lookup_ms, 4),
        }
        print(f"  {name} d={d}: boxes {mesh['n_boxes']}->{len(merged)} "
              f"vol {mesh['decided_volume_frac']:.3f} "
              f"global auto {100.0 * auto / n_probe:.1f}% uns {unsound} "
              f"build {build_s:.1f}s lookup {lookup_ms:.3f}ms", flush=True)
    return out


def main():
    loaded = ds_mod.load_all(DATA)
    res = {}
    for name in ("synthetic", "german", "heloc", "taiwan"):
        if name not in loaded:
            continue
        spec, X, y = loaded[name]
        print(f"=== {name} (d={len(spec.features)}) ===", flush=True)
        depths = (6, 8, 10, 12) if len(spec.features) <= 10 else (6, 8, 10)
        res[name] = run_dataset(name, spec, X, y, depths=depths)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=2)
    print("Saved ->", OUT)


if __name__ == "__main__":
    main()
