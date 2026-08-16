"""Pydantic v2 models for the contestability artifact (schema v0.1, slice subset)."""

from __future__ import annotations
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class Application(BaseModel):
    monthly_income: float = Field(gt=0)
    existing_emi_monthly: float = Field(ge=0)
    requested_emi: float = Field(ge=0)
    cibil_score: float = Field(ge=300, le=900)
    employment_tenure_months: float = Field(ge=0)
    subject_ref: Optional[str] = None


class Change(BaseModel):
    feature: str
    from_: float = Field(alias="from")
    to: float
    model_config = {"populate_by_name": True}


class Counterfactual(BaseModel):
    cf_id: str
    description: str
    changes: List[Dict[str, Any]]
    predicted_outcome: str
    actionability: str
    temporal_validity: str
    confidence: float


class Clause(BaseModel):
    clause_id: str
    title: str
    regulation_ref: str
    regulation_human: str
    predicate: str
    actual_value: float
    threshold: float
    outcome: str
    weight: str
    # v0.2: lets the runtime re-evaluate any manifest metric analytically.
    metric_id: Optional[str] = None
    op: Optional[str] = None


class AppealOption(BaseModel):
    option_id: str
    evidence_type: str
    description: str
    would_satisfy: List[str]
    expected_redecision_latency_ms: int


class AppealPath(BaseModel):
    options: List[AppealOption]
    escalation: str
    escalation_sla_hours: int


class Artifact(BaseModel):
    artifact_version: str
    decision_id: str
    use_case_id: str
    issued_at: str
    decision: str
    manifest_version: str
    policy_bundle_version: str
    model_version: str
    subject_ref: str
    inputs: Dict[str, float]
    monotone_features: Dict[str, int]          # F_mu and directions (for the runtime)
    bound_policy_clauses: List[Clause]
    minimal_counterfactuals: List[Counterfactual]
    appeal_path: Optional[AppealPath]
    causal_derivation: Dict[str, Any]
    regulation_mapping: Dict[str, Any]
    # v0.2 (Phase-2) fields — all optional so v0.1 artifacts stay readable.
    score_certificates: Optional[List[Dict[str, Any]]] = None   # region enlargement
    decision_cutoffs: Optional[Dict[str, float]] = None         # bands the bounds test against
    agent_trace: Optional[List[Dict[str, Any]]] = None          # multi-agent provenance
    merkle_root: Optional[str] = None                           # selective disclosure
    merkle_root_signature: Optional[str] = None
    # v2.0 — Pedersen commitments to each certificate coordinate, so dominance
    # can be proved in zero knowledge WITHOUT disclosing the certificate point.
    # Certificate points are applicant-derived, so publishing them (as the v0.2
    # ZK path had to) leaked the applicant's position at decision time. This
    # field is what a third-party verifier receives instead, via selective
    # disclosure; `score_certificates` stays in the artifact for the ordinary
    # re-decision runtime and is simply never disclosed on the ZK path.
    #   [{cert_id, score, commitments: {feature: "<decimal group element>"}}]
    certificate_commitments: Optional[List[Dict[str, Any]]] = None
    signature: Optional[str] = None

    def signing_payload(self) -> dict:
        """Everything except the signature, for canonical signing/verification."""
        d = self.model_dump()
        d.pop("signature", None)
        return d
