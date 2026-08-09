"""Appeal-path composition (Algorithm 4): evidence -> counterfactual -> SLA.

Phase-2: the evidence catalog comes from the use-case manifest.
"""

from __future__ import annotations
from typing import Dict, List

from .config import ESCALATION_SLA_HOURS
from .manifests import Manifest, PERSONAL_LOAN


def compose(cfs: List[Dict], manifest: Manifest = None) -> Dict:
    m = manifest or PERSONAL_LOAN
    options = []
    cf_features = {cf["cf_id"]: {ch["feature"] for ch in cf["changes"]} for cf in cfs}
    for ev in m.evidence_catalog:
        satisfied = [cf_id for cf_id, feats in cf_features.items() if feats <= ev["affects"]]
        if satisfied:
            options.append({
                "option_id": f"ap_{ev['type']}",
                "evidence_type": ev["type"],
                "description": ev["description"],
                "would_satisfy": satisfied,
                "expected_redecision_latency_ms": ev["expected_redecision_latency_ms"],
            })
    return {
        "options": options,
        "escalation": "manual_review_after_2_failures",
        "escalation_sla_hours": ESCALATION_SLA_HOURS,
    }
