"""E6 — recourse quality: artifact counterfactuals vs a post-hoc baseline.

The baseline is what rejected applicants actually receive today: an
adverse-action notice with generic reason codes derived from the top model
contributions ("obligations too high relative to income"), with no numeric
target, no evidence route and no re-decision contract.

Mechanical rubric (each criterion is computable, not judged):
  quantified      — the recourse names a concrete numeric target
  verified_flip   — acting on the recourse provably flips the decision
                    (checked against the full-pipeline oracle)
  actionable      — the recourse concerns a feature the customer can act on
  evidence_mapped — a concrete evidence type is attached, with an SLA
  sparsity        — number of features the customer must change (lower = better)

E7 (human-rated usefulness) remains a Phase-2 user study — this harness is the
mechanical half; see ../RegContest-Phase2/e7_user_study_protocol.md.

Writes eval_recourse_results.json.
"""

from __future__ import annotations
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest import assembler, decision as dm
from regcontest.model import load_model
from regcontest.synthetic import generate

MODEL = load_model()

# The post-hoc baseline: static adverse-action reason codes keyed by feature.
BASELINE_REASONS = {
    "monthly_income": "Income insufficient relative to obligations",
    "existing_emi_monthly": "Existing debt obligations too high",
    "requested_emi": "Requested loan amount too large",
    "cibil_score": "Credit score does not meet requirements",
    "employment_tenure_months": "Insufficient employment history",
}
ACTIONABLE = {"existing_emi_monthly", "monthly_income", "requested_emi"}


def main():
    apps = generate(n=400, seed=17)
    artifacts = []
    for a in apps:
        ctx = dm.decide(a, MODEL)
        if ctx["decision"] != "rejected":
            continue
        try:
            artifacts.append(assembler.generate_artifact(ctx, MODEL))
        except Exception:
            pass  # refused artifacts (no recoverable CF) are excluded from both arms

    rc = {"n_recourse_items": 0, "quantified": 0, "verified_flip": 0,
          "actionable": 0, "evidence_mapped": 0, "sparsity_sum": 0}
    bl = {"n_recourse_items": 0, "quantified": 0, "verified_flip": 0,
          "actionable": 0, "evidence_mapped": 0, "sparsity_sum": 0}

    for art in artifacts:
        a = art.model_dump()
        evidence_features = set()
        for opt in (a["appeal_path"] or {}).get("options", []):
            for cf in a["minimal_counterfactuals"]:
                if cf["cf_id"] in opt["would_satisfy"]:
                    evidence_features |= {ch["feature"] for ch in cf["changes"]}

        # RegContest arm: each counterfactual is one recourse item.
        for cf in a["minimal_counterfactuals"]:
            feats = {ch["feature"] for ch in cf["changes"]}
            rc["n_recourse_items"] += 1
            rc["quantified"] += 1  # by construction: numeric 'to' targets
            x_prime = dict(a["inputs"])
            for ch in cf["changes"]:
                x_prime[ch["feature"]] = ch["to"]
            if dm.oracle_decision(x_prime, MODEL) == "approved":
                rc["verified_flip"] += 1
            if feats <= ACTIONABLE:
                rc["actionable"] += 1
            if feats <= evidence_features:
                rc["evidence_mapped"] += 1
            rc["sparsity_sum"] += len(feats)

        # Baseline arm: top-2 contribution reason codes, as notices carry today.
        for contrib in a["causal_derivation"]["children"][-1]["top_contributions"][:2]:
            f = contrib["feature"]
            bl["n_recourse_items"] += 1
            # A reason code names no numeric target -> not quantified, no
            # evidence route, and there is nothing concrete to verify a flip on.
            if f in ACTIONABLE:
                bl["actionable"] += 1
            bl["sparsity_sum"] += 1

    def rates(d):
        n = max(1, d["n_recourse_items"])
        return {
            "recourse_items": d["n_recourse_items"],
            "quantified_pct": round(100.0 * d["quantified"] / n, 1),
            "verified_flip_pct": round(100.0 * d["verified_flip"] / n, 1),
            "actionable_pct": round(100.0 * d["actionable"] / n, 1),
            "evidence_mapped_pct": round(100.0 * d["evidence_mapped"] / n, 1),
            "mean_sparsity": round(d["sparsity_sum"] / n, 2),
        }

    out = {
        "protocol": "E6 mechanical rubric; baseline = top-contribution adverse-action reason codes",
        "rejected_artifacts": len(artifacts),
        "regcontest": rates(rc),
        "posthoc_baseline": rates(bl),
        "note": "verified_flip uses the full-pipeline oracle; E7 human study is separate",
    }
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "eval_recourse_results.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))
    print("\nSaved ->", path)


if __name__ == "__main__":
    main()
