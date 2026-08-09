"""Soundness + escalation-completeness tests (Experiments E3 + E4 in miniature).

These encode the theorem as executable checks:
  * Inside the region (contestation dominates a CF witness): runtime == oracle.
  * Anywhere: the runtime NEVER auto-decides against the oracle (no unsound auto).
The oracle is the full pipeline, which DOES re-invoke the model.
"""

import os
import sys
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest import assembler, decision as decision_mod
from regcontest.model import load_model
from regcontest.redecision import redecide
from regcontest.config import MONOTONE_DIRECTIONS, F_MU

MODEL = load_model()


def _reject_case():
    return {
        "monthly_income": 45000.0, "existing_emi_monthly": 18500.0,
        "requested_emi": 9000.0, "cibil_score": 720.0,
        "employment_tenure_months": 30.0, "subject_ref": "t",
    }


def _artifact_for(app):
    ctx = decision_mod.decide(app, MODEL)
    return ctx, assembler.generate_artifact(ctx, MODEL)


def test_rejection_has_witnesses():
    ctx, art = _artifact_for(_reject_case())
    assert art.decision == "rejected"
    assert len(art.minimal_counterfactuals) >= 1


def test_inside_region_matches_oracle():
    """Contestations that dominate a CF witness: runtime APPROVE == oracle APPROVE."""
    app = _reject_case()
    ctx, art = _artifact_for(app)
    cf = art.model_dump()["minimal_counterfactuals"][0]
    changes = [{"feature": ch["feature"], "to": ch["to"]} for ch in cf["changes"]]
    out = redecide(art, changes)
    assert out["model_invoked"] is False
    assert out["result"] == "approved"

    # Oracle on the same contested inputs.
    x_prime = dict(art.inputs)
    for ch in changes:
        x_prime[ch["feature"]] = ch["to"]
    assert decision_mod.oracle_decision(x_prime, MODEL) == "approved"


def test_no_unsound_auto_decision_random():
    """Across random contestations, any auto-decision must equal the oracle."""
    rng = random.Random(123)
    unsound = 0
    auto = 0
    total = 0
    for _ in range(400):
        app = _reject_case()
        ctx, art = _artifact_for(app)
        # random change to a random feature, random direction/magnitude
        f = rng.choice(list(F_MU))
        base = art.inputs[f]
        factor = rng.uniform(0.3, 1.7)
        changes = [{"feature": f, "to": round(base * factor, 2)}]
        out = redecide(art, changes)
        total += 1
        if out["result"] in ("approved", "rejected"):
            auto += 1
            x_prime = dict(art.inputs)
            x_prime[f] = changes[0]["to"]
            if decision_mod.oracle_decision(x_prime, MODEL) != out["result"]:
                unsound += 1
    assert unsound == 0, f"{unsound} unsound auto-decisions out of {auto} auto / {total} total"


def test_outside_region_escalates():
    """A non-F_mu feature change must escalate (cannot be in the region)."""
    app = _reject_case()
    ctx, art = _artifact_for(app)
    out = redecide(art, [{"feature": "age", "to": 40}])
    assert out["result"] == "escalated"


def test_adverse_direction_witness_mode_escalates():
    """Phase-1 semantics (mode='witness'): adverse-direction changes escalate."""
    app = _reject_case()
    ctx, art = _artifact_for(app)
    out = redecide(art, [{"feature": "existing_emi_monthly",
                          "to": art.inputs["existing_emi_monthly"] + 5000}],
                   mode="witness")
    assert out["result"] == "escalated"


def test_adverse_direction_certificates_mode_sound():
    """Phase-2 region enlargement: an adverse change that provably stays
    rejected (FOIR still breached) is auto-rejected — and must match the oracle."""
    app = _reject_case()
    ctx, art = _artifact_for(app)
    changes = [{"feature": "existing_emi_monthly",
                "to": art.inputs["existing_emi_monthly"] + 5000}]
    out = redecide(art, changes)
    assert out["model_invoked"] is False
    assert out["result"] == "rejected"
    x_prime = dict(art.inputs)
    x_prime[changes[0]["feature"]] = changes[0]["to"]
    assert decision_mod.oracle_decision(x_prime, MODEL) == "rejected"
