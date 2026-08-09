"""Decision generation (Algorithm 1) — the full pipeline `Pi = (P, M, g)`.

`decide()` is also the **oracle** used by the evaluation: it is the only path
that invokes the model. The re-decisioning runtime must agree with this oracle
inside the re-decidable region and never contradict it elsewhere.

Phase-2: the pipeline is manifest-driven; omitting the manifest keeps the
Phase-1 personal-loan behaviour exactly.
"""

from __future__ import annotations
from typing import Dict, Tuple, List

from .features import derive_features  # noqa: F401 — re-exported for eval/demo
from .manifests import Manifest, PERSONAL_LOAN
from .policy import evaluate, hard_violated


def decide_from_features(x: Dict, model, manifest: Manifest = None
                         ) -> Tuple[str, List[Dict], float, List[Dict]]:
    m = manifest or PERSONAL_LOAN
    clauses = evaluate(x, m)
    score = model.predict(x)
    contribs = model.contributions(x)
    if hard_violated(clauses):
        decision = "rejected"
    elif score >= m.approve_cutoff:
        decision = "approved"
    elif score >= m.review_cutoff:
        decision = "manual_review"
    else:
        decision = "rejected"
    return decision, clauses, score, contribs


def decide(app: Dict, model, manifest: Manifest = None) -> Dict:
    """Run the full pipeline on a raw application. Returns the decision context."""
    m = manifest or PERSONAL_LOAN
    x = m.derive(app)
    decision, clauses, score, contribs = decide_from_features(x, model, m)
    return {
        "decision": decision,
        "x": x,
        "clauses": clauses,
        "score": score,
        "contribs": contribs,
        "manifest": m,
    }


def oracle_decision(x: Dict, model, manifest: Manifest = None) -> str:
    """Ground-truth decision (re-invokes the model). Used only in evaluation."""
    decision, _, _, _ = decide_from_features(x, model, manifest)
    return decision
