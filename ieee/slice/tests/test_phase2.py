"""Phase-2 tests, one section per ESA slide-13 item:

  1. Region enlargement — certificate bounds beat witness-only, never unsound.
  2. Drift detector — policy/threshold/model drift blocks replay; expiry degrades.
  3. Multi-agent flow — trace complete, outcome identical to the single pipeline.
  4. Merkle selective disclosure — proofs verify; tampered values fail.
  5. Second use case — card-limit manifest end-to-end through the SAME pipeline.
"""

import os
import sys
import random

import dataclasses

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from regcontest import assembler, decision as decision_mod, drift, flows, merkle
from regcontest.manifests import CARD_LIMIT, PERSONAL_LOAN
from regcontest.model import load_model, scorer_for
from regcontest.redecision import redecide

MODEL = load_model()
CARD_MODEL = scorer_for(CARD_LIMIT)


def _reject_case():
    return {
        "monthly_income": 45000.0, "existing_emi_monthly": 18500.0,
        "requested_emi": 9000.0, "cibil_score": 720.0,
        "employment_tenure_months": 30.0, "subject_ref": "t",
    }


def _artifact_for(app, model=MODEL, manifest=None):
    ctx = decision_mod.decide(app, model, manifest)
    return ctx, assembler.generate_artifact(ctx, model)


# --------------------------------------------------------------------------
# 1. Region enlargement
# --------------------------------------------------------------------------

def test_artifact_carries_certificates_and_cutoffs():
    ctx, art = _artifact_for(_reject_case())
    assert art.score_certificates and len(art.score_certificates) >= 2
    assert art.score_certificates[0]["cert_id"] == "cert_base"
    assert art.decision_cutoffs == {"approve": 0.50, "review": 0.40}


def test_region_enlarged_vs_witness_mode():
    """Certificates must strictly reduce escalations on random contestations."""
    rng = random.Random(99)
    ctx, art = _artifact_for(_reject_case())
    esc = {"witness": 0, "certificates": 0}
    n = 300
    for _ in range(n):
        f = rng.choice(list(art.monotone_features))
        changes = [{"feature": f, "to": round(art.inputs[f] * rng.uniform(0.3, 1.7), 2)}]
        for mode in esc:
            if redecide(art, changes, mode=mode)["result"] == "escalated":
                esc[mode] += 1
    assert esc["certificates"] < esc["witness"], esc


def test_enlarged_region_never_unsound():
    """Every auto-decision in certificates mode must equal the full-pipeline oracle."""
    rng = random.Random(7)
    ctx, art = _artifact_for(_reject_case())
    for _ in range(500):
        feats = rng.sample(list(art.monotone_features), rng.randint(1, 3))
        changes = [{"feature": f, "to": round(art.inputs[f] * rng.uniform(0.3, 1.7), 2)}
                   for f in feats]
        out = redecide(art, changes)
        if out["result"] in ("approved", "rejected", "manual_review"):
            x_prime = dict(art.inputs)
            for ch in changes:
                x_prime[ch["feature"]] = ch["to"]
            assert decision_mod.oracle_decision(x_prime, MODEL) == out["result"], \
                (changes, out)


# --------------------------------------------------------------------------
# 2. Drift detector
# --------------------------------------------------------------------------

def test_fresh_artifact_has_no_drift():
    ctx, art = _artifact_for(_reject_case())
    report = drift.check(art, current_model_kind=getattr(MODEL, "kind", None))
    assert report["status"] == "valid" and report["findings"] == []


def test_threshold_drift_blocks_redecision():
    ctx, art = _artifact_for(_reject_case())
    # Tighten the FOIR cap: the bound clause and its counterfactuals are stale.
    tightened = dataclasses.replace(
        PERSONAL_LOAN,
        hard_clauses=[dataclasses.replace(PERSONAL_LOAN.hard_clauses[0], threshold=0.40)])
    report = drift.check(art, current_manifest=tightened)
    assert report["status"] == "stale"
    assert any(f["kind"] == "clause_threshold_drift" for f in report["findings"])

    cf = art.model_dump()["minimal_counterfactuals"][0]
    changes = [{"feature": ch["feature"], "to": ch["to"]} for ch in cf["changes"]]
    out = redecide(art, changes, current={"manifest": tightened})
    assert out["result"] == "escalated" and "stale" in out["reason"]


def test_model_drift_blocks_redecision():
    ctx, art = _artifact_for(_reject_case())
    cf = art.model_dump()["minimal_counterfactuals"][0]
    changes = [{"feature": ch["feature"], "to": ch["to"]} for ch in cf["changes"]]
    out = redecide(art, changes, current={"model_kind": "some-newer-model-v9"})
    assert out["result"] == "escalated"


def test_temporal_expiry_degrades():
    import datetime as dt
    ctx, art = _artifact_for(_reject_case())
    future = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=90)
    report = drift.check(art, current_model_kind=getattr(MODEL, "kind", None), now=future)
    assert report["status"] == "degraded"
    assert all(f["kind"] == "counterfactual_expired" for f in report["findings"])


# --------------------------------------------------------------------------
# 3. Multi-agent flow
# --------------------------------------------------------------------------

def test_flow_matches_single_pipeline_and_trace_complete():
    app = _reject_case()
    ctx_flow = flows.run_flow(app, MODEL)
    ctx_single = decision_mod.decide(app, MODEL)
    assert ctx_flow["decision"] == ctx_single["decision"]
    assert abs(ctx_flow["score"] - ctx_single["score"]) < 1e-12
    assert flows.trace_is_complete(ctx_flow["agent_trace"])

    art = assembler.generate_artifact(ctx_flow, MODEL)
    assert art.agent_trace and len(art.agent_trace) == 4
    assert assembler.validate(art)["valid"] is True


# --------------------------------------------------------------------------
# 4. Merkle selective disclosure
# --------------------------------------------------------------------------

def test_disclosure_roundtrip_every_field():
    ctx, art = _artifact_for(_reject_case())
    payload = art.signing_payload()
    for field in payload:
        if field in ("merkle_root", "merkle_root_signature"):
            continue
        d = assembler.disclose(art, field)
        assert assembler.verify_disclosure(d), field


def test_disclosure_tamper_fails():
    ctx, art = _artifact_for(_reject_case())
    d = assembler.disclose(art, "decision")
    d["value"] = "approved"  # forge the outcome
    assert assembler.verify_disclosure(d) is False


def test_merkle_root_checked_by_validate():
    ctx, art = _artifact_for(_reject_case())
    assert assembler.validate(art)["merkle_root_valid"] is True


# --------------------------------------------------------------------------
# 5. Second use case — card-limit change through the same pipeline
# --------------------------------------------------------------------------

def _card_reject_case():
    # limit_multiple = 240000/50000 = 4.8 > 3.0 cap -> rejected, but recoverable
    # (reducing the requested limit or raising documented income flips it).
    return {
        "monthly_income": 50000.0, "requested_limit": 240000.0,
        "utilization_pct": 0.40, "cibil_score": 730.0,
        "account_age_months": 30.0,
    }


def test_card_limit_end_to_end():
    ctx = decision_mod.decide(_card_reject_case(), CARD_MODEL, CARD_LIMIT)
    assert ctx["decision"] == "rejected"  # limit_multiple 4.8 > 3.0 cap
    art = assembler.generate_artifact(ctx, CARD_MODEL, subject_ref="card_cust_1")
    assert art.use_case_id == "card_limit_change_v1"
    assert assembler.validate(art)["valid"] is True
    assert art.minimal_counterfactuals, "card rejection must carry counterfactuals"


def test_card_limit_redecision_sound():
    ctx = decision_mod.decide(_card_reject_case(), CARD_MODEL, CARD_LIMIT)
    art = assembler.generate_artifact(ctx, CARD_MODEL, subject_ref="card_cust_1")
    cf = art.model_dump()["minimal_counterfactuals"][0]
    changes = [{"feature": ch["feature"], "to": ch["to"]} for ch in cf["changes"]]
    out = redecide(art, changes)
    assert out["model_invoked"] is False
    assert out["result"] == "approved"
    x_prime = dict(art.inputs)
    for ch in changes:
        x_prime[ch["feature"]] = ch["to"]
    assert decision_mod.oracle_decision(x_prime, CARD_MODEL, CARD_LIMIT) == "approved"


def test_card_limit_no_unsound_auto_decisions():
    rng = random.Random(21)
    ctx = decision_mod.decide(_card_reject_case(), CARD_MODEL, CARD_LIMIT)
    art = assembler.generate_artifact(ctx, CARD_MODEL, subject_ref="card_cust_1")
    for _ in range(300):
        f = rng.choice(list(art.monotone_features))
        changes = [{"feature": f, "to": round(art.inputs[f] * rng.uniform(0.3, 1.7), 6)}]
        out = redecide(art, changes)
        if out["result"] in ("approved", "rejected", "manual_review"):
            x_prime = dict(art.inputs)
            x_prime[f] = changes[0]["to"]
            assert decision_mod.oracle_decision(x_prime, CARD_MODEL, CARD_LIMIT) == out["result"]


# --------------------------------------------------------------------------
# 6. Cutoff-free artifact purity (IEEE-track review V5, item 2) — the shipped
#    band+box artifact must carry no raw score, no score certificates, and no
#    numeric decision_cutoffs; that omission IS the leakage-minimality claim
#    (Thm. leak, paper/main.tex sec:leakage). This was previously true only by
#    construction at one eval-script call site with no test to catch a
#    regression; assembler.to_cutoff_free_artifact/assert_cutoff_free are now
#    the single source of truth and this test is the guard.
# --------------------------------------------------------------------------

def test_band_box_artifact_has_no_cutoff_bearing_fields():
    ctx, art = _artifact_for(_reject_case())
    base = art.model_dump()
    assert base.get("score_certificates")          # sanity: base artifact HAS them
    assert base.get("decision_cutoffs")
    band_certs = [{"cert_id": "b0", "point": {"cibil_score": 720.0}, "band": 2}]
    box_certs = [{"cert_id": "box0", "box": {"cibil_score": [700.0, 740.0]}, "band": 2}]
    clean = assembler.to_cutoff_free_artifact(base, band_certs, box_certs)
    assembler.assert_cutoff_free(clean)             # must not raise
    for field in assembler.CUTOFF_BEARING_FIELDS:
        assert clean.get(field) is None
    assert clean["band_certificates"] == band_certs
    assert clean["box_certificates"] == box_certs
    assert clean["signature"] and clean["signature"] != base["signature"]


def test_assert_cutoff_free_catches_a_leaked_field():
    """Regression guard: if a future edit stops stripping a field, the purity
    check must fail loudly instead of silently shipping a contaminated artifact."""
    ctx, art = _artifact_for(_reject_case())
    contaminated = dict(art.model_dump())
    contaminated["band_certificates"] = []
    contaminated["box_certificates"] = []
    # score_certificates / decision_cutoffs deliberately left in place.
    try:
        assembler.assert_cutoff_free(contaminated)
        assert False, "expected AssemblyRefused when a cutoff-bearing field survives"
    except assembler.AssemblyRefused:
        pass


# --------------------------------------------------------------------------
# 7. Cutoff-free runtime (external review, item 1). The claim "the artifact
#    is cutoff-free" is only meaningful if a runtime path exists that reads no
#    threshold at all — not from the artifact and not from the manifest.
#    redecide() is permissive and falls back to manifest cutoffs for raw-score
#    artifacts; redecide_cutoff_free() refuses them outright. The decisive test
#    is the last one: with the manifest's cutoffs made unreadable, decisions
#    must be unchanged.
# --------------------------------------------------------------------------

def _band_box_artifact():
    """A cutoff-free artifact built the way the eval script builds them."""
    from regcontest import placement
    ctx, art = _artifact_for(_reject_case())
    base = art.model_dump()
    cutoffs = base["decision_cutoffs"]
    bands = [{"cert_id": c["cert_id"], "point": c["point"],
              "band": placement.band_of(c["score"], cutoffs)}
             for c in base["score_certificates"]]
    return assembler.to_cutoff_free_artifact(base, bands, [])


def test_cutoff_free_runtime_refuses_cutoff_bearing_artifact():
    from regcontest.redecision import redecide_cutoff_free, CutoffBearingArtifact
    ctx, art = _artifact_for(_reject_case())
    raw = art.model_dump()
    assert raw.get("decision_cutoffs"), "sanity: the v0.2 artifact does carry cutoffs"
    try:
        redecide_cutoff_free(raw, [{"feature": "cibil_score", "to": 800.0}])
        assert False, "expected CutoffBearingArtifact on a raw-score artifact"
    except CutoffBearingArtifact:
        pass


def test_cutoff_free_runtime_decides_from_bands():
    from regcontest.redecision import redecide_cutoff_free
    art = _band_box_artifact()
    cf = art["minimal_counterfactuals"][0]
    changes = [{"feature": c["feature"], "to": c["to"]} for c in cf["changes"]]
    out = redecide_cutoff_free(art, changes)
    assert out["model_invoked"] is False
    assert out["result"] in ("approved", "rejected", "manual_review", "escalated")


def test_cutoff_free_decisions_survive_manifest_cutoff_removal(monkeypatch):
    """The property the 'cutoff-free' claim actually rests on.

    Make the manifest's numeric cutoffs unreadable, then replay a battery of
    contestations through the cutoff-free path. If any decision changes — or if
    anything raises — the runtime was consulting a threshold it should not have.
    """
    import random
    from regcontest.redecision import redecide_cutoff_free
    from regcontest.manifests import PERSONAL_LOAN

    art = _band_box_artifact()
    rng = random.Random(4242)
    battery = []
    for _ in range(200):
        f = rng.choice(list(art["monotone_features"]))
        battery.append([{"feature": f,
                         "to": round(art["inputs"][f] * rng.uniform(0.4, 1.8), 6)}])

    before = [redecide_cutoff_free(art, ch)["result"] for ch in battery]

    class _Poisoned:
        """Reading a cutoff off the manifest now fails loudly."""
        def __getattr__(self, name):
            if name in ("approve_cutoff", "review_cutoff"):
                raise AssertionError(
                    f"cutoff-free path read manifest.{name} — not cutoff-free")
            return getattr(PERSONAL_LOAN, name)

    monkeypatch.setitem(__import__("regcontest.redecision", fromlist=["REGISTRY"]).REGISTRY,
                        art["manifest_version"], _Poisoned())
    after = [redecide_cutoff_free(art, ch)["result"] for ch in battery]

    assert before == after, "decisions changed when manifest cutoffs were removed"
    assert any(r != "escalated" for r in after), "battery decided nothing; test is vacuous"
