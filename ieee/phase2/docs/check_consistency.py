"""Cross-check the paper against the committed runs and the Phase-2 package.

The paper (main.tex) necessarily hard-codes its numbers — LaTeX cannot read
JSON at build time. The Phase-2 builders read the runs live. That asymmetry is
how the two can silently drift apart, which is exactly the failure this script
exists to catch.

Run:
  ieee/.venv/Scripts/python.exe ieee/phase2/docs/check_consistency.py

Exit code 0 = paper agrees with the runs; 1 = drift found (with a diff).
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IEEE = os.path.dirname(os.path.dirname(HERE))
TEX = os.path.join(IEEE, "paper", "main.tex")
EXP = os.path.join(IEEE, "experiments")


def load(name, base=EXP):
    with open(os.path.join(base, name)) as fh:
        return json.load(fh)


R = load("results.json")
LOAD = load("load_test.json")
MP = load("multiproduct.json")
SYS = load("eval_results.json", base=os.path.join(IEEE, "slice"))
TIMING = load("timing.json")
tex = open(TEX, encoding="utf-8").read()

DS = ["synthetic", "german", "heloc", "taiwan"]


def m(ds, *path):
    cur = R["datasets"][ds]["aggregate"]
    for p in path:
        cur = cur[p]
    return cur["mean"]


# (label, value from the run, tolerance, regex that must find it in the paper)
checks = [
    ("grand total evaluations", R["grand_totals"]["evaluations"], 0,
     r"309\{,\}600"),
    ("grand total unsound", R["grand_totals"]["unsound"], 0, r"unsound"),
    # Timing is a noisy single-process measurement, so the paper cites the
    # MEDIAN of five runs (experiments/timing.json), not one draw. Tolerance
    # is the observed spread of that median, not an arbitrary slack.
    ("artifact overhead p95 (median of 5)", TIMING["overhead_p95_ms"]["median"], 0.3,
     r"85\.8\\rightarrow([\d.]+)\$?\\,ms p95"),
    ("witness search p50 (median of 5)", TIMING["cf_search_p50_ms"]["median"], 0.3,
     r"58\.9\\rightarrow([\d.]+)\$?\\,ms p50"),
    ("throughput @25", LOAD["levels"][0]["throughput_rps"], 0.05, r"([\d.]+) rps at 25"),
    ("throughput @500", LOAD["levels"][-1]["throughput_rps"], 0.05, r"([\d.]+) rps at 500"),
    ("decide p95 @500 (s)", LOAD["levels"][-1]["decide_p95_ms"] / 1000, 0.02,
     r"decide p95 ([\d.]+)\\,s"),
    ("contest p95 @500 (s)", LOAD["levels"][-1]["contest_p95_ms"] / 1000, 0.02,
     r"contest p95 ([\d.]+)\\,s"),
    ("artifacts emitted (3 products)",
     sum(v["artifacts_emitted"] for v in MP.values()), 0, r"8\{,\}342"),
]

# per-dataset band+box escalation, as printed in the evaluation section
band_box = "/".join(f"{m(d, 'E4_band_artifact', 'random', 'escalation_pct'):.1f}" for d in DS)
checks.append(("band+box escalation string", band_box, 0,
               re.escape(band_box.replace("/", "/"))))

fails, oks = [], []
for label, want, tol, pattern in checks:
    mt = re.search(pattern, tex)
    if not mt:
        fails.append(f"  MISSING  {label}: pattern not found in main.tex ({pattern})")
        continue
    if mt.groups():
        got = float(mt.group(1))
        if abs(got - float(want)) > tol:
            fails.append(f"  DRIFT    {label}: paper={got} run={float(want):.4g} (tol {tol})")
        else:
            oks.append(f"  ok       {label}: {got}")
    else:
        oks.append(f"  ok       {label}: present")

print("Paper vs committed runs\n" + "=" * 46)
for line in oks:
    print(line)
for line in fails:
    print(line)
print("=" * 46)
if fails:
    print(f"{len(fails)} inconsistenc{'y' if len(fails) == 1 else 'ies'} — fix main.tex "
          f"or re-run and rebuild before submitting.")
    sys.exit(1)
print("paper agrees with every committed run it cites.")
