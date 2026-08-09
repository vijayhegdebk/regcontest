"""End-to-end demo — no server required.

    python -m scripts.demo        (from the project root)
    python scripts/demo.py

Phase-1 story: REJECT + artifact -> verify -> inside-region contest (APPROVE,
no model) -> outside-region contest (ESCALATE).
Phase-2 additions: enlarged region (sound auto-REJECT on an adverse change),
drift guard, Merkle selective disclosure, second use case (card limit),
multi-agent flow trace.
"""

from __future__ import annotations
import dataclasses
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest import assembler, decision as decision_mod, drift, flows
from regcontest.manifests import CARD_LIMIT, PERSONAL_LOAN
from regcontest.model import load_model, scorer_for
from regcontest.redecision import redecide


def rule(title):
    print("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78)


def main():
    model = load_model()
    print(f"Model in use: {getattr(model, 'kind', 'unknown')}")

    # A canonical reject case: FOIR breaches the 0.50 cap.
    app = {
        "monthly_income": 45000.0,
        "existing_emi_monthly": 18500.0,
        "requested_emi": 9000.0,
        "cibil_score": 720.0,
        "employment_tenure_months": 30.0,
        "subject_ref": "cust_demo_001",
    }

    rule("1) DECISION + ARTIFACT")
    ctx = decision_mod.decide(app, model)
    artifact = assembler.generate_artifact(ctx, model, subject_ref=app["subject_ref"])
    a = artifact.model_dump()
    print(f"Decision: {a['decision'].upper()}   FOIR={ctx['x']['foir']}  (cap 0.50)")
    print(f"decision_id: {a['decision_id']}")
    print("\nBound policy clause:")
    for c in a["bound_policy_clauses"]:
        print(f"  - {c['title']}: {c['predicate']} -> {c['outcome']} (actual {c['actual_value']})")
    print("\nMinimal counterfactuals (witnesses):")
    for cf in a["minimal_counterfactuals"]:
        print(f"  - [{cf['cf_id']}] {cf['description']}  (confidence {cf['confidence']})")
    print("\nAppeal path:")
    for o in (a["appeal_path"]["options"] if a["appeal_path"] else []):
        print(f"  - {o['evidence_type']}: satisfies {o['would_satisfy']} "
              f"(~{o['expected_redecision_latency_ms']} ms)")
    print(f"\nScore certificates (Phase-2 region): {len(a['score_certificates'] or [])} points")
    print(f"Signature: {a['signature'][:48]}...")

    rule("2) VERIFY ARTIFACT")
    print(json.dumps(assembler.validate(artifact), indent=2))

    rule("3) CONTEST — INSIDE THE RE-DECIDABLE REGION  (expect APPROVE, no model)")
    cf = a["minimal_counterfactuals"][0]
    target = next((ch["to"] for ch in cf["changes"] if ch["feature"] == "existing_emi_monthly"), None)
    inside_changes = [{"feature": "existing_emi_monthly", "to": (target - 1000) if target else 8000.0}]
    print(f"Proposed change: {inside_changes}")
    print(json.dumps(redecide(artifact, inside_changes), indent=2))

    rule("4) CONTEST — ENLARGED REGION (Phase-2): adverse change, sound auto-REJECT")
    adverse = [{"feature": "existing_emi_monthly", "to": a["inputs"]["existing_emi_monthly"] + 5000}]
    print(f"Proposed change: {adverse}  (EMI moved the wrong way; FOIR provably still breached)")
    print(json.dumps(redecide(artifact, adverse), indent=2))

    rule("5) CONTEST — OUTSIDE THE REGION  (expect ESCALATE)")
    outside_changes = [{"feature": "age", "to": 40}]  # not a monotone feature
    print(f"Proposed change: {outside_changes}")
    print(json.dumps(redecide(artifact, outside_changes), indent=2))

    rule("6) DRIFT GUARD (Phase-2) — the FOIR cap tightens to 0.40 after issuance")
    tightened = dataclasses.replace(
        PERSONAL_LOAN,
        hard_clauses=[dataclasses.replace(PERSONAL_LOAN.hard_clauses[0], threshold=0.40)])
    out = redecide(artifact, inside_changes, current={"manifest": tightened})
    print(f"Same inside-region contest, stale policy: {out['result']} — {out['reason']}")

    rule("7) SELECTIVE DISCLOSURE (Phase-2) — prove ONE field to a third party")
    d = assembler.disclose(artifact, "decision")
    print(f"Disclosed field: {d['field']} = {d['value']!r}  "
          f"(+ {len(d['proof'])}-step Merkle proof, signed root)")
    print(f"Verifier accepts: {assembler.verify_disclosure(d)}")
    d["value"] = "approved"
    print(f"Verifier accepts a forged value: {assembler.verify_disclosure(d)}")

    rule("8) SECOND USE CASE (Phase-2) — card-limit change, same pipeline")
    card_model = scorer_for(CARD_LIMIT)
    card_app = {"monthly_income": 50000.0, "requested_limit": 240000.0,
                "utilization_pct": 0.40, "cibil_score": 730.0,
                "account_age_months": 30.0}
    card_ctx = decision_mod.decide(card_app, card_model, CARD_LIMIT)
    card_art = assembler.generate_artifact(card_ctx, card_model, subject_ref="card_cust_1")
    ca = card_art.model_dump()
    print(f"Use case: {ca['use_case_id']}   Decision: {ca['decision'].upper()} "
          f"(limit multiple {card_ctx['x']['limit_multiple']}, cap 3.0)")
    ccf = ca["minimal_counterfactuals"][0]
    print(f"Counterfactual: {ccf['description']}")
    card_changes = [{"feature": ch["feature"], "to": ch["to"]} for ch in ccf["changes"]]
    print(f"Contest with the counterfactual: "
          f"{json.dumps(redecide(card_art, card_changes)['result'])} (no model call)")

    rule("9) MULTI-AGENT FLOW (Phase-2) — per-agent provenance in the artifact")
    flow_ctx = flows.run_flow(app, model)
    print(f"Flow decision: {flow_ctx['decision']} (identical to single pipeline: "
          f"{flow_ctx['decision'] == ctx['decision']})")
    for step in flow_ctx["agent_trace"]:
        print(f"  - {step['agent_id']:<20} {step['role']}")
    print(f"Trace complete (every feature consumed): "
          f"{flows.trace_is_complete(flow_ctx['agent_trace'])}")

    rule("DONE")
    print("Re-decisions above were produced WITHOUT re-invoking the model "
          "(model_invoked: false).")


if __name__ == "__main__":
    main()
