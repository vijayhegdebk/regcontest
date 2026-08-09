"""Use-case manifests (Phase-2) — the platform abstraction.

Phase-1 inlined the personal-loan manifest in config.py. Phase-2 makes the
manifest a first-class object so a second use case (card-limit change) runs
through the *same* pipeline, proving the abstraction claimed in the plan:
"one use case end-to-end; a second manifest to prove the platform".

A manifest declares everything the pipeline needs and nothing model-specific:
features, monotone directions, derived monotone metrics, hard threshold
clauses, decision cutoffs, actionable features and the evidence catalog.
The re-decisioning runtime resolves the manifest from the artifact's
`manifest_version` via REGISTRY — the artifact stays self-contained; the
runtime only needs the (bank-side) manifest registry.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Dict, List

from . import config
from .features import derive_features, foir


@dataclass(frozen=True)
class HardClause:
    clause_id: str
    title: str
    regulation_ref: str
    regulation_human: str
    metric_id: str          # key into Manifest.metrics — a derived monotone metric
    threshold: float
    op: str                 # "le" (metric <= threshold) or "ge" (metric >= threshold)


@dataclass(frozen=True)
class Manifest:
    use_case_id: str
    manifest_version: str
    policy_bundle_version: str
    features: List[str]
    monotone_directions: Dict[str, int]
    actionable_features: List[str]
    metrics: Dict[str, Callable[[Dict], float]]
    hard_clauses: List[HardClause]
    approve_cutoff: float
    review_cutoff: float
    evidence_catalog: List[Dict]
    scorer_params: Dict
    derive: Callable[[Dict], Dict]
    feature_labels: Dict[str, str] = field(default_factory=dict)
    # Which raw features each derived metric consumes (drives the derivation
    # tree's policy_check leaves and hence the completeness property).
    metric_inputs: Dict[str, List[str]] = field(default_factory=dict)

    @property
    def f_mu(self) -> set:
        return set(self.monotone_directions)


# --------------------------------------------------------------------------
# Use case 1 — Indian retail personal loan (the Phase-1 vertical, unchanged).
# --------------------------------------------------------------------------

PERSONAL_LOAN = Manifest(
    use_case_id=config.USE_CASE_ID,
    manifest_version=config.MANIFEST_VERSION,
    policy_bundle_version=config.POLICY_BUNDLE_VERSION,
    features=list(config.FEATURES),
    monotone_directions=dict(config.MONOTONE_DIRECTIONS),
    actionable_features=list(config.ACTIONABLE_FEATURES),
    metrics={"foir": foir},
    hard_clauses=[HardClause(
        clause_id="internal.credit.4.2.1",
        title="Maximum FOIR for unsecured retail lending",
        regulation_ref="rbi.md.lending.unsecured.foir_cap",
        regulation_human="RBI Master Direction on Lending — FOIR Cap",
        metric_id="foir",
        threshold=config.FOIR_CAP,
        op="le",
    )],
    approve_cutoff=config.APPROVE_CUTOFF,
    review_cutoff=config.REVIEW_CUTOFF,
    evidence_catalog=[
        {"type": "emi_closure_letter", "affects": {"existing_emi_monthly"},
         "description": "Proof of closure/restructuring of an existing loan",
         "expected_redecision_latency_ms": 600},
        {"type": "salary_slip", "affects": {"monthly_income"},
         "description": "Latest 3 salary slips / Form 16 evidencing higher income",
         "expected_redecision_latency_ms": 800},
        {"type": "reduced_amount_request", "affects": {"requested_emi"},
         "description": "Re-apply for a smaller loan amount / longer tenure",
         "expected_redecision_latency_ms": 400},
    ],
    scorer_params=None,  # personal loan uses model.load_model() (XGBoost preferred)
    derive=derive_features,
    feature_labels={
        "existing_emi_monthly": "existing monthly EMI",
        "monthly_income": "documented monthly income",
        "requested_emi": "requested EMI",
    },
    metric_inputs={"foir": ["existing_emi_monthly", "requested_emi", "monthly_income"]},
)


# --------------------------------------------------------------------------
# Use case 2 — card-limit change (Phase-2: proves the platform abstraction).
# Grievance mapping reuses the §6 obligation structure; the card-specific
# anchor is the RBI Credit Card Master Direction's board-approved limit policy.
# --------------------------------------------------------------------------

def derive_card_features(app: Dict) -> Dict:
    income = float(app["monthly_income"])
    if income <= 0:
        raise ValueError("monthly_income must be positive")
    x = {
        "monthly_income": income,
        "requested_limit": float(app["requested_limit"]),
        "utilization_pct": float(app["utilization_pct"]),
        "cibil_score": float(app["cibil_score"]),
        "account_age_months": float(app["account_age_months"]),
    }
    x["limit_multiple"] = round(x["requested_limit"] / income, 6)
    return x


def limit_multiple(x: Dict) -> float:
    return round(x["requested_limit"] / x["monthly_income"], 6)


CARD_LIMIT = Manifest(
    use_case_id="card_limit_change_v1",
    manifest_version="uc-card-limit-v1",
    policy_bundle_version="pol-rbi-cards-v1",
    features=["monthly_income", "requested_limit", "utilization_pct",
              "cibil_score", "account_age_months"],
    monotone_directions={
        "monthly_income": +1,
        "requested_limit": -1,
        "utilization_pct": -1,
        "cibil_score": +1,
        "account_age_months": +1,
    },
    actionable_features=["utilization_pct", "requested_limit", "monthly_income"],
    metrics={"limit_multiple": limit_multiple},
    hard_clauses=[HardClause(
        clause_id="internal.card.2.1.4",
        title="Maximum credit limit as multiple of monthly income",
        regulation_ref="rbi.md.cards.limit_policy",
        regulation_human="RBI Master Direction — Credit Card Issuance & Conduct (board-approved limit policy)",
        metric_id="limit_multiple",
        threshold=3.0,
        op="le",
    )],
    approve_cutoff=0.55,
    review_cutoff=0.45,
    evidence_catalog=[
        {"type": "balance_paydown_statement", "affects": {"utilization_pct"},
         "description": "Card statement showing the revolving balance paid down",
         "expected_redecision_latency_ms": 500},
        {"type": "salary_slip", "affects": {"monthly_income"},
         "description": "Latest 3 salary slips / Form 16 evidencing higher income",
         "expected_redecision_latency_ms": 800},
        {"type": "reduced_limit_request", "affects": {"requested_limit"},
         "description": "Request a smaller limit increase",
         "expected_redecision_latency_ms": 400},
    ],
    scorer_params={
        "kind": "monotone-logistic-card-v1",
        "features": ["monthly_income", "requested_limit", "utilization_pct",
                     "cibil_score", "account_age_months"],
        "directions": {"monthly_income": +1, "requested_limit": -1,
                       "utilization_pct": -1, "cibil_score": +1,
                       "account_age_months": +1},
        "center": {"monthly_income": 60000.0, "requested_limit": 150000.0,
                   "utilization_pct": 0.35, "cibil_score": 720.0,
                   "account_age_months": 24.0},
        "scale": {"monthly_income": 40000.0, "requested_limit": 100000.0,
                  "utilization_pct": 0.25, "cibil_score": 60.0,
                  "account_age_months": 18.0},
        "weight_mag": {"monthly_income": 1.0, "requested_limit": 0.7,
                       "utilization_pct": 1.1, "cibil_score": 1.5,
                       "account_age_months": 0.5},
    },
    derive=derive_card_features,
    feature_labels={
        "utilization_pct": "card utilization",
        "requested_limit": "requested credit limit",
        "monthly_income": "documented monthly income",
    },
    metric_inputs={"limit_multiple": ["requested_limit", "monthly_income"]},
)


# --------------------------------------------------------------------------
# Use case 3 — overdraft facility (IEEE track, C-2): third product through the
# identical pipeline; the RBI anchor is the board-approved overdraft policy.
# --------------------------------------------------------------------------

def derive_od_features(app: Dict) -> Dict:
    income = float(app["monthly_income"])
    if income <= 0:
        raise ValueError("monthly_income must be positive")
    x = {
        "monthly_income": income,
        "requested_od_limit": float(app["requested_od_limit"]),
        "avg_monthly_balance": float(app["avg_monthly_balance"]),
        "cibil_score": float(app["cibil_score"]),
        "account_age_months": float(app["account_age_months"]),
    }
    x["od_multiple"] = round(x["requested_od_limit"] / income, 6)
    return x


def od_multiple(x: Dict) -> float:
    return round(x["requested_od_limit"] / x["monthly_income"], 6)


OVERDRAFT = Manifest(
    use_case_id="overdraft_facility_v1",
    manifest_version="uc-overdraft-v1",
    policy_bundle_version="pol-rbi-od-v1",
    features=["monthly_income", "requested_od_limit", "avg_monthly_balance",
              "cibil_score", "account_age_months"],
    monotone_directions={
        "monthly_income": +1,
        "requested_od_limit": -1,
        "avg_monthly_balance": +1,
        "cibil_score": +1,
        "account_age_months": +1,
    },
    actionable_features=["requested_od_limit", "avg_monthly_balance", "monthly_income"],
    metrics={"od_multiple": od_multiple},
    hard_clauses=[HardClause(
        clause_id="internal.od.3.1.2",
        title="Maximum overdraft limit as multiple of monthly income",
        regulation_ref="rbi.md.od.limit_policy",
        regulation_human="RBI norms — board-approved overdraft/WCDL limit policy",
        metric_id="od_multiple",
        threshold=2.0,
        op="le",
    )],
    approve_cutoff=0.55,
    review_cutoff=0.45,
    evidence_catalog=[
        {"type": "bank_statement", "affects": {"avg_monthly_balance"},
         "description": "6-month statement evidencing higher average balance",
         "expected_redecision_latency_ms": 500},
        {"type": "salary_slip", "affects": {"monthly_income"},
         "description": "Latest 3 salary slips / Form 16 evidencing higher income",
         "expected_redecision_latency_ms": 800},
        {"type": "reduced_od_request", "affects": {"requested_od_limit"},
         "description": "Request a smaller overdraft limit",
         "expected_redecision_latency_ms": 400},
    ],
    scorer_params={
        "kind": "monotone-logistic-od-v1",
        "features": ["monthly_income", "requested_od_limit", "avg_monthly_balance",
                     "cibil_score", "account_age_months"],
        "directions": {"monthly_income": +1, "requested_od_limit": -1,
                       "avg_monthly_balance": +1, "cibil_score": +1,
                       "account_age_months": +1},
        "center": {"monthly_income": 60000.0, "requested_od_limit": 90000.0,
                   "avg_monthly_balance": 45000.0, "cibil_score": 720.0,
                   "account_age_months": 30.0},
        "scale": {"monthly_income": 40000.0, "requested_od_limit": 60000.0,
                  "avg_monthly_balance": 35000.0, "cibil_score": 60.0,
                  "account_age_months": 20.0},
        "weight_mag": {"monthly_income": 1.0, "requested_od_limit": 0.8,
                       "avg_monthly_balance": 1.2, "cibil_score": 1.4,
                       "account_age_months": 0.5},
    },
    derive=derive_od_features,
    feature_labels={
        "avg_monthly_balance": "average monthly balance",
        "requested_od_limit": "requested overdraft limit",
        "monthly_income": "documented monthly income",
    },
    metric_inputs={"od_multiple": ["requested_od_limit", "monthly_income"]},
)


# manifest_version -> Manifest; how the runtime resolves an artifact's manifest.
REGISTRY: Dict[str, Manifest] = {
    PERSONAL_LOAN.manifest_version: PERSONAL_LOAN,
    CARD_LIMIT.manifest_version: CARD_LIMIT,
    OVERDRAFT.manifest_version: OVERDRAFT,
}
