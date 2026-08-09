"""C-2 — multi-product system evaluation at portfolio scale.

Runs the FULL pipeline (decide -> gated artifact -> signed emission ->
model-free redecision vs oracle) for three banking products through the
identical code path: personal loan (5,000 synthetic applications, XGBoost
scorer), card-limit change (2,000), overdraft facility (2,000). Reports
decision distributions, emission-gate refusals, regulation-mapping coverage,
artifact overhead, and contest-time soundness. Writes
ieee/experiments/multiproduct.json.
"""

from __future__ import annotations
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest import assembler
from regcontest import decision as dm
from regcontest.manifests import CARD_LIMIT, OVERDRAFT, PERSONAL_LOAN
from regcontest.model import load_model, scorer_for
from regcontest.redecision import redecide
from regcontest.synthetic import generate

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "experiments", "multiproduct.json")

rng = random.Random(17)


def gen_card(n):
    apps = []
    for i in range(n):
        income = round(rng.triangular(25000, 225000, 55000), -2)
        apps.append({
            "monthly_income": float(income),
            "requested_limit": round(rng.uniform(0.5, 4.0) * income, -2),
            "utilization_pct": round(min(0.99, max(0.0, rng.gauss(0.4, 0.25))), 3),
            "cibil_score": float(int(min(900, max(300, rng.gauss(715, 65))))),
            "account_age_months": float(int(max(1, rng.gauss(28, 20)))),
            "subject_ref": f"card_{i}",
        })
    return apps


def gen_od(n):
    apps = []
    for i in range(n):
        income = round(rng.triangular(25000, 225000, 55000), -2)
        apps.append({
            "monthly_income": float(income),
            "requested_od_limit": round(rng.uniform(0.3, 3.0) * income, -2),
            "avg_monthly_balance": round(max(0, rng.gauss(0.7, 0.5)) * income, -2),
            "cibil_score": float(int(min(900, max(300, rng.gauss(715, 65))))),
            "account_age_months": float(int(max(1, rng.gauss(30, 22)))),
            "subject_ref": f"od_{i}",
        })
    return apps


def run_product(name, apps, model, manifest):
    dist = {"approved": 0, "rejected": 0, "manual_review": 0, "refused": 0}
    overhead_ms, artifacts = [], []
    for a in apps:
        t0 = time.perf_counter()
        ctx = dm.decide(a, model, manifest)
        try:
            art = assembler.generate_artifact(ctx, model,
                                              subject_ref=a.get("subject_ref", "x"))
            overhead_ms.append((time.perf_counter() - t0) * 1000)
            artifacts.append(art)
            dist[art.decision] += 1
        except Exception:
            dist["refused"] += 1
    covered = sum(1 for art in artifacts
                  if all(v.get("satisfied") for v in art.regulation_mapping.values()))
    # contest-time soundness battery on rejected artifacts
    rejected = [a for a in artifacts if a.decision == "rejected"][:150]
    inside = agree = 0
    rand_total = rand_auto = rand_unsound = 0
    for art in rejected:
        a = art.model_dump()
        dirs = a.get("monotone_features") or manifest.monotone_directions
        for cf in a["minimal_counterfactuals"]:
            ch = [{"feature": c["feature"], "to": c["to"]} for c in cf["changes"]]
            res = redecide(art, ch)
            xp = dict(a["inputs"])
            for c in ch:
                xp[c["feature"]] = c["to"]
            inside += 1
            if res["result"] == dm.oracle_decision(xp, model, manifest) == "approved":
                agree += 1
        for _ in range(3):
            f = rng.choice(sorted(dirs))
            xp = dict(a["inputs"])
            xp[f] = round(xp[f] * rng.uniform(0.3, 1.7), 6)
            res = redecide(art, [{"feature": f, "to": xp[f]}])
            rand_total += 1
            if res["result"] in ("approved", "rejected", "manual_review"):
                rand_auto += 1
                if res["result"] != dm.oracle_decision(xp, model, manifest):
                    rand_unsound += 1
    return {
        "n_applications": len(apps),
        "decision_distribution": dist,
        "artifacts_emitted": len(artifacts),
        "regulation_mapping_fully_covered": covered,
        "coverage_pct": round(100.0 * covered / max(1, len(artifacts)), 2),
        "overhead_p50_ms": round(float(np.percentile(overhead_ms, 50)), 2),
        "overhead_p95_ms": round(float(np.percentile(overhead_ms, 95)), 2),
        "witness_contests": inside, "witness_agree_approved": agree,
        "random_contests": rand_total, "random_auto": rand_auto,
        "random_unsound": rand_unsound,
    }


def main():
    out = {}
    out["personal_loan"] = run_product("personal_loan", generate(n=5000, seed=21),
                                       load_model(), PERSONAL_LOAN)
    print("loan done", flush=True)
    out["card_limit"] = run_product("card_limit", gen_card(2000),
                                    scorer_for(CARD_LIMIT), CARD_LIMIT)
    print("card done", flush=True)
    out["overdraft"] = run_product("overdraft", gen_od(2000),
                                   scorer_for(OVERDRAFT), OVERDRAFT)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
