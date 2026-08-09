"""Policy-relevance drift detector (Phase-2, ESA item 2).

Operationalises Toni et al. 2025 ("Time Can Invalidate Algorithmic Recourse"):
an artifact's counterfactuals, appeal path and score certificates are promises
made against a *specific* policy bundle and model version at a specific time.
This module checks whether those promises still hold *now*, and grades the
artifact:

    valid     — every binding still holds; re-decisioning may proceed.
    degraded  — some counterfactuals expired (temporal validity); the rest hold.
    stale     — the policy bundle, thresholds, model or manifest changed;
                model-free re-decisioning is no longer sound -> escalate.

The re-decisioning runtime consults this before auto-deciding when given the
current deployment context (see redecision.redecide's `current` argument).
"""

from __future__ import annotations
import datetime as _dt
import re
from typing import Dict, List, Optional

from .manifests import Manifest, REGISTRY

BLOCKING = ("unknown_manifest", "policy_bundle_drift", "clause_threshold_drift",
            "clause_removed", "model_drift")


def _parse_validity(s: str) -> Optional[_dt.timedelta]:
    m = re.fullmatch(r"(\d+)([dhm])", (s or "").strip())
    if not m:
        return None
    n, unit = int(m.group(1)), m.group(2)
    return _dt.timedelta(**{{"d": "days", "h": "hours", "m": "minutes"}[unit]: n})


def check(artifact, current_manifest: Manifest = None, current_model_kind: str = None,
          now: _dt.datetime = None) -> Dict:
    """Drift report for one artifact against the current deployment context."""
    a = artifact if isinstance(artifact, dict) else artifact.model_dump()
    now = now or _dt.datetime.now(_dt.timezone.utc)
    findings: List[Dict] = []

    manifest = current_manifest or REGISTRY.get(a["manifest_version"])
    if manifest is None:
        findings.append({"kind": "unknown_manifest",
                         "detail": f"manifest '{a['manifest_version']}' not in registry"})
    else:
        if a["policy_bundle_version"] != manifest.policy_bundle_version:
            findings.append({"kind": "policy_bundle_drift",
                             "detail": f"artifact bound to {a['policy_bundle_version']}, "
                                       f"current is {manifest.policy_bundle_version}"})
        current_clauses = {hc.clause_id: hc for hc in manifest.hard_clauses}
        for c in a["bound_policy_clauses"]:
            hc = current_clauses.get(c["clause_id"])
            if hc is None:
                findings.append({"kind": "clause_removed", "clause_id": c["clause_id"],
                                 "detail": "bound clause no longer in the policy bundle"})
            elif abs(hc.threshold - c["threshold"]) > 1e-12:
                findings.append({"kind": "clause_threshold_drift", "clause_id": c["clause_id"],
                                 "detail": f"threshold {c['threshold']} -> {hc.threshold}; "
                                           f"counterfactuals and certificates are stale"})

    if current_model_kind and a["model_version"] != current_model_kind:
        findings.append({"kind": "model_drift",
                         "detail": f"artifact scored by {a['model_version']}, "
                                   f"current model is {current_model_kind}; "
                                   f"score certificates no longer bound the current model"})

    issued = _dt.datetime.fromisoformat(a["issued_at"])
    for cf in a.get("minimal_counterfactuals") or []:
        horizon = _parse_validity(cf.get("temporal_validity"))
        if horizon and now > issued + horizon:
            findings.append({"kind": "counterfactual_expired", "cf_id": cf["cf_id"],
                             "detail": f"validity {cf['temporal_validity']} elapsed "
                                       f"since {a['issued_at']}"})

    if any(f["kind"] in BLOCKING for f in findings):
        status = "stale"
    elif findings:
        status = "degraded"
    else:
        status = "valid"
    return {"status": status, "checked_at": now.isoformat(timespec="seconds"),
            "findings": findings}
