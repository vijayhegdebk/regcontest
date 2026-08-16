"""Configuration: features, monotone directions, policy thresholds, decision cutoffs.

This is the use-case manifest for `personal_loan_in_v1`, inlined for the slice.
"""

USE_CASE_ID = "personal_loan_in_v1"
MANIFEST_VERSION = "uc-personal-loan-v1"
POLICY_BUNDLE_VERSION = "pol-rbi-dl-v1"
ARTIFACT_VERSION = "2.0"  # 0.2 + Pedersen commitments to certificate coordinates
#   0.1 -> inputs, clauses, counterfactuals, derivation tree, RBI §6 mapping
#   0.2 -> + score certificates, decision cutoffs, agent trace, Merkle root
#   2.0 -> + certificate_commitments, enabling zero-knowledge dominance proofs
#          that disclose no certificate point (which is applicant-derived)

# Features the model and policy consume.
FEATURES = [
    "monthly_income",
    "existing_emi_monthly",
    "requested_emi",
    "cibil_score",
    "employment_tenure_months",
]

# Monotone approval direction for each policy-relevant feature.
#   +1  -> approval likelihood is non-decreasing in this feature
#   -1  -> approval likelihood is non-increasing in this feature
# This is enforced in the model (model.py) and is what makes the soundness
# theorem true rather than circular.
MONOTONE_DIRECTIONS = {
    "monthly_income": +1,
    "existing_emi_monthly": -1,
    "requested_emi": -1,
    "cibil_score": +1,
    "employment_tenure_months": +1,
}

# The re-decidable region operates over exactly these features.
F_MU = set(MONOTONE_DIRECTIONS.keys())

# Features a customer can realistically act on (drives counterfactual search).
ACTIONABLE_FEATURES = ["existing_emi_monthly", "monthly_income", "requested_emi"]

# Hard policy: FOIR cap for unsecured retail lending (RBI norm).
FOIR_CAP = 0.50

# Decision cutoffs on the model score in (0, 1).
APPROVE_CUTOFF = 0.50
REVIEW_CUTOFF = 0.40

# Audit-store retention (years) — exceeds the RBI §6.4 five-year floor.
RETENTION_YEARS = 10
ESCALATION_SLA_HOURS = 48
