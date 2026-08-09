"""Policy engine (Algorithm 1). In production this is OPA/Rego; here it is a
declarative bundle driven by the use-case manifest (Phase-2 generalisation;
the personal-loan FOIR cap is the default, exactly as in Phase-1).

Every hard clause is a *monotone threshold predicate* over a derived metric
(assumption A2), which is what lets the re-decisioning runtime re-evaluate it
analytically without the model.
"""

from __future__ import annotations
from typing import Dict, List

from .features import foir
from .manifests import Manifest, PERSONAL_LOAN


def evaluate(x: Dict, manifest: Manifest = None) -> List[Dict]:
    """Return the bound policy clauses for this decision."""
    m = manifest or PERSONAL_LOAN
    clauses = []
    for hc in m.hard_clauses:
        val = m.metrics[hc.metric_id](x)
        sym = "<=" if hc.op == "le" else ">="
        ok = val <= hc.threshold if hc.op == "le" else val >= hc.threshold
        clauses.append({
            "clause_id": hc.clause_id,
            "title": hc.title,
            "regulation_ref": hc.regulation_ref,
            "regulation_human": hc.regulation_human,
            "predicate": f"{hc.metric_id} {sym} {hc.threshold}",
            "metric_id": hc.metric_id,
            "op": hc.op,
            "actual_value": val,
            "threshold": hc.threshold,
            "outcome": "satisfied" if ok else "violated",
            "weight": "hard_constraint",
        })
    return clauses


def hard_violated(clauses: List[Dict]) -> bool:
    return any(c["weight"] == "hard_constraint" and c["outcome"] == "violated" for c in clauses)


def reeval_hard_clauses(clauses: List[Dict], x: Dict, manifest: Manifest = None) -> List[Dict]:
    """Re-evaluate hard monotone clauses on contested inputs — no model needed."""
    m = manifest or PERSONAL_LOAN
    out = []
    for c in clauses:
        metric_id = c.get("metric_id")
        if metric_id in m.metrics:
            val = m.metrics[metric_id](x)
        elif c["clause_id"] == "internal.credit.4.2.1":  # pre-0.2 artifacts
            val = foir(x)
        else:
            out.append(dict(c))
            continue
        c2 = dict(c)
        c2["actual_value"] = val
        ok = val <= c["threshold"] if c.get("op", "le") == "le" else val >= c["threshold"]
        c2["outcome"] = "satisfied" if ok else "violated"
        out.append(c2)
    return out
