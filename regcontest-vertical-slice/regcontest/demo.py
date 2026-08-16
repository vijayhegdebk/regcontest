"""Demo fixtures for the showcase UI — a fictional bank, its applicants, and a
machine-readable map of where RegContest sits in the lending stack.

Nothing here is part of the decision pipeline or the evaluation harness: this
module is presentation-layer scaffolding only, imported by service.py to serve
the /v1/demo/* endpoints. The personas are real inputs run through the real
`decision.decide()` + `assembler.generate_artifact()` path — no outcome is
hardcoded, so the UI always shows what the actual system does.

Persona outcomes were located by search against the shipped monotone XGBoost
model (see the four decision bands below); if the model is retrained the
outcomes may shift, which the UI surfaces rather than hides.
"""

from __future__ import annotations
from typing import Dict, List

# --------------------------------------------------------------- the bank ----

DEMO_BANK = {
    "name": "Meridian Retail Bank",
    "short_name": "Meridian",
    "tagline": "A fictional mid-size Indian retail lender, used only for demonstration.",
    "regulator": "Reserve Bank of India",
    "product": "Unsecured personal loan",
    "use_case_id": "personal_loan_in_v1",
    "channel": "Digital lending app (RBI DL Guidelines apply)",
    "disclaimer": (
        "Meridian Retail Bank is not a real institution. All applicants, balances and "
        "decisions below are synthetic fixtures generated for this demonstration."
    ),
}

# ------------------------------------------------------------- applicants ----
# Each persona is a genuine Application payload. The `expected_band` field is
# documentation of what the shipped model currently does with it -- the UI
# always displays the live result, and flags any drift from this note.

PERSONAS: List[Dict] = [
    {
        "id": "priya",
        "name": "Priya Nair",
        "avatar": "PN",
        "blurb": "Salaried designer in Pune. Applying to consolidate an existing bike loan.",
        "story": (
            "Priya is the main character of the contestability story: she is rejected, "
            "but her rejection is recoverable — the artifact tells her exactly which "
            "single change flips the outcome, and the contest is answered without the "
            "bank re-running its model."
        ),
        "expected_band": "rejected",
        "highlight": True,
        "application": {
            "monthly_income": 62000.0,
            "existing_emi_monthly": 14000.0,
            "requested_emi": 12000.0,
            "cibil_score": 706.0,
            "employment_tenure_months": 28.0,
        },
    },
    {
        "id": "arjun",
        "name": "Arjun Mehta",
        "avatar": "AM",
        "blurb": "Senior engineer, long tenure, minimal existing obligations.",
        "story": (
            "The straightforward approval. Shown so the demo does not only exhibit "
            "adverse outcomes -- the artifact is co-emitted for every decision, not "
            "just the ones a customer would contest."
        ),
        "expected_band": "approved",
        "highlight": False,
        "application": {
            "monthly_income": 145000.0,
            "existing_emi_monthly": 6000.0,
            "requested_emi": 14000.0,
            "cibil_score": 795.0,
            "employment_tenure_months": 96.0,
        },
    },
    {
        "id": "farah",
        "name": "Farah Qureshi",
        "avatar": "FQ",
        "blurb": "Consultant with variable income; lands in the review band.",
        "story": (
            "The borderline case. Her score falls between the review and approve "
            "cutoffs, so the pipeline routes her to a human underwriter rather than "
            "deciding automatically -- the system declining to be confident."
        ),
        "expected_band": "manual_review",
        "highlight": False,
        "application": {
            "monthly_income": 76542.0,
            "existing_emi_monthly": 12993.0,
            "requested_emi": 20530.0,
            "cibil_score": 731.0,
            "employment_tenure_months": 41.0,
        },
    },
    {
        "id": "vikram",
        "name": "Vikram Rao",
        "avatar": "VR",
        "blurb": "Existing obligations already breach the regulatory FOIR cap.",
        "story": (
            "The hard-policy rejection. Vikram fails the RBI FOIR ceiling, which is a "
            "bright-line rule, not a model score. His artifact cites the binding clause "
            "-- and no contest that leaves him over the cap can ever be auto-approved."
        ),
        "expected_band": "rejected",
        "highlight": False,
        "application": {
            "monthly_income": 45000.0,
            "existing_emi_monthly": 18500.0,
            "requested_emi": 9000.0,
            "cibil_score": 720.0,
            "employment_tenure_months": 30.0,
        },
    },
]

PERSONA_BY_ID = {p["id"]: p for p in PERSONAS}


# ------------------------------------------------- where RegContest sits -----
# Consumed by the "architecture" panel in both demo modes. `owner` drives the
# swimlane each node is drawn in.

ARCHITECTURE = {
    "lanes": [
        {"id": "customer", "label": "Customer", "note": "Priya's phone"},
        {"id": "bank", "label": f"{DEMO_BANK['short_name']} core stack",
         "note": "Existing systems — unchanged"},
        {"id": "regcontest", "label": "RegContest", "note": "What this project adds"},
        {"id": "oversight", "label": "Oversight", "note": "Auditor / regulator"},
    ],
    "nodes": [
        {"id": "app_ui", "lane": "customer", "label": "Loan application",
         "detail": "Customer submits income, obligations, requested EMI."},
        {"id": "los", "lane": "bank", "label": "Loan origination system",
         "detail": "Bank's existing intake and KYC. RegContest does not replace this."},
        {"id": "policy", "lane": "bank", "label": "Policy engine",
         "detail": "Hard regulatory clauses, e.g. the RBI FOIR cap of 0.50."},
        {"id": "model", "lane": "bank", "label": "Credit scoring model",
         "detail": "Monotone XGBoost. RegContest treats it as a black box and "
                   "invokes it exactly once, at decision time."},
        {"id": "assembler", "lane": "regcontest", "label": "Artifact assembler",
         "detail": "Co-emits a signed contestability artifact alongside the decision: "
                   "bound policy clauses, counterfactuals, score certificates, "
                   "derivation tree, RBI §6 mapping, Merkle root."},
        {"id": "store", "lane": "regcontest", "label": "Artifact store",
         "detail": "Signed, tamper-evident, retained beyond the RBI §6.4 five-year floor."},
        {"id": "runtime", "lane": "regcontest", "label": "Re-decision runtime",
         "detail": "Answers a contest from the artifact ALONE. Never imports or calls "
                   "the model. Escalates whenever soundness cannot be proven."},
        {"id": "officer", "lane": "bank", "label": "Underwriter queue",
         "detail": "Receives escalations and review-band cases — a human decides."},
        {"id": "auditor", "lane": "oversight", "label": "Auditor / regulator",
         "detail": "Verifies signatures and checks §6 coverage without seeing the "
                   "model, using selective Merkle disclosure."},
    ],
    "edges": [
        {"from": "app_ui", "to": "los", "label": "submits"},
        {"from": "los", "to": "policy", "label": "evaluate clauses"},
        {"from": "policy", "to": "model", "label": "score"},
        {"from": "model", "to": "assembler", "label": "decision + features"},
        {"from": "assembler", "to": "store", "label": "sign & persist"},
        {"from": "assembler", "to": "app_ui", "label": "decision + artifact", "kind": "return"},
        {"from": "app_ui", "to": "runtime", "label": "contests", "kind": "contest"},
        {"from": "store", "to": "runtime", "label": "artifact", "kind": "contest"},
        {"from": "runtime", "to": "app_ui", "label": "answer (no model call)",
         "kind": "return"},
        {"from": "runtime", "to": "officer", "label": "escalate if unprovable"},
        {"from": "store", "to": "auditor", "label": "verify / disclose"},
    ],
    "claim": (
        "RegContest sits beside the decision path, not inside it. The bank's policy "
        "engine and scoring model are untouched; what is added is a signed artifact at "
        "emission time and a runtime that can answer later contestations from that "
        "artifact without ever re-invoking the model."
    ),
}


# ------------------------------------------------------ the journey script ---
# Mode A (narrated steps). `actor` maps to a lane above; `api` names the real
# endpoint that backs the step so the narrative and the console stay in sync.

JOURNEY_STEPS = [
    {
        "n": 1,
        "key": "apply",
        "actor": "customer",
        "title": "Priya applies for a personal loan",
        "body": "She enters income, existing EMIs, requested EMI, credit score and job "
                "tenure in Meridian's app. Nothing about RegContest is visible to her yet.",
        "api": None,
        "highlight": None,
    },
    {
        "n": 2,
        "key": "policy",
        "actor": "bank",
        "title": "The policy engine evaluates hard regulatory clauses",
        "body": "FOIR (fixed obligations to income ratio) is computed and checked against "
                "the RBI cap of 0.50. A breach here is a bright-line rejection that no "
                "model score can override.",
        "api": None,
        "highlight": "foir",
    },
    {
        "n": 3,
        "key": "score",
        "actor": "bank",
        "title": "The credit model scores the application — once",
        "body": "The monotone XGBoost model returns a score. This is the only time the "
                "model runs for this application. Everything downstream, including any "
                "future contest, must work without calling it again.",
        "api": None,
        "highlight": "score",
    },
    {
        "n": 4,
        "key": "emit",
        "actor": "regcontest",
        "title": "RegContest co-emits a signed contestability artifact",
        "body": "Alongside the decision, the assembler produces the artifact: the binding "
                "policy clauses, minimal counterfactuals, score certificates, a full "
                "derivation tree, the RBI §6 mapping and a Merkle root — then signs it. "
                "If the artifact would be incomplete, emission is refused and the case "
                "downgrades to manual review.",
        "api": "POST /v1/decide",
        "highlight": "artifact",
    },
    {
        "n": 5,
        "key": "adverse",
        "actor": "customer",
        "title": "Priya is rejected — and told precisely why, and what would change it",
        "body": "Instead of a generic adverse-action notice, she receives the binding "
                "reason and a ranked set of minimal, actionable counterfactuals drawn "
                "from the artifact.",
        "api": "GET /v1/artifacts/{id}",
        "highlight": "counterfactuals",
    },
    {
        "n": 6,
        "key": "contest",
        "actor": "customer",
        "title": "She closes her bike loan and contests the decision",
        "body": "Her existing EMI drops. She submits the change as a contest — the "
                "moment the whole system exists for.",
        "api": "POST /v1/contest",
        "highlight": "changes",
    },
    {
        "n": 7,
        "key": "redecide",
        "actor": "regcontest",
        "title": "The runtime re-decides from the artifact alone",
        "body": "Monotonicity turns the score certificates into a provable bound. The "
                "bound clears the approve cutoff, so the runtime returns APPROVED — with "
                "model_invoked = false, in about a millisecond. Had the bound not settled "
                "the question, it would have escalated rather than guessed.",
        "api": "POST /v1/contest",
        "highlight": "redecision",
    },
    {
        "n": 8,
        "key": "audit",
        "actor": "oversight",
        "title": "An auditor verifies the whole exchange without the model",
        "body": "Signature, derivation completeness, RBI §6 coverage and the Merkle root "
                "all check out. Individual fields can be disclosed with an inclusion "
                "proof — the regulator learns nothing else about the model.",
        "api": "POST /v1/artifacts/{id}/verify",
        "highlight": "validation",
    },
]


def persona_summary() -> List[Dict]:
    """Personas without the raw application payload — safe for a list view."""
    return [{k: v for k, v in p.items() if k != "application"} for p in PERSONAS]
