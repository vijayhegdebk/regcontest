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
                "a specific policy bundle, a specific model version and a specific "
                "moment. The detector grades an artifact valid / degraded / stale against "
                "the current deployment, and a stale artifact escalates rather than being "
                "replayed. Three things can invalidate it: the policy bundle is "
                "superseded, a clause threshold moves, or the scorer is retrained. Note "
                "what 'model drift' means here — the deployed model is no longer the one "
                "that issued these certificates. That is version-identity drift, not "
                "statistical drift; distribution monitoring is a separate concern and is "
                "not implemented.",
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


# ------------------------------------------------- evidence & impact ---------
# For every step: the CLAIM it makes, HOW that claim is verified (a committed
# run, a named test, or a gate in the code), the MECHANISM that achieves it, and
# what it is worth to each side. Merged into the step dicts below.
#
# Rule applied throughout: `verified_by` names something a reader can go and
# execute or open. Where a step asserts nothing checkable, it says so.

STEP_EVIDENCE: Dict[str, Dict] = {
    "apply": {
        "claim": "The decision rests only on what the applicant supplied — no field "
                 "appears later that she never provided.",
        "verified_by": "The assembler's input-completeness gate: every leaf of the "
                       "derivation tree must trace to a declared manifest feature, or "
                       "emission is refused (`derivation.is_input_complete`, exercised "
                       "in tests/test_assembler.py).",
        "mechanism": "The manifest fixes the feature set; `derive_features` computes "
                     "derived metrics (FOIR) from those inputs alone, and the artifact "
                     "records the raw `inputs` it used.",
        "for_bank": "A fixed, auditable input surface per product — no silent feature "
                    "creep between the model and the adverse-action notice.",
        "for_customer": "Nothing she cannot see can have counted against her.",
    },
    "policy": {
        "claim": "Hard regulatory clauses are evaluated before, and independently of, "
                 "the model; a breach is decisive and no score can override it.",
        "verified_by": "E5 RBI §6 coverage = 100% in the committed eval run "
                       "(`eval_results.json → E5_rbi6_coverage`); the persona `vikram` "
                       "exercises the hard-rejection path; `reeval_hard_clauses` is "
                       "re-checked at contest time in tests/test_phase2.py §1.",
        "mechanism": "The manifest declares each clause as (metric_id, op, threshold). "
                     "`policy.evaluate` computes the metric analytically and compares — "
                     "no learned component is involved, at decision time or at contest "
                     "time.",
        "for_bank": "Bright-line regulatory limits are provably enforced rather than "
                    "approximated by a model, which is what a supervisor asks for.",
        "for_customer": "She cannot be refused by an opaque score when the real reason "
                        "is a rule — and the rule is named, with its regulatory anchor.",
    },
    "model": {
        "claim": "The scorer is a trained monotone gradient-boosted ensemble, and the "
                 "monotone constraint — the assumption everything downstream depends on "
                 "— cost a measured 3.6 AUC points.",
        "verified_by": "Committed run on real Kaggle labels, n=4,269 "
                       "(`data/model_comparison_real.json`): unconstrained XGBoost "
                       "0.9932 AUC but grid-verified NON-monotone; chosen monotone model "
                       "0.9574. `test_v2.py::test_model_card_reports_the_trade_off` "
                       "asserts the gap is real, so the claim cannot silently invert.",
        "mechanism": "XGBoost `monotone_constraints` set to the manifest's "
                     "MONOTONE_DIRECTIONS, then verified on a grid rather than assumed.",
        "for_bank": "The governance cost of a sound model is quantified instead of "
                    "hand-waved — a defensible answer to 'why not the better model?'",
        "for_customer": "Monotonicity is a guarantee in her favour: improving a feature "
                        "can never move her decision the wrong way.",
    },
    "flow": {
        "claim": "The decision is produced by a pipeline of typed agents with complete "
                 "per-step provenance, and the result is identical to the single-call "
                 "pipeline.",
        "verified_by": "tests/test_phase2.py §3 and "
                       "`test_v2.py::test_multi_agent_flow_matches_single_pipeline` — "
                       "outcome equality is asserted, and `trace_is_complete` requires "
                       "every manifest feature to be consumed by some agent.",
        "mechanism": "`flows.run_flow` records (agent_id, role, consumed, produced, "
                     "duration) per step into `agent_trace`, which the artifact carries.",
        "for_bank": "As decisioning moves to agentic stacks, there is no longer one "
                    "model to inspect. This gives the artifact something to span.",
        "for_customer": "The chain from her inputs to the outcome stays reconstructible "
                        "even when no single component made the decision.",
        "honest_note": "These agents are deterministic. Autonomy is NOT claimed — the "
                       "point is the provenance abstraction, not agent behaviour.",
    },
    "emit": {
        "claim": "Every decision ships with a signed artifact, or it is not released at "
                 "all — no partial or non-compliant artifact ever reaches a customer.",
        "verified_by": "`assembler.validate()` returns four independent checks "
                       "(signature, derivation completeness, §6 coverage, Merkle root); "
                       "the refusal path raises `AssemblyRefused` and downgrades to "
                       "manual review, covered in tests/test_assembler.py.",
        "mechanism": "Two gates run before signing: derivation input-completeness and "
                     "RBI §6 coverage. Then an Ed25519 signature over the canonical "
                     "payload, plus a separately signed Merkle root.",
        "for_bank": "Refusing to emit is far cheaper than emitting something it cannot "
                    "later defend to an ombudsman.",
        "for_customer": "She never receives a decision without simultaneously receiving "
                        "the means to contest it.",
    },
    "recourse": {
        "claim": "The counterfactuals are verified witnesses — each was run through the "
                 "full pipeline and observed to return APPROVED — not post-hoc "
                 "explanations that might not hold.",
        "verified_by": "E6 (`eval_recourse_results.json`): artifact recourse is 100% "
                       "quantified, 100% oracle-verified flips, 100% evidence-mapped, "
                       "against 0/0/0 for a post-hoc reason-code baseline.",
        "mechanism": "`counterfactual.generate` performs a monotone-aware search and "
                     "calls `oracle_decision` on each candidate; only points that "
                     "actually flip are kept, each with an evidence type and an SLA.",
        "for_bank": "Recourse it can stand behind, because it was tested before it was "
                    "offered — the difference between advice and a commitment.",
        "for_customer": "She is told exactly what would change the outcome, what "
                        "document proves it, and how long the answer will take.",
    },
    "region": {
        "claim": "The certificate lattice enlarges the region that can be re-decided "
                 "without the model, cutting escalation from 72.94% to 17.89% with zero "
                 "unsound automatic decisions in either mode.",
        "verified_by": "Both modes measured on the SAME contestation battery in the "
                       "committed run (`eval_results.json → E4_escalation_completeness`, "
                       "`E4_region_enlargement`); randomised oracle checks in "
                       "tests/test_phase2.py §1; the endpoint is asserted in "
                       "`test_v2.py::test_region_enlargement_endpoint`.",
        "mechanism": "Every certificate is a point whose score was verified while the "
                     "model was still in hand. Monotonicity turns each comparable "
                     "certificate into a two-sided bound on the contested point's score; "
                     "if the bounds fall inside one band, the answer is proved.",
        "for_bank": "Roughly four times fewer contestations reach a human underwriter, "
                    "without accepting a single unsound automatic decision.",
        "for_customer": "Far more contests are answered immediately instead of joining "
                        "a manual queue.",
    },
    "contest": {
        "claim": "Contesting requires only the artifact and the changed values — the "
                 "bank does not have to re-serve the model.",
        "verified_by": "Design invariant: `redecision.py` imports no model, and the "
                       "response reports `model_invoked: false`. E2 compares re-decision "
                       "against a full re-run (`eval_results.json → "
                       "E2_redecision_vs_rerun`).",
        "mechanism": "`proposed_changes` are applied to the artifact's recorded inputs; "
                     "everything downstream reads the artifact only.",
        "for_bank": "Contestation load is decoupled from model-serving capacity, and "
                    "from whether that model version still exists.",
        "for_customer": "She can contest immediately, without the bank rebuilding "
                        "anything.",
        "honest_note": "x' is ASSERTED by the customer. Its truthfulness is the evidence "
                       "catalog's job, not the runtime's — the runtime proves the step "
                       "from x' to the outcome.",
    },
    "redecide": {
        "claim": "The runtime returns an answer only when that answer is provably "
                 "correct; otherwise it escalates rather than guessing.",
        "verified_by": "E3 inside-region soundness = 100% and 0 unsound automatic "
                       "decisions across the E4 battery (`eval_results.json`); the "
                       "escalation path is shown live on this very step using a "
                       "deliberately insufficient contest.",
        "mechanism": "Certificate bounds are compared against the decision cutoffs. "
                     "Approve, reject and manual-review are each emitted only when the "
                     "bounds pin that band; anything unpinned escalates (fail-closed).",
        "for_bank": "Automation with a proof obligation attached — the escalation rate "
                    "is the honest measure of what it cannot yet prove.",
        "for_customer": "A millisecond-scale answer when it is provable, and a human "
                        "when it is not. She is never given a confident guess.",
    },
    "drift": {
        "claim": "Recourse invalidated by a policy change, a threshold move, a model "
                 "retrain or the passage of time is never silently honoured or silently "
                 "denied — it escalates.",
        "verified_by": "tests/test_phase2.py §2 (including "
                       "`test_model_drift_blocks_redecision`) and "
                       "`test_v2.py::test_drift_blocks_stale_replay`, which runs ALL "
                       "THREE scenarios — revised policy bundle, tightened FOIR "
                       "threshold, retrained scorer — and asserts the same contest flips "
                       "from approved to escalated in each.",
        "mechanism": "`drift.check` compares the artifact's policy bundle version, "
                     "clause thresholds, model version and counterfactual validity "
                     "windows against the current deployment, grading it "
                     "valid / degraded / stale. Five finding kinds are BLOCKING; a stale "
                     "grade makes `redecide` escalate before any bound is consulted.",
        "for_bank": "A policy change or a model retrain cannot be retroactively defeated "
                    "by an old artifact — its promises are recognised as expired instead "
                    "of being replayed against a system that no longer exists.",
        "for_customer": "She is not held to a superseded rule, and not quietly refused "
                        "under one either; the case goes to a human who can explain it.",
        "honest_note": "'Model drift' here means VERSION-IDENTITY drift: the deployed "
                       "scorer is no longer the one that issued these certificates, so "
                       "the bounds they carry no longer bind. This is NOT statistical or "
                       "concept drift — no PSI, KS or performance-decay monitoring is "
                       "implemented, and none is claimed.",
    },
    "zk": {
        "claim": "A third party can confirm the re-decision is correct without the "
                 "model, without the bank's cooperation, and without the applicant's "
                 "financial data.",
        "verified_by": "tests/test_v2.py sections 2–4: completeness; seven soundness "
                       "attacks (forged bit response, tampered commitment, tampered "
                       "statement, dropped feature, coarsened unit, widened width, "
                       "replay against another decision) all rejected; and a structural "
                       "leakage test walking the serialised proof's JSON leaves. The "
                       "group parameters are re-verified at import, not trusted.",
        "mechanism": "Pedersen commitments with a nothing-up-my-sleeve second generator; "
                     "each dominance inequality becomes a bit-decomposition range proof "
                     "whose bits are proved via Chaum–Pedersen OR-proofs; Fiat–Shamir "
                     "binds every challenge to the full public statement. Schema v2 also "
                     "commits the certificate coordinates, so dominance is proved "
                     "homomorphically against a committed point.",
        "for_bank": "It can demonstrate compliance to an ombudsman or regulator without "
                    "exposing model internals, cutoffs, or customer PII — the three "
                    "things it is least willing to hand over.",
        "for_customer": "She can have the outcome independently confirmed without "
                        "surrendering her income and debts to a third party.",
        "honest_note": "Zero knowledge costs ~1,000× the plain re-decision (about a "
                       "second each way versus under a millisecond). The demo reports "
                       "both numbers.",
    },
    "audit": {
        "claim": "The whole exchange is independently verifiable, and any single field "
                 "can be proved in isolation without revealing the rest.",
        "verified_by": "`assembler.validate()`'s four checks, all shown live on this "
                       "step; tests/test_phase2.py §4 round-trips a disclosure on EVERY "
                       "artifact field and asserts forged values are rejected.",
        "mechanism": "Artifact fields are Merkle leaves; the root is embedded and "
                     "separately signed. `disclose(field)` returns the value plus an "
                     "inclusion path that checks against the signed root.",
        "for_bank": "Regulator-ready evidence that does not require opening the model, "
                    "and retention that satisfies the RBI §6.4 five-year floor.",
        "for_customer": "Her artifact is tamper-evident: neither she nor the bank can "
                        "alter it after the fact without detection.",
    },
    "second": {
        "claim": "This is a platform, not a personal-loan demo — a different product "
                 "runs end to end through the identical code path.",
        "verified_by": "tests/test_phase2.py §5, including 300 randomised oracle checks "
                       "on the card manifest, plus "
                       "`test_v2.py::test_second_use_case_runs_the_same_pipeline`, which "
                       "asserts the card case is rejected, offers recourse, and is "
                       "re-decided with `model_invoked: false`.",
        "mechanism": "A `Manifest` declares features, monotone directions, derived "
                     "metrics, hard clauses, cutoffs and the evidence catalog. Nothing "
                     "in the pipeline is product-specific; the runtime resolves the "
                     "manifest from the artifact's `manifest_version`.",
        "for_bank": "One contestability layer across the retail book, rather than a "
                    "bespoke grievance flow per product.",
        "for_customer": "The same quality of recourse whichever product she was "
                        "refused on.",
    },
    "gaps": {
        "claim": "Nothing in this demo is claimed without evidence behind it.",
        "verified_by": "This panel is generated from `OPEN_GAPS`, and "
                       "`test_v2.py::test_gaps_endpoint_names_the_unfinished_work` fails "
                       "if the E7 and real-bank entries are removed — the unfinished work "
                       "cannot be edited out of the demo without breaking the suite.",
        "mechanism": "The project's honesty guardrail: every reported number must trace "
                     "to a committed, seeded run, and anything without one is listed "
                     "here instead of being implied by a polished screen.",
        "for_bank": "It knows precisely which properties are demonstrated and which are "
                    "aspirations before betting anything on them.",
        "for_customer": "Not applicable — this panel exists for the reviewer, and its "
                        "purpose is to prevent the preceding thirteen from overclaiming.",
    },
}

for _step_def in JOURNEY_STEPS_V2:
    _step_def["evidence"] = STEP_EVIDENCE[_step_def["key"]]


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
