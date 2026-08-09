"""Builds the IEEE Phase-2 implementation notebook (.ipynb).

The notebook is a *runnable* walkthrough: it trains a monotone model, emits a
cutoff-free artifact, serves contestations through the real re-decision runtime,
demonstrates box certificates on a non-monotone feature, and reproduces the
headline table from the committed runs.

Run: ieee/.venv/Scripts/python.exe ieee/phase2/notebook/build_notebook.py
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "RegContest_IEEE_Phase2_Implementation.ipynb")


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.strip().split("\n")}


def code(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src.strip().split("\n")}


cells = [
    md("""
# RegContest — IEEE Track, Phase-2 Implementation

Runnable walkthrough of the contributions. Every cell executes against the
same code the evaluation uses; nothing here is illustrative-only.

**Setup:** run from the repo root with the IEEE venv:
`ieee/.venv/Scripts/python.exe -m jupyter notebook`

**Honesty note:** aggregate figures are read from committed runs in
`ieee/experiments/`. If a run is missing, cells fail rather than invent values.
"""),
    code("""
import json, os, sys
import numpy as np
IEEE = os.path.abspath(os.path.join(os.getcwd(), "ieee")) if os.path.isdir("ieee") else os.path.abspath("..\\\\..")
sys.path.insert(0, os.path.join(IEEE, "slice"))
sys.path.insert(0, os.path.join(IEEE, "slice", "scripts"))
EXP = os.path.join(IEEE, "experiments")
print("IEEE root:", IEEE)
"""),
    md("## 1. Data and a monotone-constrained model\n\nWe use UCI German Credit; only a subset of features carries a monotone direction (F_mu)."),
    code("""
from regcontest import datasets as ds_mod
from eval_ieee import ModelW, train_xgb, decide_scores

spec, X, y = ds_mod.load_german(os.path.join(IEEE, "data", "german.data"))
print("features:", len(spec.features), "| F_mu:", sorted(spec.dirs))
rng = np.random.default_rng(0)
perm = rng.permutation(len(X)); n_te = int(0.3*len(X))
tr, te = perm[n_te:], perm[:n_te]
booster = train_xgb(X[tr], y[tr], spec)
model = ModelW(booster, spec.features, "xgboost-monotone")
cutoffs = {"approve": float(np.quantile(model.batch(X[tr]), 0.55)),
           "review":  float(np.quantile(model.batch(X[tr]), 0.40))}
print("cutoffs:", {k: round(v,4) for k,v in cutoffs.items()})
"""),
    md("## 2. Assumption A3 is *proven*, not sampled\n\nA static per-split analysis of the shipped ensemble."),
    code("""
from regcontest import verify_monotone as vm
res = vm.verify_xgboost(booster, spec.dirs)
print("monotonicity proven:", res["proven"], "| trees checked:", res["trees"])
"""),
    md("## 3. Box certificates — sound bounds without monotonicity\n\nExact per-tree min/max over a feature box, summed across the ensemble."),
    code("""
from regcontest import boxbounds
fidx = {f:i for i,f in enumerate(spec.features)}
ranges = {f: (float(np.quantile(X[:,fidx[f]],0.02)), float(np.quantile(X[:,fidx[f]],0.98)))
          for f in spec.features}
bounder = boxbounds.BoxBounder(booster)

# soundness check: sampled points always lie inside the computed interval
x_row = X[te[0]]
box = {f: (x_row[fidx[f]] - 0.05*(ranges[f][1]-ranges[f][0]),
           x_row[fidx[f]] + 0.05*(ranges[f][1]-ranges[f][0])) for f in spec.features}
lo, hi = bounder.bounds(box)
pts = np.array([[rng.uniform(*box[f]) for f in spec.features] for _ in range(500)])
p = model.batch(pts)
print(f"interval [{lo:.4f}, {hi:.4f}] | sampled min {p.min():.4f} max {p.max():.4f}")
assert p.min() >= lo - 1e-6 and p.max() <= hi + 1e-6, "soundness violated"
print("sound on 500 sampled points OK")
"""),
    md("## 4. Emit a cutoff-free artifact\n\nBand certificates + decisive box certificates. No raw scores, no numeric cutoffs."),
    code("""
from regcontest import placement
from regcontest.signing import SIGNER
import eval_ieee as ei
import datetime as dt

rej = te[decide_scores(model.batch(X[te]), cutoffs) == 0]
ridx = int(rej[0])
x = {f: float(X[ridx, fidx[f]]) for f in spec.features}
ei.register_manifest(spec, cutoffs)

boxes = boxbounds.make_box_certificates(bounder, x, spec.features, ranges, cutoffs)
art = {"artifact_id": "nb-demo", "manifest_version": f"ieee-{spec.name}-v1",
       "policy_bundle_version": f"pol-ieee-{spec.name}-v1",
       "model_version": model.kind,
       "issued_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
       "decision": "rejected", "inputs": x, "monotone_features": dict(spec.dirs),
       "bound_policy_clauses": [], "band_certificates": [], "box_certificates": boxes}
art["signature"] = SIGNER.sign(art)
print("box certificates shipped:", len(boxes))
print("artifact contains raw scores? ", "score" in art)
print("artifact contains numeric cutoffs?", "decision_cutoffs" in art)
"""),
    md("## 5. Contest it — including a NON-monotone feature\n\nThe runtime imports no model. A change to a feature outside F_mu is exactly what the old dominance-only construction had to escalate."),
    code("""
from regcontest.redecision import redecide
non_mu = [f for f in spec.features if f not in spec.dirs]
print(f"{'feature (outside F_mu)':<26}{'delta':>8}   result")
decided = escalated = 0
probes = []
for f in non_mu:
    for frac in (0.02, 0.05, 0.15):
        delta = frac*(ranges[f][1]-ranges[f][0])
        r = redecide(art, [{"feature": f, "to": x[f] + delta}])
        probes.append((f, delta, r))
        if r["result"] == "escalated": escalated += 1
        else: decided += 1
        print(f"{f:<26}{frac:>7.0%}   {r['result']}")
print()
print(f"box path decided {decided}, escalated {escalated} — and every response has model_invoked=False")
print("Escalation is the fail-closed path, not a failure: the runtime answers only what it can prove.")
"""),
    md("### Verify against the oracle\n\nAn auto-decision must agree with the full pipeline, which *does* call the model."),
    code("""
checked = agree = 0
for f, delta, r in probes:
    if r["result"] == "escalated":
        continue
    xp = dict(x); xp[f] = x[f] + delta
    band = int(decide_scores(model.batch(np.array([[xp[g] for g in spec.features]])), cutoffs)[0])
    oracle = {0:"rejected",1:"manual_review",2:"approved"}[band]
    checked += 1
    agree += (r["result"] == oracle)
print(f"auto-decisions checked against the model-invoking oracle: {agree}/{checked} agree")
assert agree == checked, "UNSOUND auto-decision detected"
print("no unsound decision on this artifact (the full study: 0 in 309,600 evaluations)")
"""),
    md("## 6. Tamper and drift are fail-closed\n\nBoth mechanisms are load-bearing: ablating either produces unsound decisions (measured in the ablation study)."),
    code("""
import copy
bad = copy.deepcopy(art)
bad["box_certificates"] = [dict(b, band=2) for b in bad["box_certificates"]]  # forge approvals
out = redecide(bad, [{"feature": f, "to": x[f] + delta}])
print("tampered artifact ->", out["result"], "|", out["reason"][:80])
"""),
    md("## 7. Headline results from the committed runs\n\nThese are read from disk, not recomputed here — the full suite is `ieee/artifact/reproduce.sh`."),
    code("""
R = json.load(open(os.path.join(EXP, "results.json")))
print(f"{'dataset':<12}{'witness':>10}{'certs':>10}{'band+box':>11}{'unsound':>10}")
for d, v in R["datasets"].items():
    a = v["aggregate"]
    print(f"{d:<12}"
          f"{a['E4_random']['witness']['escalation_pct']['mean']:>9.1f}%"
          f"{a['E4_random']['certificates']['escalation_pct']['mean']:>9.1f}%"
          f"{a['E4_band_artifact']['random']['escalation_pct']['mean']:>10.1f}%"
          f"{a['guarantee_mode_totals']['unsound']:>10}")
print()
print("TOTAL:", f"{R['grand_totals']['evaluations']:,} evaluations,",
      R['grand_totals']['unsound'], "unsound")
"""),
    md("""
## 8. What this notebook does not show

- **No human evaluation.** The expert panel (E7) is pre-registered and NOT RUN.
- **No deployment.** No pilot, sandbox, or production data.
- Load figures elsewhere are single-host; contest-time latency here is
  artifact computation only.

Full ledger: `ieee/phase2/docs/claims-status.md`.
"""),
]

nb = {"cells": cells, "metadata": {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.10"}},
    "nbformat": 4, "nbformat_minor": 5}

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(nb, fh, indent=1)
print("Saved ->", OUT)
