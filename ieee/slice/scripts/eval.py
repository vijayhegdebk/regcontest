"""Evaluation harness — produces REAL results for the Phase-1/2 reports.

Runs:
  E1   artifact-generation overhead (model-only vs full pipeline)
  E1b  per-stage latency breakdown (claims audit item #4)
  E2   re-decision latency vs full-pipeline re-run (speed-up factor)
  E3   inside-region soundness vs the full-pipeline oracle
  E4   escalation completeness — in BOTH runtime modes, so the Phase-2 region
       enlargement is measured, not asserted (witness vs certificates)
  E5   RBI Section 6 coverage over emitted artifacts

Prints a summary and writes results to eval_results.json. No numbers are
hard-coded; everything below is measured at run time.
"""

from __future__ import annotations
import json, os, sys, time, random
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest import assembler, certificates, counterfactual, derivation, evidence, regulation
from regcontest import decision as dm
from regcontest.manifests import PERSONAL_LOAN
from regcontest.model import load_model
from regcontest.policy import evaluate as policy_evaluate
from regcontest.redecision import redecide
from regcontest.signing import SIGNER
from regcontest.synthetic import generate
from regcontest.config import F_MU, MONOTONE_DIRECTIONS

MODEL = load_model()
random.seed(7)


def pctl(xs, p):
    return float(np.percentile(np.array(xs, dtype=float), p))


def _ms(t0):
    return (time.perf_counter() - t0) * 1000


def main():
    out = {"model": getattr(MODEL, "kind", "unknown")}

    # ---- E1: overhead -------------------------------------------------------
    apps = generate(n=400, seed=11)
    model_only_ms, full_ms = [], []
    artifacts = []
    dist = {"approved": 0, "rejected": 0, "manual_review": 0, "refused": 0}
    for a in apps:
        x = dm.derive_features(a)
        t0 = time.perf_counter(); MODEL.predict(x); model_only_ms.append((time.perf_counter() - t0) * 1000)
        t0 = time.perf_counter()
        ctx = dm.decide(a, MODEL)
        try:
            art = assembler.generate_artifact(ctx, MODEL)
            full_ms.append((time.perf_counter() - t0) * 1000)
            artifacts.append(art)
            dist[art.decision] += 1
        except Exception:
            dist["refused"] += 1
    out["decision_distribution"] = dist
    out["E1_overhead"] = {
        "n": len(full_ms),
        "model_only_p50_ms": round(pctl(model_only_ms, 50), 3),
        "model_only_p95_ms": round(pctl(model_only_ms, 95), 3),
        "full_p50_ms": round(pctl(full_ms, 50), 3),
        "full_p95_ms": round(pctl(full_ms, 95), 3),
        "overhead_p50_ms": round(pctl(full_ms, 50) - pctl(model_only_ms, 50), 3),
        "overhead_p95_ms": round(pctl(full_ms, 95) - pctl(model_only_ms, 95), 3),
        "target_overhead_p95_ms": 100,
    }

    # ---- E1b: per-stage latency breakdown -----------------------------------
    stages = {"derive_features": [], "policy": [], "model_score": [],
              "derivation_tree": [], "counterfactuals": [], "certificates": [],
              "evidence+regulation": [], "sign": []}
    for a in apps[:120]:
        t = time.perf_counter(); x = dm.derive_features(a); stages["derive_features"].append(_ms(t))
        t = time.perf_counter(); clauses = policy_evaluate(x); stages["policy"].append(_ms(t))
        t = time.perf_counter(); score = MODEL.predict(x); contribs = MODEL.contributions(x); stages["model_score"].append(_ms(t))
        t = time.perf_counter(); tree = derivation.build(x, clauses, score, contribs); stages["derivation_tree"].append(_ms(t))
        decision, _, _, _ = dm.decide_from_features(x, MODEL)
        cfs = []
        if decision == "rejected":
            t = time.perf_counter(); cfs = counterfactual.generate(x, MODEL); stages["counterfactuals"].append(_ms(t))
            t = time.perf_counter(); certificates.generate(x, score, MODEL, cfs); stages["certificates"].append(_ms(t))
        t = time.perf_counter()
        appeal = evidence.compose(cfs) if decision == "rejected" else None
        regulation.build_mapping(decision, clauses, appeal, cfs)
        stages["evidence+regulation"].append(_ms(t))
        t = time.perf_counter(); SIGNER.sign({"probe": x}); stages["sign"].append(_ms(t))
    out["E1b_per_stage_ms"] = {
        k: {"n": len(v), "p50": round(pctl(v, 50), 3), "p95": round(pctl(v, 95), 3)}
        for k, v in stages.items() if v
    }

    # ---- E5: RBI Section 6 coverage ----------------------------------------
    required = ["rbi.dl.6.1", "rbi.dl.6.2", "rbi.dl.6.3", "rbi.dl.6.4", "rbi.dl.6.5"]
    covered = 0
    for art in artifacts:
        m = art.regulation_mapping
        if all(m[k]["satisfied"] for k in required):
            covered += 1
    out["E5_rbi6_coverage"] = {
        "artifacts": len(artifacts),
        "fully_covered": covered,
        "coverage_pct": round(100.0 * covered / max(1, len(artifacts)), 2),
        "target_pct": 100,
    }

    # ---- E2 / E3 / E4: soundness, escalation, speed-up ----------------------
    rejected = [a for a in artifacts if a.decision == "rejected"]
    inside_n = inside_agree = 0
    redecide_ms, rerun_ms = [], []
    # E4 in both modes: the Phase-2 region enlargement, measured.
    e4 = {m: {"auto": 0, "unsound": 0, "total": 0} for m in ("witness", "certificates")}
    for art in rejected:
        a = art.model_dump()
        # E3: inside-region contestation that dominates a counterfactual witness
        for cf in a["minimal_counterfactuals"]:
            changes = [{"feature": ch["feature"], "to": ch["to"]} for ch in cf["changes"]]
            t0 = time.perf_counter(); res = redecide(art, changes); redecide_ms.append(_ms(t0))
            x_prime = dict(a["inputs"])
            for ch in changes: x_prime[ch["feature"]] = ch["to"]
            # E2 baseline: what re-deciding by re-running the full pipeline costs
            t0 = time.perf_counter(); oracle = dm.oracle_decision(x_prime, MODEL); rerun_ms.append(_ms(t0))
            inside_n += 1
            if res["result"] == oracle == "approved":
                inside_agree += 1
        # E4: random contestations — any auto-decision must match the oracle
        for _ in range(3):
            # sorted(): iterating a set of strings is order-nondeterministic
            # across processes (PYTHONHASHSEED), which made this harness's
            # single-run E4 figures wobble by ~2 points between runs.
            f = random.choice(sorted(F_MU)); base = a["inputs"][f]
            changes = [{"feature": f, "to": round(base * random.uniform(0.3, 1.7), 2)}]
            x_prime = dict(a["inputs"]); x_prime[f] = changes[0]["to"]
            oracle = dm.oracle_decision(x_prime, MODEL)
            for mode in e4:
                res = redecide(art, changes, mode=mode)
                e4[mode]["total"] += 1
                if res["result"] in ("approved", "rejected", "manual_review"):
                    e4[mode]["auto"] += 1
                    if oracle != res["result"]:
                        e4[mode]["unsound"] += 1
    out["E3_inside_region_soundness"] = {
        "contestations": inside_n,
        "agree_with_oracle": inside_agree,
        "agreement_pct": round(100.0 * inside_agree / max(1, inside_n), 2),
        "target_pct": 100,
    }
    out["E4_escalation_completeness"] = {
        mode: {
            "random_contestations": v["total"],
            "auto_decided": v["auto"],
            "escalated": v["total"] - v["auto"],
            "escalation_rate_pct": round(100.0 * (v["total"] - v["auto"]) / max(1, v["total"]), 2),
            "unsound_auto_decisions": v["unsound"],
            "target_unsound": 0,
        } for mode, v in e4.items()
    }
    out["E4_region_enlargement"] = {
        "escalation_rate_witness_pct": out["E4_escalation_completeness"]["witness"]["escalation_rate_pct"],
        "escalation_rate_certificates_pct": out["E4_escalation_completeness"]["certificates"]["escalation_rate_pct"],
        "escalation_reduction_pts": round(
            out["E4_escalation_completeness"]["witness"]["escalation_rate_pct"]
            - out["E4_escalation_completeness"]["certificates"]["escalation_rate_pct"], 2),
    }
    out["E2_redecision_vs_rerun"] = {
        "n": len(redecide_ms),
        "redecision_p50_ms": round(pctl(redecide_ms, 50), 4) if redecide_ms else None,
        "redecision_p95_ms": round(pctl(redecide_ms, 95), 4) if redecide_ms else None,
        "full_rerun_p50_ms": round(pctl(rerun_ms, 50), 4) if rerun_ms else None,
        "full_rerun_p95_ms": round(pctl(rerun_ms, 95), 4) if rerun_ms else None,
        "speedup_p50_x": round(pctl(rerun_ms, 50) / pctl(redecide_ms, 50), 1) if redecide_ms else None,
        "model_invoked": False,
    }
    out["redecision_latency"] = {  # kept for continuity with the Phase-1 report
        "n": len(redecide_ms),
        "p50_ms": round(pctl(redecide_ms, 50), 4) if redecide_ms else None,
        "p95_ms": round(pctl(redecide_ms, 95), 4) if redecide_ms else None,
        "model_invoked": False,
    }

    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "eval_results.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))
    print("\nSaved ->", path)


if __name__ == "__main__":
    main()
