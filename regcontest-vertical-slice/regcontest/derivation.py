"""Causal derivation tree builder + input-completeness check (Algorithm 5).

The completeness property — every model/policy feature appears as a leaf — is the
structural precondition the soundness theorem rests on. The assembler refuses to
emit an artifact if completeness fails.
"""

from __future__ import annotations
from typing import Dict, List, Set

from .config import FEATURES
from .manifests import Manifest, PERSONAL_LOAN


def build(x: Dict, clauses: List[Dict], score: float, contribs: List[Dict],
          manifest: Manifest = None) -> Dict:
    """Return a typed derivation tree (decision -> {policy_check, model_score} -> features)."""
    m = manifest or PERSONAL_LOAN
    policy_nodes = []
    for c in clauses:
        inputs = m.metric_inputs.get(c.get("metric_id"), m.features)
        policy_nodes.append({
            "type": "policy_check",
            "clause_id": c["clause_id"],
            "outcome": c["outcome"],
            "children": [{"type": "feature", "feature": f, "value": x[f]} for f in inputs],
        })
    model_node = {
        "type": "model_score",
        "score": round(score, 6),
        # Every feature the model consumed must appear as a leaf (completeness).
        "children": [{"type": "feature", "feature": f, "value": x[f]} for f in m.features],
        "top_contributions": contribs,
    }
    return {"type": "decision", "children": policy_nodes + [model_node]}


def _leaves(node: Dict) -> Set[str]:
    out: Set[str] = set()
    if node.get("type") == "feature":
        out.add(node["feature"])
    for ch in node.get("children", []):
        out |= _leaves(ch)
    return out


def is_input_complete(tree: Dict, required: Set[str] = None) -> bool:
    required = required or set(FEATURES)
    return required.issubset(_leaves(tree))
