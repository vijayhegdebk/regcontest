"""A5 — characterise the HELOC rows dropped for special codes inside F_mu.

The loader drops rows with -7/-8/-9 in a selected monotone feature. This
script quantifies who gets dropped: label base rates, which features trigger
the drop, and how the dropped population's approvable share compares —
the fairness disclosure the paper's Threats section cites.
"""

import csv
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from regcontest.datasets import _HELOC_DIRS  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "..", "data", "heloc.csv")
OUT = os.path.join(HERE, "..", "..", "experiments", "heloc_drops.json")

with open(PATH) as fh:
    rows = list(csv.reader(fh))
header, body = rows[0], rows[1:]
feats = header[:-1]
fidx = {f: i for i, f in enumerate(feats)}
mu_idx = {f: fidx[f] for f in _HELOC_DIRS}

kept_y, dropped_y = [], []
trigger = Counter()
all_neg9 = 0
for r in body:
    vals = [float(v) for v in r[:-1]]
    y = 0 if r[-1].strip() == "1" else 1          # approvable = not Bad
    if all(v == -9 for v in vals):
        all_neg9 += 1
        dropped_y.append(y)
        trigger["all_-9_no_record"] += 1
        continue
    bad = [f for f, i in mu_idx.items() if vals[i] < 0]
    if bad:
        dropped_y.append(y)
        for f in bad:
            trigger[f] += 1
    else:
        kept_y.append(y)

out = {
    "total_rows": len(body),
    "kept": len(kept_y),
    "dropped": len(dropped_y),
    "dropped_pct": round(100.0 * len(dropped_y) / len(body), 2),
    "approvable_rate_kept_pct": round(100.0 * sum(kept_y) / len(kept_y), 2),
    "approvable_rate_dropped_pct": round(100.0 * sum(dropped_y) / len(dropped_y), 2),
    "all_neg9_no_bureau_record": all_neg9,
    "drop_triggers": dict(trigger.most_common()),
    "note": "Dropped rows are thin-file/special-code applicants; the paper "
            "discloses that the monotone region never serves them and box "
            "certificates do not change this (they are dropped before "
            "training). Serving this population is future work, not claimed.",
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=2)
print(json.dumps(out, indent=2))
