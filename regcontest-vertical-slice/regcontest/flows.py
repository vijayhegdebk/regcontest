"""Multi-agent decision flow (Phase-2, ESA item 3 — scoped honestly).

The decision is produced by a *pipeline of typed agents*, each with a declared
role, consumed inputs and produced outputs; the artifact records the trace.
This demonstrates the abstraction agentic decisioning needs — per-step
provenance that the contestability artifact can span — WITHOUT claiming
autonomous agents: each step here is deterministic, and the flow's outcome is
bit-identical to the single-call pipeline (asserted in tests).

Trace completeness (the multi-agent analogue of derivation completeness):
every feature the decision depends on must be consumed by some agent.
"""

from __future__ import annotations
import time
from typing import Dict, List

from .manifests import Manifest, PERSONAL_LOAN
from .policy import evaluate, hard_violated


def _step(trace: List[Dict], agent_id: str, role: str, consumed: List[str],
          produced: List[str], t0: float) -> None:
    trace.append({
        "agent_id": agent_id,
        "role": role,
        "consumed": consumed,
        "produced": produced,
        "duration_ms": round((time.perf_counter() - t0) * 1000, 3),
    })


def run_flow(app: Dict, model, manifest: Manifest = None) -> Dict:
    """Run the decision as an agent pipeline. Returns the same context shape as
    decision.decide(), plus `agent_trace`."""
    m = manifest or PERSONAL_LOAN
    trace: List[Dict] = []

    t0 = time.perf_counter()
    x = m.derive(app)
    _step(trace, "agent_intake", "application intake & feature derivation",
          consumed=list(m.features), produced=sorted(set(x) - set(m.features)), t0=t0)

    t0 = time.perf_counter()
    clauses = evaluate(x, m)
    _step(trace, "agent_policy", "policy evaluation (hard monotone clauses)",
          consumed=sorted({f for c in clauses
                           for f in m.metric_inputs.get(c.get("metric_id"), m.features)}),
          produced=[c["clause_id"] for c in clauses], t0=t0)

    t0 = time.perf_counter()
    score = model.predict(x)
    contribs = model.contributions(x)
    _step(trace, "agent_scoring", "monotone model scoring",
          consumed=list(m.features), produced=["score", "contributions"], t0=t0)

    t0 = time.perf_counter()
    if hard_violated(clauses):
        decision = "rejected"
    elif score >= m.approve_cutoff:
        decision = "approved"
    elif score >= m.review_cutoff:
        decision = "manual_review"
    else:
        decision = "rejected"
    _step(trace, "agent_adjudication", "decision rule g (policy gate + cutoffs)",
          consumed=["score"] + [c["clause_id"] for c in clauses],
          produced=["decision"], t0=t0)

    return {"decision": decision, "x": x, "clauses": clauses, "score": score,
            "contribs": contribs, "manifest": m, "agent_trace": trace}


def trace_is_complete(trace: List[Dict], manifest: Manifest = None) -> bool:
    """Every manifest feature must be consumed by at least one agent."""
    m = manifest or PERSONAL_LOAN
    consumed = {f for step in trace for f in step["consumed"]}
    return set(m.features).issubset(consumed)
