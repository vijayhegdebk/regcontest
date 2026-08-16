"""Demo script for the v2 user journey (presentation layer only).

WHY A V2 JOURNEY
----------------
The v1 journey (`demo.py`, still shipped and untouched) tells the
contestability story in eight steps. Two things are missing from it:

1. The AI/ML content is invisible. The model appears in exactly one step and
   shows a score plus three contributions. A viewer cannot tell that the scorer
   is a trained monotone gradient-boosted ensemble, that the monotone
   constraint was chosen against a measured accuracy trade-off, or that the
   counterfactuals are verified recourse witnesses rather than heuristics.
2. Five of the six Phase-2 capabilities are not on screen at all: region
   enlargement, drift, multi-agent flows, cryptographic verifiability and the
   second use case.

v2 narrates all of it, and ends by naming what is NOT done rather than letting
the demo imply completeness (`OPEN_GAPS` below). Nothing here is hardcoded: as
in v1, every panel is filled from a live call to the real pipeline.

This module is fixtures + script only. It imports no decision logic.
"""

from __future__ import annotations
from typing import Dict, List

# Reuse the v1 bank and personas verbatim -- v2 is a different narration of the
# same system, not a different system.
from .demo import ARCHITECTURE, DEMO_BANK, PERSONA_BY_ID, PERSONAS  # noqa: F401


# --------------------------------------------------------- the v2 script -----
# `actor` maps to an ARCHITECTURE lane. `api` names the real endpoint backing
# the step. `covers` tags which ESA Phase-2 item the step demonstrates, so the
# UI can show coverage and a viva panel can trace item -> screen.

JOURNEY_STEPS_V2: List[Dict] = [
    {
        "n": 1, "key": "apply", "actor": "customer",
        "title": "Priya applies for a personal loan",
        "body": "Income, existing EMIs, requested EMI, credit score and job tenure. "
                "Nothing about RegContest is visible to her yet.",
        "api": None, "covers": None,
    },
    {
        "n": 2, "key": "policy", "actor": "bank",
        "title": "Hard regulatory clauses are evaluated first",
        "body": "FOIR is computed and checked against the RBI cap of 0.50. A breach here "
                "is a bright-line rejection that no model score can override — which is "
                "why the policy gate is evaluated before, and independently of, the model.",
        "api": "POST /v2/demo/personas/{id}/decide", "covers": None,
    },
    {
        "n": 3, "key": "model", "actor": "bank",
        "title": "The credit model — what it is, and what it cost to constrain it",
        "body": "A monotone-constrained XGBoost ensemble scores the application once. "
                "The monotone constraint is not cosmetic: it is the assumption the "
                "soundness theorem rests on, and it was paid for in accuracy. Measured "
                "on real data, constraining the model costs 3.6 AUC points versus the "
                "unconstrained ensemble — which is more accurate but empirically "
                "non-monotone, so it cannot support model-free re-decisioning.",
        "api": "GET /v2/demo/model", "covers": None,
    },
    {
        "n": 4, "key": "flow", "actor": "bank",
        "title": "The decision runs as a pipeline of typed agents",
        "body": "Intake → policy → scoring → adjudication, each agent declaring what it "
                "consumed and produced. The artifact records the trace, and trace "
                "completeness is checked: every feature the decision depends on must be "
                "consumed by some agent. Scoped honestly — these steps are deterministic "
                "and the outcome is bit-identical to the single-call pipeline. No "
                "autonomy is claimed.",
        "api": "POST /v2/demo/personas/{id}/decide", "covers": "3. Multi-agent flows",
    },
    {
        "n": 5, "key": "emit", "actor": "regcontest",
        "title": "A signed contestability artifact is co-emitted",
        "body": "Bound policy clauses, counterfactual witnesses, the score-certificate "
                "lattice, the derivation tree, the RBI §6 mapping and a Merkle root — "
                "then signed. Emission is gated: an incomplete artifact is refused and "
                "the case downgrades to manual review. No partial artifact is released.",
        "api": "POST /v2/demo/personas/{id}/decide", "covers": None,
    },
    {
        "n": 6, "key": "recourse", "actor": "customer",
        "title": "Rejection arrives with verified recourse, not a reason code",
        "body": "Each counterfactual is a concrete point that was run through the full "
                "pipeline at generation time and observed to return APPROVED. They are "
                "witnesses, not explanations — which is what lets the runtime later prove "
                "an outcome from them instead of guessing.",
        "api": "GET /v1/artifacts/{id}", "covers": None,
    },
    {
        "n": 7, "key": "region", "actor": "regcontest",
        "title": "How much of the input space can be re-decided without the model",
        "body": "Phase-1 could only auto-decide contestations dominating a witness. "
                "Phase-2 generalises the witnesses into a certificate lattice giving "
                "two-sided score bounds, which enlarges the re-decidable region and cuts "
                "escalation from 72.9% to 17.9% — with zero unsound automatic decisions "
                "in either mode.",
        "api": "GET /v2/demo/region", "covers": "1. Enlarge the re-decidable region",
    },
    {
        "n": 8, "key": "contest", "actor": "customer",
        "title": "She closes her bike loan and contests",
        "body": "Her existing EMI drops. She submits the change — the moment the whole "
                "system exists for.",
        "api": "POST /v1/contest", "covers": None,
    },
    {
        "n": 9, "key": "redecide", "actor": "regcontest",
        "title": "The runtime re-decides from the artifact alone",
        "body": "Monotonicity turns the certificates into a provable bound on the score "
                "of the contested point. The bound clears the approve cutoff, so the "
                "answer is APPROVED with model_invoked = false, in about a millisecond. "
                "Given a change too small to settle the question, the same runtime "
                "escalates instead of guessing — shown alongside.",
        "api": "POST /v1/contest", "covers": "1. Enlarge the re-decidable region",
    },
    {
        "n": 10, "key": "drift", "actor": "regcontest",
        "title": "A promise that has gone stale is not honoured",
        "body": "An artifact's counterfactuals and certificates are promises made against "
                "a specific policy bundle, model version and moment. The drift detector "
                "grades an artifact valid / degraded / stale against the current "
                "deployment; a stale artifact escalates rather than being replayed. Here "
                "the same contest is replayed under a shifted FOIR threshold.",
        "api": "POST /v2/demo/drift", "covers": "2. Policy-relevance drift detector",
    },
    {
        "n": 11, "key": "zk", "actor": "oversight",
        "title": "Proving the outcome to an ombudsman without revealing her contested position",
        "body": "Handing over the artifact to let a third party check the outcome discloses "
                "everything, including her contested figures. Instead she discloses only "
                "the certificate leaf (with its Merkle inclusion proof) and produces a "
                "zero-knowledge proof that her contested vector dominates that certificate. "
                "The ombudsman learns one new bit — dominance holds, therefore the "
                "re-decision is APPROVE — while her contested values and her margin over "
                "the bar stay hidden. Read the scope panel: the certificate point itself "
                "is still revealed, and it is applicant-derived.",
        "api": "POST /v2/zk/prove · POST /v2/zk/verify",
        "covers": "4. Cryptographic (ZKP) verifiability",
    },
    {
        "n": 12, "key": "audit", "actor": "oversight",
        "title": "An auditor verifies the exchange without the model",
        "body": "Signature, derivation completeness, RBI §6 coverage and the Merkle root "
                "all check out. Any single field can be disclosed with an inclusion proof, "
                "so the regulator learns nothing beyond what it asked for.",
        "api": "POST /v1/artifacts/{id}/verify", "covers": None,
    },
    {
        "n": 13, "key": "second", "actor": "bank",
        "title": "The same pipeline, a different product",
        "body": "A credit-card limit-change request runs end to end through the identical "
                "code path — different features, different monotone directions, a "
                "different hard clause (RBI board-approved limit policy) — driven purely "
                "by a use-case manifest. This is what makes the work a platform claim "
                "rather than a single-model demo.",
        "api": "GET /v2/demo/second-use-case", "covers": "5. Second use case",
    },
    {
        "n": 14, "key": "gaps", "actor": "oversight",
        "title": "What this demo does not show, because it has not been done",
        "body": "Every number on the preceding screens comes from a live run. Two of the "
                "six Phase-2 commitments are not among them, and the demo says so rather "
                "than implying completeness.",
        "api": "GET /v2/demo/gaps", "covers": "6. User study + real-bank integration",
    },
]


# ------------------------------------------------------ the honesty panel ----
# Rendered as the final step. This exists so the demo cannot be mistaken for a
# completeness claim; it mirrors the project's honesty guardrail.

OPEN_GAPS: List[Dict] = [
    {
        "item": "User study (E7)",
        "status": "not_run",
        "what_exists": "A pre-registered protocol: research questions, within-subjects "
                       "counterbalanced design, rater count, and the case sample drawn "
                       "from committed evaluation runs.",
        "what_is_missing": "The study itself. No sessions have been conducted and no "
                           "results exist.",
        "why": "Requires human participants and ethics clearance. It cannot be produced "
               "by computation, and fabricating it would violate the project's honesty "
               "guardrail.",
        "reference": "RegContest-Phase2/e7_user_study_protocol.md",
    },
    {
        "item": "Real-bank integration",
        "status": "out_of_scope",
        "what_exists": "An architecture that sits beside an existing lending stack "
                       "rather than inside it, and a manifest abstraction that a second "
                       "product already exercises.",
        "what_is_missing": "Any deployment into, or evaluation against, a real bank's "
                           "systems. No pilot, no sandbox, no production traffic.",
        "why": "Declared out of scope in the plan (§4.4) as a non-claim. Requires an "
               "institutional partner.",
        "reference": "RegContest-Phase2/PHASE2.md (item 6b)",
    },
    {
        "item": "Load / stability run",
        "status": "not_run",
        "what_exists": "A Locust harness (`scripts/locustfile.py`, `make load`).",
        "what_is_missing": "The 100-user, 30-minute run. All latency figures shown in "
                           "this demo are single-process measurements.",
        "why": "Pending execution; decks must keep the single-process wording until it "
               "is run.",
        "reference": "RegContest-Phase1/review-analysis/claims-status.md (#5, #18)",
    },
]


# What the ZK step is and is not, surfaced in the UI so the cryptographic claim
# is bounded on screen rather than only in the source.
ZK_SCOPE = {
    "proves": [
        "The prover knows a contested vector x' that dominates the named score "
        "certificate on every monotone feature.",
        "Therefore score(x') >= cert score >= approve cutoff, so the correct "
        "re-decision is APPROVE.",
    ],
    "hides": [
        "Every feature value in x' — her contested income, EMIs, credit score and "
        "tenure are never transmitted, in cleartext or otherwise.",
        "The margin: by how much x' clears the certificate on any feature.",
        "In schema v2 (artifact 2.0), the certificate point as well — so her "
        "position at decision time is hidden too.",
    ],
    "still_reveals": [
        "Which certificate was used, and its verified score — a model output, not "
        "an applicant attribute.",
        "That a contestation happened at all, and against which decision.",
    ],
    "closed_in_schema_v2": (
        "Artifact 2.0 publishes a Pedersen commitment per certificate coordinate "
        "(`certificate_commitments`), and dominance is proved against the COMMITTED "
        "point: the slack commitment is formed homomorphically as X_f · D_f⁻¹, so "
        "the verifier recomputes it from the bank's commitment and the customer's, "
        "learning neither. Earlier artifacts (≤ 0.2) fall back to the cleartext-point "
        "mode, which does disclose the certificate point — and certificate points are "
        "applicant-derived, so that mode leaks her position at decision time. The "
        "response reports which mode was used."
    ),
    "does_not_claim": [
        "That the ombudsman learns nothing in the legacy cleartext-point mode — "
        "there, the certificate point is disclosed; see `closed_in_schema_v2`.",
        "Constant-time or side-channel-resistant implementation.",
        "A machine-checked proof of the sigma protocol's soundness (the "
        "construction is standard CDS-OR over Pedersen commitments; the tests "
        "assert completeness and rejection of forged, tampered and replayed proofs).",
        "That x' is truthful. The runtime already takes contested values as "
        "asserted, subject to the evidence catalog; the proof establishes the step "
        "from x' to APPROVE, not the veracity of x' itself.",
        "Anything about the model beyond what the signed certificate asserts.",
    ],
}
