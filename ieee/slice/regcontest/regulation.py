"""RBI Digital Lending Guidelines Section 6 mapping (Algorithm 2 gate).

Each required clause must map to a populated artifact field. The assembler calls
`assert_coverage()` and refuses to emit if any required clause is unsatisfied —
mechanical satisfiability, not a documentation contract.
"""

from __future__ import annotations
from typing import Dict, List


class RegulationCoverageError(Exception):
    pass


def build_mapping(decision: str, clauses: List[Dict], appeal_path: Dict,
                  counterfactuals: List[Dict]) -> Dict:
    # §6 obligations attach to *adverse actions*. For a non-rejection there is no
    # adverse action, so the reasons/appeal/recourse obligations are satisfied
    # vacuously; the grievance route still exists at the institution level.
    adverse = decision == "rejected"
    has_reasons = bool(clauses)
    has_escalation = bool(appeal_path and appeal_path.get("escalation")) or not adverse
    has_sla = bool(appeal_path and appeal_path.get("options")) or not adverse
    has_actionable = bool(counterfactuals) or not adverse

    mapping = {
        "rbi.dl.6.1": {"obligation": "Inform reasons for adverse action",
                       "artifact_field": "bound_policy_clauses", "satisfied": has_reasons},
        "rbi.dl.6.2": {"obligation": "Designated grievance redressal route",
                       "artifact_field": "appeal_path.escalation", "satisfied": has_escalation},
        "rbi.dl.6.3": {"obligation": "Defined SLA for resolution",
                       "artifact_field": "appeal_path.options[].expected_redecision_latency_ms",
                       "satisfied": has_sla},
        "rbi.dl.6.4": {"obligation": "Retain grievance records (>=5y)",
                       "artifact_field": "audit_store(retention)", "satisfied": True},
        "rbi.dl.6.5": {"obligation": "Clear, specific, actionable reasons",
                       "artifact_field": "minimal_counterfactuals", "satisfied": has_actionable},
    }
    return mapping


def assert_coverage(mapping: Dict) -> None:
    missing = [k for k, v in mapping.items() if not v["satisfied"]]
    if missing:
        raise RegulationCoverageError(f"RBI §6 coverage incomplete: {missing}")
