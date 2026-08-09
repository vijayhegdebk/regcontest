"""Measure the warm-started witness index (Phase 7H+).

Compares artifact-generation cost with and without the index on the same
rejected applications, on every dataset. The index supplies candidate
witnesses; each candidate is still VERIFIED with one model call before use,
and any miss or failed verification falls back to full ray search — so
soundness is identical and only latency changes.

Reports build cost, hit rate, verified-witness agreement, and the measured
speed-up. Writes ieee/experiments/index.json.
"""

from __future__ import annotations
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from regcontest import datasets as ds_mod
from regcontest.witness_index import WitnessIndex
from eval_ieee import ModelW, decide_scores, train_xgb

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "experiments", "index.json")
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "data")


def full_search(x, spec, model, fidx, ranges, cutoffs, steps=25):
    """Baseline: ray search per actionable feature (the current hot path)."""
    row = np.array([float(x[f]) for f in spec.features])
    out = {}
    for f in spec.actionable:
        lo_r, hi_r = ranges[f]
        target = hi_r if spec.dirs[f] > 0 else lo_r
        grid = np.linspace(x[f], target, steps)[1:]
        trial = np.tile(row, (len(grid), 1))
        trial[:, fidx[f]] = grid
        ok = np.nonzero(model.batch(trial) >= cutoffs["approve"])[0]
        if len(ok):
            out[f] = float(grid[ok[0]])
    return out


def indexed_search(x, spec, model, fidx, ranges, cutoffs, index, steps=25):
    """Index lookup + single verifying model call per candidate; fall back to
    full search on miss or failed verification."""
    cand = index.candidates(x)
    if cand:
        row = np.array([float(x[f]) for f in spec.features])
        rows, keys = [], []
        for f, v in cand.items():
            r = row.copy()
            r[fidx[f]] = v
            rows.append(r)
            keys.append(f)
        sc = model.batch(np.array(rows))          # ONE batched verification
        verified = {f: cand[f] for f, s in zip(keys, sc) if s >= cutoffs["approve"]}
        if verified:
            return verified, True
    return full_search(x, spec, model, fidx, ranges, cutoffs, steps), False


def run(name, spec, X, y, seed=0):
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(X))
    n_te = int(0.3 * len(X))
    tr, te = perm[n_te:], perm[:n_te]
    booster = train_xgb(X[tr], y[tr], spec)
    model = ModelW(booster, spec.features, "xgboost-monotone")
    cutoffs = {"approve": float(np.quantile(model.batch(X[tr]), 0.55)),
               "review": float(np.quantile(model.batch(X[tr]), 0.40))}
    fidx = {f: i for i, f in enumerate(spec.features)}
    ranges = {f: (float(np.quantile(X[:, fidx[f]], 0.02)),
                  float(np.quantile(X[:, fidx[f]], 0.98))) for f in spec.features}

    t0 = time.perf_counter()
    index = WitnessIndex(spec.features, spec.actionable, spec.dirs).fit(
        X[tr], model, cutoffs, rng=rng)
    build_s = time.perf_counter() - t0

    rej = te[decide_scores(model.batch(X[te]), cutoffs) == 0][:300]
    base_ms, idx_ms, agree, n_verified = [], [], 0, 0
    for ridx in rej:
        x = {f: float(X[ridx, fidx[f]]) for f in spec.features}
        t0 = time.perf_counter()
        w_base = full_search(x, spec, model, fidx, ranges, cutoffs)
        base_ms.append((time.perf_counter() - t0) * 1000)
        t0 = time.perf_counter()
        w_idx, used = indexed_search(x, spec, model, fidx, ranges, cutoffs, index)
        idx_ms.append((time.perf_counter() - t0) * 1000)
        if used:
            n_verified += 1
            # every returned witness must genuinely clear the cutoff
            row = np.array([float(x[f]) for f in spec.features])
            for f, v in w_idx.items():
                r = row.copy()
                r[fidx[f]] = v
                if float(model.batch(r[None, :])[0]) >= cutoffs["approve"]:
                    agree += 1
    return {
        "n_rejected": len(rej),
        "index_build_s": round(build_s, 2),
        "index_stats": index.stats(),
        "witness_search_p50_ms": round(float(np.percentile(base_ms, 50)), 3),
        "witness_search_p95_ms": round(float(np.percentile(base_ms, 95)), 3),
        "indexed_p50_ms": round(float(np.percentile(idx_ms, 50)), 3),
        "indexed_p95_ms": round(float(np.percentile(idx_ms, 95)), 3),
        "speedup_p50_x": round(float(np.percentile(base_ms, 50))
                               / max(1e-9, float(np.percentile(idx_ms, 50))), 2),
        "index_served_pct": round(100.0 * n_verified / max(1, len(rej)), 1),
        "served_witnesses_verified_ok": agree,
    }


def main():
    loaded = ds_mod.load_all(DATA)
    res = {}
    for name in ("synthetic", "german", "heloc", "taiwan"):
        if name not in loaded:
            continue
        spec, X, y = loaded[name]
        res[name] = run(name, spec, X, y)
        r = res[name]
        print(f"{name}: base p50 {r['witness_search_p50_ms']}ms -> indexed "
              f"{r['indexed_p50_ms']}ms ({r['speedup_p50_x']}x), served "
              f"{r['index_served_pct']}%, build {r['index_build_s']}s", flush=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=2)
    print("Saved ->", OUT)


if __name__ == "__main__":
    main()
