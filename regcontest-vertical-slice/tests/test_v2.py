"""v2 tests — the zero-knowledge layer and the v2 API surface.

Sections:
  0. v1 regression — the existing surface is untouched by the v2 mount.
  1. Group parameters — verified, not trusted.
  2. ZK completeness — honest prover always convinces the verifier.
  3. ZK soundness — forged, tampered, replayed and over-coarsened proofs fail.
  4. ZK disclosure — contested values really are absent from the wire format.
  5. Quantisation — rounding is conservative in the safe direction.
  6. v2 endpoints — every ESA item the v2 journey claims to demonstrate.
  7. Cost — the measured price of zero knowledge, reported not hidden.
"""

import copy
import json
import os
import sys
import warnings

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

warnings.filterwarnings("ignore")

from fastapi.testclient import TestClient                       # noqa: E402

from regcontest import zkp                                      # noqa: E402
from regcontest.manifests import PERSONAL_LOAN                  # noqa: E402
from regcontest.service import app                              # noqa: E402

CLIENT = TestClient(app)

DIRS = dict(PERSONAL_LOAN.monotone_directions)
CUTOFFS = {"approve": PERSONAL_LOAN.approve_cutoff, "review": PERSONAL_LOAN.review_cutoff}
CERT = {
    "cert_id": "cert_test",
    "point": {"monthly_income": 62000.0, "existing_emi_monthly": 11000.0,
              "requested_emi": 12000.0, "cibil_score": 706.0,
              "employment_tenure_months": 28.0},
    "score": 0.71,
}
X_PRIME = {"monthly_income": 64000.0, "existing_emi_monthly": 9000.0,
           "requested_emi": 12000.0, "cibil_score": 712.0,
           "employment_tenure_months": 30.0}


@pytest.fixture(scope="module")
def proof():
    """One honest proof, reused across the tamper tests (each costs ~0.7 s)."""
    return zkp.prove_dominance(X_PRIME, CERT, DIRS, CUTOFFS, "uc-personal-loan-v1", "dec_t")


@pytest.fixture(scope="module")
def decided():
    """A live rejected persona with certificates, via the v2 flow route."""
    r = CLIENT.post("/v2/demo/personas/priya/decide")
    assert r.status_code == 200
    d = r.json()
    assert d["decision"] == "rejected", "demo persona must be adverse to have certificates"
    cfs = d["artifact"]["minimal_counterfactuals"]
    changes = [{"feature": c["feature"], "to": c["to"]} for c in cfs[0]["changes"]]
    return d["artifact"]["decision_id"], changes


# ------------------------------------------------- 0. v1 regression ---------


def test_v1_surface_unchanged():
    """Mounting the v2 router must not alter any v1 route."""
    assert CLIENT.get("/v1/demo/journey").json()["steps"][0]["key"] == "apply"
    assert len(CLIENT.get("/v1/demo/journey").json()["steps"]) == 8
    r = CLIENT.post("/v1/demo/personas/priya/decide")
    assert r.status_code == 200 and r.json()["decision"] == "rejected"
    assert CLIENT.get("/v1/demo/bank").json()["bank"]["short_name"] == "Meridian"


# ------------------------------------------------- 1. group parameters ------


def test_group_parameters_verify():
    c = zkp.selftest_group()
    assert c["q_prime"] and c["p_prime"]
    assert c["q_divides_p_minus_1"]
    assert c["g_order_q"] and c["h_order_q"]
    assert c["p_bits"] == 2048 and c["q_bits"] == 256


def test_generators_are_distinct_and_nontrivial():
    assert zkp._G != zkp._H and zkp._H != 1


# ------------------------------------------------- 2. completeness ----------


def test_honest_proof_verifies(proof):
    out = zkp.verify_dominance(proof)
    assert out["ok"], out["reasons"]
    assert out["n_range_bits"] == proof["n_range_bits"]


def test_verifier_needs_no_artifact_or_model(proof):
    """Verification runs on the proof alone — round-trip it through JSON to be sure."""
    wire = json.loads(json.dumps(proof))
    assert zkp.verify_dominance(wire)["ok"]


def test_equality_still_dominates():
    """x' == cert is dominance (slack 0) and must remain provable."""
    p = zkp.prove_dominance(dict(CERT["point"]), CERT, DIRS, CUTOFFS, "m", "d")
    assert zkp.verify_dominance(p)["ok"]


# ------------------------------------------------- 3. soundness -------------


def test_non_dominating_point_cannot_be_proved():
    bad = dict(X_PRIME)
    bad["cibil_score"] = 690.0                      # below the certificate
    with pytest.raises(ValueError, match="does not dominate"):
        zkp.prove_dominance(bad, CERT, DIRS, CUTOFFS, "m", "d")


def test_certificate_below_cutoff_refused():
    weak = dict(CERT, score=0.10)
    with pytest.raises(ValueError, match="approve cutoff"):
        zkp.prove_dominance(X_PRIME, weak, DIRS, CUTOFFS, "m", "d")


def test_tampered_commitment_fails(proof):
    t = copy.deepcopy(proof)
    blk = t["per_feature"]["cibil_score"]
    blk["slack_commitment"] = str(int(blk["slack_commitment"]) + 1)
    assert not zkp.verify_dominance(t)["ok"]


def test_forged_bit_response_fails(proof):
    t = copy.deepcopy(proof)
    t["per_feature"]["cibil_score"]["range_proof"]["bits"][0]["z0"] = "12345"
    assert not zkp.verify_dominance(t)["ok"]


def test_statement_tamper_fails(proof):
    """Raising the claimed certificate score must invalidate the transcript."""
    t = copy.deepcopy(proof)
    t["statement"]["cert_score"] = 0.99
    assert not zkp.verify_dominance(t)["ok"]


def test_dropped_feature_fails(proof):
    t = copy.deepcopy(proof)
    t["per_feature"].pop("monthly_income")
    out = zkp.verify_dominance(t)
    assert not out["ok"]
    assert any("monotone features" in r for r in out["reasons"])


def test_coarsened_unit_fails(proof):
    """A prover must not weaken the statement by declaring a coarser unit."""
    t = copy.deepcopy(proof)
    t["statement"]["units"]["monthly_income"] = 100000.0
    out = zkp.verify_dominance(t)
    assert not out["ok"]
    assert any("published unit" in r for r in out["reasons"])


def test_widened_width_fails(proof):
    t = copy.deepcopy(proof)
    t["statement"]["widths"]["cibil_score"] = 40
    assert not zkp.verify_dominance(t)["ok"]


def test_expected_statement_pinning(proof):
    """A verifier holding its own copy of the certificate detects substitution."""
    assert zkp.verify_dominance(proof, {"cert_id": CERT["cert_id"]})["ok"]
    out = zkp.verify_dominance(proof, {"cert_id": "some_other_cert"})
    assert not out["ok"]


def test_replay_against_another_decision_fails(proof):
    """A proof is bound to its decision_id; it cannot be reused elsewhere."""
    t = copy.deepcopy(proof)
    t["statement"]["decision_id"] = "dec_other"
    assert not zkp.verify_dominance(t)["ok"]


def test_malformed_proof_is_rejected_not_crashed():
    for junk in ({}, {"statement": {}}, {"statement": {"directions": {}}, "scheme": "x"}):
        out = zkp.verify_dominance(junk)
        assert out["ok"] is False


# ------------------------------------------------- 4. disclosure ------------


def _leaves(obj, path=""):
    """Every scalar leaf of a nested JSON structure, with its path."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _leaves(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _leaves(v, f"{path}[{i}]")
    else:
        yield path, obj


def test_contested_values_absent_from_the_wire(proof):
    """The whole point: x' must not appear anywhere in the serialised proof.

    Checked structurally, over JSON leaves. A substring scan of the raw text is
    NOT a valid test here: group elements are ~617-digit decimals, so any short
    numeric string occurs inside one by coincidence.

    The certificate point IS in the statement by design (see ZK_SCOPE), so this
    asserts on the values that differ between x' and the certificate — exactly
    the ones the proof is supposed to hide.
    """
    hidden = {f: v for f, v in X_PRIME.items() if v != CERT["point"][f]}
    assert hidden, "test needs at least one value that differs from the certificate"

    wire = json.loads(json.dumps(proof))
    for path, leaf in _leaves(wire):
        if path.startswith(".statement.cert_point"):
            continue                                  # revealed by design
        if isinstance(leaf, bool) or leaf is None:
            continue
        # Group elements and challenges are hundreds of bits wide; they cannot
        # be a feature value, and float() would overflow on them.
        if isinstance(leaf, int) and leaf.bit_length() > 64:
            continue
        for feature, value in hidden.items():
            if isinstance(leaf, (int, float)):
                assert float(leaf) != float(value), f"{feature} leaked at {path}"
            elif isinstance(leaf, str):
                assert leaf not in (str(value), str(int(value)), f"{value:.1f}"), \
                    f"{feature} leaked at {path}"


def test_disclosure_accounting_is_explicit(proof):
    out = zkp.verify_dominance(proof)
    assert set(out["hidden_contested_values"]) == set(DIRS)
    assert set(out["revealed_by_statement"]) == set(DIRS)   # the cert point, disclosed


def test_proof_is_randomised():
    """Two proofs of the same statement differ — commitments are freshly blinded."""
    a = zkp.prove_dominance(X_PRIME, CERT, DIRS, CUTOFFS, "m", "d")
    b = zkp.prove_dominance(X_PRIME, CERT, DIRS, CUTOFFS, "m", "d")
    assert a["per_feature"]["cibil_score"]["slack_commitment"] != \
        b["per_feature"]["cibil_score"]["slack_commitment"]
    assert zkp.verify_dominance(a)["ok"] and zkp.verify_dominance(b)["ok"]


# ------------------------------------------------- 5. quantisation ----------


@pytest.mark.parametrize("xv,cv,direction,feature", [
    (62000.0, 61999.0, +1, "monthly_income"),      # sub-unit gain
    (9000.0, 9001.0, -1, "existing_emi_monthly"),  # sub-unit reduction
    (706.4, 706.0, +1, "cibil_score"),
])
def test_quantisation_never_certifies_a_non_dominating_point(xv, cv, direction, feature):
    """Rounding is allowed to lose a true dominance; it must never invent one."""
    slack = zkp.slack_units(xv, cv, direction, feature)
    real_dominates = (xv >= cv) if direction >= 0 else (xv <= cv)
    if slack >= 0:
        assert real_dominates, "quantisation certified a point that does not dominate"


def test_quantisation_is_conservative_on_random_points():
    import random
    rng = random.Random(20260816)
    for _ in range(3000):
        f = rng.choice(sorted(DIRS))
        d = DIRS[f]
        c = rng.uniform(0, 100000)
        x = c + rng.uniform(-500, 500)
        if zkp.slack_units(x, c, d, f) >= 0:
            assert (x >= c) if d >= 0 else (x <= c)


# ------------------------------------------------- 6. v2 endpoints ----------


def test_journey_covers_every_esa_item():
    j = CLIENT.get("/v2/demo/journey").json()
    covered = " ".join(j["esa_items_covered"])
    for item in ("Enlarge the re-decidable region", "drift detector", "Multi-agent",
                 "ZKP", "Second use case", "User study"):
        assert item in covered, f"v2 journey does not cover: {item}"
    assert j["open_gap_count"] >= 2


def test_model_card_reports_the_trade_off():
    m = CLIENT.get("/v2/demo/model").json()
    assert m["is_trained_ensemble"], "demo must run the trained monotone ensemble"
    assert m["n_trees"] and m["n_trees"] > 1
    models = {r["model"]: r for r in m["comparison_real"]["models"]}
    chosen = next(r for k, r in models.items() if "monotone" in k)
    uncon = next(r for k, r in models.items() if "unconstrained" in k)
    assert uncon["auc"] > chosen["auc"], "the reported trade-off must be real"


def test_region_enlargement_endpoint():
    r = CLIENT.get("/v2/demo/region").json()
    esc = r["escalation"]
    assert esc["witness"]["escalation_rate_pct"] > esc["certificates"]["escalation_rate_pct"]
    assert esc["witness"]["unsound_auto_decisions"] == 0
    assert esc["certificates"]["unsound_auto_decisions"] == 0


def test_multi_agent_flow_matches_single_pipeline():
    d = CLIENT.post("/v2/demo/personas/priya/decide").json()
    assert d["trace_complete"]
    assert d["flow_matches_single_pipeline"]
    assert [a["agent_id"] for a in d["agent_trace"]] == [
        "agent_intake", "agent_policy", "agent_scoring", "agent_adjudication"]


@pytest.mark.parametrize("scenario,expected_finding", [
    ("policy_bundle", "policy_bundle_drift"),
    ("clause_threshold", "clause_threshold_drift"),
    ("model", "model_drift"),
])
def test_drift_blocks_stale_replay(decided, scenario, expected_finding):
    did, changes = decided
    r = CLIENT.post("/v2/demo/drift", json={
        "decision_id": did, "proposed_changes": changes, "scenario": scenario}).json()
    assert r["under_current_policy"]["result"] == "approved"
    assert r["under_drifted_policy"]["result"] == "escalated"
    assert r["blocked"]
    assert r["drift_grade"] == "stale"
    assert expected_finding in r["findings"], r["findings"]


def test_model_drift_is_version_identity_not_statistical(decided):
    """The scorer is retrained; the policy bundle is untouched.

    Guards the distinction the term invites confusion about: this detects that
    the deployed model is no longer the one that issued the certificates. It is
    NOT distribution or concept drift, and the response says so.
    """
    did, changes = decided
    r = CLIENT.post("/v2/demo/drift", json={
        "decision_id": did, "proposed_changes": changes, "scenario": "model"}).json()
    assert r["findings"] == ["model_drift"], \
        "the model scenario must not also trip a policy finding"
    assert r["artifact_model_version"] != r["current_model_version"]
    assert "NOT implemented" in r["what_model_drift_means"]


def test_zk_endpoints_round_trip(decided):
    did, changes = decided
    p = CLIENT.post("/v2/zk/prove", json={
        "decision_id": did, "proposed_changes": changes})
    assert p.status_code == 200, p.text
    body = p.json()
    v = CLIENT.post("/v2/zk/verify", json={"proof": body["proof"]}).json()
    assert v["ok"] and v["implies_redecision"] == "approved"
    assert body["certificate_disclosure"] is not None


def test_zk_refuses_when_there_is_nothing_true_to_prove(decided):
    """A contest too small to dominate any approving certificate yields no proof."""
    did, _ = decided
    r = CLIENT.post("/v2/zk/prove", json={
        "decision_id": did,
        "proposed_changes": [{"feature": "existing_emi_monthly", "to": 13500}]})
    assert r.status_code == 409
    assert "nothing true to prove" in r.json()["detail"]


def test_zk_agrees_with_the_plain_runtime(decided):
    """The ZK path and the ordinary re-decision must never disagree."""
    did, changes = decided
    plain = CLIENT.post("/v1/contest", json={
        "decision_id": did, "proposed_changes": changes}).json()
    zk = CLIENT.post("/v2/zk/prove", json={
        "decision_id": did, "proposed_changes": changes}).json()
    v = CLIENT.post("/v2/zk/verify", json={"proof": zk["proof"]}).json()
    assert plain["result"] == v["implies_redecision"] == "approved"


def test_second_use_case_runs_the_same_pipeline():
    s = CLIENT.get("/v2/demo/second-use-case").json()
    assert s["use_case_id"] == "card_limit_change_v1"
    assert s["decision"] == "rejected"
    assert s["counterfactuals"], "card case must offer recourse"
    assert s["contest"]["result"] == "approved"
    assert s["contest"]["model_invoked"] is False
    assert all(s["validation"].values())


def test_gaps_endpoint_names_the_unfinished_work():
    g = CLIENT.get("/v2/demo/gaps").json()
    items = {x["item"]: x for x in g["open_gaps"]}
    assert "User study (E7)" in items
    assert items["User study (E7)"]["status"] == "not_run"
    assert "Real-bank integration" in items
    # The ZK scope must keep stating what it does not hide.
    assert g["zk_scope"]["still_reveals"]
    assert any("learns nothing" in c for c in g["zk_scope"]["does_not_claim"])


# ------------------------------------- 8. schema v2 / committed mode --------


@pytest.fixture(scope="module")
def committed():
    """A live artifact-2.0 decision plus the pieces a committed proof needs."""
    from regcontest import assembler, decision as decision_mod, zkp as _z
    from regcontest.certificates import _dominates
    from regcontest.model import load_model

    ctx = decision_mod.decide({
        "monthly_income": 62000.0, "existing_emi_monthly": 14000.0,
        "requested_emi": 12000.0, "cibil_score": 706.0,
        "employment_tenure_months": 28.0}, load_model())
    art = assembler.generate_artifact(ctx, load_model())
    a = art.model_dump()

    dirs, cutoffs = a["monotone_features"], a["decision_cutoffs"]
    x_prime = dict(a["inputs"])
    for ch in a["minimal_counterfactuals"][0]["changes"]:
        x_prime[ch["feature"]] = float(ch["to"])

    certs = {c["cert_id"]: c for c in a["score_certificates"]}
    blocks = {c["cert_id"]: c for c in a["certificate_commitments"]}
    usable = [k for k, c in certs.items()
              if c["score"] >= cutoffs["approve"] and _dominates(x_prime, c["point"], dirs)]
    cid = max(usable, key=lambda k: certs[k]["score"])

    openings = _z.certificate_openings(certs[cid], dirs, a["decision_id"])
    proof = _z.prove_dominance_committed(
        x_prime, blocks[cid], blocks[cid]["commitments"], openings,
        dirs, cutoffs, a["manifest_version"], a["decision_id"])
    return {"artifact": a, "proof": proof, "dirs": dirs, "cid": cid,
            "openings": openings, "blocks": blocks, "certs": certs,
            "cutoffs": cutoffs, "x_prime": x_prime}


def test_artifact_is_schema_v2(committed):
    a = committed["artifact"]
    assert a["artifact_version"] == "2.0"
    assert a["certificate_commitments"], "schema v2 must publish certificate commitments"
    assert len(a["certificate_commitments"]) == len(a["score_certificates"])
    for blk in a["certificate_commitments"]:
        assert set(blk["commitments"]) == set(a["monotone_features"])


def test_schema_v2_artifact_still_validates(committed):
    """Adding a Merkle leaf must not break the signature or the root."""
    from regcontest import assembler
    from regcontest.schema import Artifact
    art = Artifact(**committed["artifact"])
    assert all(assembler.validate(art).values())


def test_commitments_are_disclosable_and_forgery_fails(committed):
    """The commitments leaf is what the ombudsman actually receives."""
    from regcontest import assembler
    from regcontest.schema import Artifact
    art = Artifact(**committed["artifact"])
    d = assembler.disclose(art, "certificate_commitments")
    assert assembler.verify_disclosure(d)
    d["value"] = [{"cert_id": "forged", "score": 1.0, "commitments": {}}]
    assert not assembler.verify_disclosure(d)


def test_committed_proof_verifies(committed):
    out = zkp.verify_dominance_committed(committed["proof"])
    assert out["ok"], out["reasons"]


def test_committed_statement_hides_the_certificate_point(committed):
    """The whole reason schema v2 exists."""
    stmt = committed["proof"]["statement"]
    assert "cert_point" not in stmt
    out = zkp.verify_dominance_committed(committed["proof"])
    assert out["revealed_by_statement"] == []


def test_committed_proof_leaks_no_applicant_value(committed):
    """Neither the contested vector NOR the certificate point may appear."""
    a, proof = committed["artifact"], committed["proof"]
    secret = set()
    for v in committed["x_prime"].values():
        secret.add(float(v))
    for v in committed["certs"][committed["cid"]]["point"].values():
        secret.add(float(v))
    for v in a["inputs"].values():
        secret.add(float(v))

    wire = json.loads(json.dumps(proof))
    for path, leaf in _leaves(wire):
        if isinstance(leaf, bool) or leaf is None:
            continue
        if isinstance(leaf, int) and leaf.bit_length() > 64:
            continue                                  # group element
        if isinstance(leaf, (int, float)):
            assert float(leaf) not in secret, f"applicant value leaked at {path}"


@pytest.mark.parametrize("mutate", ["contested_commitment", "cert_commitment"])
def test_committed_mode_rejects_tampering(committed, mutate):
    t = copy.deepcopy(committed["proof"])
    f = sorted(committed["dirs"])[0]
    if mutate == "contested_commitment":
        blk = t["per_feature"][f]
        blk["contested_commitment"] = str(int(blk["contested_commitment"]) + 1)
    else:
        cc = t["statement"]["cert_commitments"]
        cc[f] = str(int(cc[f]) + 1)
    assert not zkp.verify_dominance_committed(t)["ok"]


def test_committed_mode_refuses_non_dominating_point(committed):
    from regcontest import zkp as _z
    bad = dict(committed["x_prime"])
    bad["cibil_score"] = 600.0
    with pytest.raises(ValueError, match="does not dominate"):
        _z.prove_dominance_committed(
            bad, committed["blocks"][committed["cid"]],
            committed["blocks"][committed["cid"]]["commitments"], committed["openings"],
            committed["dirs"], committed["cutoffs"], "m", "d")


def test_mismatched_opening_is_caught(committed):
    """A wrong opening must fail loudly rather than produce a bad proof."""
    from regcontest import zkp as _z
    bogus = {f: {"value": o["value"], "blinding": (o["blinding"] + 1) % zkp._Q}
             for f, o in committed["openings"].items()}
    with pytest.raises(ValueError, match="does not match the published commitment"):
        _z.prove_dominance_committed(
            committed["x_prime"], committed["blocks"][committed["cid"]],
            committed["blocks"][committed["cid"]]["commitments"], bogus,
            committed["dirs"], committed["cutoffs"], "m", "d")


def test_service_uses_committed_mode(decided):
    """Freshly issued artifacts are schema v2, so the API must pick committed mode."""
    did, changes = decided
    built = CLIENT.post("/v2/zk/prove", json={
        "decision_id": did, "proposed_changes": changes}).json()
    assert built["mode"] == "committed"
    assert built["disclosed_leaf"] == "certificate_commitments"
    assert built["certificate_point_revealed"] is None
    v = CLIENT.post("/v2/zk/verify", json={"proof": built["proof"]}).json()
    assert v["ok"] and v["mode"] == "committed"
    assert v["implies_redecision"] == "approved"


# ------------------------------------- 9. per-step evidence -----------------


def test_every_step_carries_evidence():
    steps = CLIENT.get("/v2/demo/journey").json()["steps"]
    assert len(steps) == 14
    for s in steps:
        ev = s.get("evidence")
        assert ev, f"step '{s['key']}' has no evidence block"
        for field in ("claim", "verified_by", "mechanism", "for_bank", "for_customer"):
            assert ev.get(field), f"step '{s['key']}' is missing '{field}'"


def test_evidence_points_at_something_checkable():
    """`verified_by` must name a test, a committed run, or a code gate."""
    steps = CLIENT.get("/v2/demo/journey").json()["steps"]
    anchors = ("test_", "eval_results.json", "eval_recourse_results.json",
               "model_comparison_real.json", "tests/", "OPEN_GAPS",
               "assembler.validate", "derivation.is_input_complete")
    for s in steps:
        vb = s["evidence"]["verified_by"]
        assert any(x in vb for x in anchors), \
            f"step '{s['key']}' cites no checkable source: {vb[:80]}"


# ------------------------------------------------- 7. cost ------------------


def test_zk_cost_is_measured_and_reported(decided):
    """Zero knowledge is ~1000x the plain re-decision. Report it, don't hide it."""
    did, changes = decided
    plain = CLIENT.post("/v1/contest", json={
        "decision_id": did, "proposed_changes": changes}).json()
    zk = CLIENT.post("/v2/zk/prove", json={
        "decision_id": did, "proposed_changes": changes}).json()
    v = CLIENT.post("/v2/zk/verify", json={"proof": zk["proof"]}).json()

    assert plain["latency_ms"] < 50
    assert zk["proof"]["prove_ms"] > plain["latency_ms"]
    assert v["verify_ms"] > 0
    print(f"\n  plain re-decision {plain['latency_ms']:.3f} ms | "
          f"ZK prove {zk['proof']['prove_ms']:.0f} ms | "
          f"verify {v['verify_ms']:.0f} ms | {zk['size_bytes'] / 1024:.0f} KiB")
