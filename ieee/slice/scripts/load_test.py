"""B3-i — concurrent load test against the FastAPI service (single host).

Thread-pool client (not Locust: dependency-light and honest about what it is)
driving a mixed workload — 70% POST /v1/decide, 30% POST /v1/contest on a
previously returned decision — at fixed concurrency levels. Reports achieved
throughput and latency percentiles per level. This measures a SINGLE-HOST
saturation curve for the reference implementation, not production capacity;
the paper reports it as exactly that.

Usage: start the service first, e.g.
  ../.venv/Scripts/python.exe -m uvicorn regcontest.service:app --port 8077
then:
  ../.venv/Scripts/python.exe scripts/load_test.py --port 8077 --levels 25,100,500
"""

from __future__ import annotations
import argparse
import json
import os
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "experiments", "load_test.json")


def make_app(rng):
    income = round(rng.triangular(25000, 225000, 55000), -2)
    return {
        "monthly_income": float(income),
        "existing_emi_monthly": float(round(max(0, rng.gauss(0.22, 0.12)) * income, -2)),
        "requested_emi": float(round(rng.uniform(0.10, 0.35) * income, -2)),
        "cibil_score": float(int(min(900, max(300, rng.gauss(720, 60))))),
        "employment_tenure_months": float(int(max(0, rng.gauss(36, 24)))),
        "subject_ref": "load_cust",
    }


def run_level(base, conc, seconds):
    lat_decide, lat_contest, errors = [], [], [0]
    decision_ids = []
    ids_lock = threading.Lock()
    stop_at = time.perf_counter() + seconds

    def worker(wid):
        rng = random.Random(wid)
        s = requests.Session()
        while time.perf_counter() < stop_at:
            try:
                if decision_ids and rng.random() < 0.3:
                    with ids_lock:
                        did = rng.choice(decision_ids)
                    body = {"decision_id": did,
                            "proposed_changes": [{"feature": "existing_emi_monthly",
                                                  "to": rng.uniform(0, 20000)}]}
                    t0 = time.perf_counter()
                    r = s.post(f"{base}/v1/contest", json=body, timeout=30)
                    lat_contest.append((time.perf_counter() - t0) * 1000)
                    if r.status_code >= 500:
                        errors[0] += 1
                else:
                    t0 = time.perf_counter()
                    r = s.post(f"{base}/v1/decide", json=make_app(rng), timeout=30)
                    lat_decide.append((time.perf_counter() - t0) * 1000)
                    if r.status_code == 200:
                        did = r.json().get("artifact", {}).get("decision_id")
                        if did and len(decision_ids) < 5000:
                            with ids_lock:
                                decision_ids.append(did)
                    elif r.status_code >= 500:
                        errors[0] += 1
            except Exception:
                errors[0] += 1
        s.close()

    t_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=conc) as ex:
        list(ex.map(worker, range(conc)))
    wall = time.perf_counter() - t_start
    total = len(lat_decide) + len(lat_contest)

    def pct(xs, p):
        return round(float(np.percentile(xs, p)), 1) if xs else None
    return {
        "concurrency": conc, "duration_s": round(wall, 1),
        "requests": total, "errors": errors[0],
        "throughput_rps": round(total / wall, 1),
        "decide_p50_ms": pct(lat_decide, 50), "decide_p95_ms": pct(lat_decide, 95),
        "decide_p99_ms": pct(lat_decide, 99),
        "contest_p50_ms": pct(lat_contest, 50), "contest_p95_ms": pct(lat_contest, 95),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8077)
    ap.add_argument("--levels", default="25,100,500")
    ap.add_argument("--seconds", type=int, default=45)
    args = ap.parse_args()
    base = f"http://127.0.0.1:{args.port}"
    requests.get(base + "/", timeout=10).raise_for_status()
    results = {"setup": "uvicorn single host; thread-pool clients; "
                        "70/30 decide/contest mix", "levels": []}
    for conc in [int(x) for x in args.levels.split(",")]:
        print(f"level {conc}...", flush=True)
        results["levels"].append(run_level(base, conc, args.seconds))
        print(results["levels"][-1], flush=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(results, fh, indent=2)
    print("Saved ->", OUT)


if __name__ == "__main__":
    main()
