"""Tests for the final-review demo server.

Run from the repository root (or anywhere):

    python -m pytest RegContest-Final-Review/demo/tests -q

They exercise the demo API end to end through FastAPI's TestClient, which needs
``httpx``; when httpx is not installed the module is skipped (the launcher's
``--check`` covers the same story without it).
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

pytest.importorskip("httpx")

SERVER_DIR = Path(__file__).resolve().parents[1] / "server"
sys.path.insert(0, str(SERVER_DIR))

import demo_server  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

PRIYA = {"monthly_income": 62000, "existing_emi_monthly": 14000, "requested_emi": 12000,
         "cibil_score": 706, "employment_tenure_months": 28}


@pytest.fixture()
def client():
    c = TestClient(demo_server.app)
    c.post("/demo/api/reset")
    yield c
    c.post("/demo/api/reset")


def _apply(client, application=None, name="Priya Nair", persona="priya"):
    r = client.post("/demo/api/apply", json={"application": application or PRIYA,
                                             "applicant": {"name": name, "persona_id": persona}})
    assert r.status_code == 200, r.text
    return r.json()


def test_bootstrap_describes_the_demo(client):
    b = client.get("/demo/api/bootstrap").json()
    assert b["mode"] == "live"
    assert {p["id"] for p in b["personas"]} >= {"priya", "arjun", "farah", "vikram"}
    assert [f["feature"] for f in b["form_fields"]] == list(PRIYA)
    assert b["policy"]["foir_cap"] == pytest.approx(0.50)
    assert b["policy"]["is_shipped_policy"] is True


def test_apply_runs_the_real_pipeline_and_counts_model_calls(client):
    d = _apply(client)
    assert d["decision"] == "rejected"
    assert d["validation"]["valid"] is True
    assert d["features"]["foir"] == pytest.approx(26000 / 62000, abs=1e-6)
    stages = {s["id"]: s for s in d["pipeline"]["stages"]}
    assert list(stages)[:4] == ["intake", "policy", "scoring", "adjudication"]
    assert stages["scoring"]["model_calls"] == 1
    assert stages["counterfactuals"]["model_calls"] > 0
    assert stages["certificates"]["model_calls"] > 0
    calls = d["pipeline"]["model_calls"]
    assert calls["total"] == sum(calls["by_stage"].values())
    assert calls["total"] > 1
    assert all(s["status"] == "done" for s in d["pipeline"]["stages"])
    # the artifact is visible to the slice's own, unmodified API
    assert client.get("/v1/artifacts/%s" % d["decision_id"]).status_code == 200


def test_approved_application_skips_adverse_only_stages(client):
    arjun = {"monthly_income": 145000, "existing_emi_monthly": 6000, "requested_emi": 14000,
             "cibil_score": 795, "employment_tenure_months": 96}
    d = _apply(client, arjun, "Arjun Mehta", "arjun")
    assert d["decision"] == "approved"
    stages = {s["id"]: s for s in d["pipeline"]["stages"]}
    assert stages["counterfactuals"]["status"] == "skipped"
    assert stages["certificates"]["status"] == "skipped"
    assert d["pipeline"]["model_calls"]["total"] == 1


def test_contest_is_redecided_from_the_artifact_without_the_model(client):
    d = _apply(client)
    cf = d["artifact"]["minimal_counterfactuals"][0]["changes"][0]
    r = client.post("/demo/api/contest", json={
        "decision_id": d["decision_id"],
        "proposed_changes": [{"feature": cf["feature"], "to": cf["to"]}],
        "evidence": {"type": "emi_closure_letter"}}).json()
    assert r["result"] == "approved"
    assert r["model_invoked"] is False
    assert r["model_calls"] == 0
    assert [c["status"] for c in r["checks"]] == ["pass"] * 5
    assert r["checks"][-1]["decides"] == "approved"
    assert r["proposed_changes"][0]["from"] == pytest.approx(14000)


def test_unprovable_contest_escalates_and_officer_reassessment_calls_the_model(client):
    d = _apply(client)
    change = [{"feature": "cibil_score", "to": 760}]
    r = client.post("/demo/api/contest", json={"decision_id": d["decision_id"],
                                               "proposed_changes": change}).json()
    assert r["result"] == "escalated"
    assert r["model_calls"] == 0
    assert r["checks"][-1]["status"] == "fail"
    assert all(c["decides"] is None for c in r["checks"])

    n = client.post("/demo/api/reassess", json={"decision_id": d["decision_id"],
                                                "proposed_changes": change}).json()
    assert n["model_invoked"] is True
    assert n["pipeline"]["model_calls"]["total"] >= 1
    assert n["supersedes"] == d["decision_id"]
    assert n["decision_id"] != d["decision_id"]
    assert n["application"]["cibil_score"] == pytest.approx(760)
    assert n["validation"]["valid"] is True


def test_sound_rejections_from_the_artifact(client):
    d = _apply(client)
    # still over the hard cap -> rejected by policy, analytically
    r = client.post("/demo/api/contest", json={
        "decision_id": d["decision_id"],
        "proposed_changes": [{"feature": "requested_emi", "to": 18000}]}).json()
    assert r["result"] == "rejected" and r["model_calls"] == 0
    policy = [c for c in r["checks"] if c["id"] == "policy"][0]
    assert policy["status"] == "fail" and policy["decides"] == "rejected"
    # a raise that is provably not enough -> rejected by the certificate upper bound
    r = client.post("/demo/api/contest", json={
        "decision_id": d["decision_id"],
        "proposed_changes": [{"feature": "monthly_income", "to": 70000}]}).json()
    assert r["result"] == "rejected" and r["model_calls"] == 0
    assert r["checks"][-1]["decides"] == "rejected"


def test_feature_outside_the_region_escalates(client):
    d = _apply(client)
    r = client.post("/demo/api/contest", json={
        "decision_id": d["decision_id"],
        "proposed_changes": [{"feature": "loan_purpose", "to": 1}]}).json()
    assert r["result"] == "escalated"
    region = [c for c in r["checks"] if c["id"] == "region"][0]
    assert region["status"] == "fail"


def test_policy_change_makes_old_artifacts_stale_and_is_reversible(client):
    d = _apply(client)
    cf = d["artifact"]["minimal_counterfactuals"][0]["changes"][0]
    body = {"decision_id": d["decision_id"],
            "proposed_changes": [{"feature": cf["feature"], "to": cf["to"]}]}
    assert client.post("/demo/api/contest", json=body).json()["result"] == "approved"

    p = client.post("/demo/api/policy", json={"foir_cap": 0.40}).json()
    assert p["is_shipped_policy"] is False
    assert [s["decision_id"] for s in p["stale_artifacts"]] == [d["decision_id"]]

    stale = client.post("/demo/api/contest", json=body).json()
    assert stale["result"] == "escalated" and "stale" in stale["reason"]
    drift = [c for c in stale["checks"] if c["id"] == "drift"][0]
    assert drift["status"] == "fail"
    assert [c["status"] for c in stale["checks"][2:]] == ["skipped"] * 3

    # a NEW application is decided under the tightened policy and is bound to it
    fresh = _apply(client)
    assert fresh["artifact"]["bound_policy_clauses"][0]["threshold"] == pytest.approx(0.40)
    assert fresh["decision_id"] != d["decision_id"]

    p = client.post("/demo/api/policy", json={"foir_cap": 0.50}).json()
    assert p["is_shipped_policy"] is True
    assert client.post("/demo/api/contest", json=body).json()["result"] == "approved"
    assert client.post("/demo/api/policy", json={"foir_cap": 5}).status_code == 422


def test_auditor_verification_detects_tampering(client):
    d = _apply(client)
    ok = client.post("/demo/api/verify", json={"artifact": d["artifact"]}).json()
    assert ok["valid"] is True and ok["matches_stored_copy"] is True
    assert len(ok["rbi6"]) == 5 and all(row["satisfied"] for row in ok["rbi6"])

    forged = copy.deepcopy(d["artifact"])
    forged["decision"] = "approved"
    bad = client.post("/demo/api/verify", json={"artifact": forged}).json()
    assert bad["valid"] is False
    assert bad["signature_valid"] is False and bad["merkle_root_valid"] is False
    assert bad["matches_stored_copy"] is False
    assert client.post("/demo/api/verify", json={"artifact": {"decision": "x"}}).status_code == 422


def test_selective_disclosure_and_forgery(client):
    d = _apply(client)
    dis = client.get("/demo/api/disclose/%s/decision" % d["decision_id"]).json()
    assert dis["value"] == "rejected" and len(dis["proof"]) > 0
    good = client.post("/demo/api/verify-disclosure", json={"disclosure": dis}).json()
    assert good == dict(good, valid=True, root_signature_valid=True, inclusion_proof_valid=True)
    forged = dict(dis, value="approved")
    bad = client.post("/demo/api/verify-disclosure", json={"disclosure": forged}).json()
    assert bad["valid"] is False and bad["root_signature_valid"] is True
    assert client.get("/demo/api/disclose/%s/nope" % d["decision_id"]).status_code == 404


def _as_a_browser_would_send_it(obj):
    """JavaScript writes integral floats without the '.0' (14000.0 -> 14000)."""
    if isinstance(obj, float) and obj.is_integer():
        return int(obj)
    if isinstance(obj, dict):
        return {k: _as_a_browser_would_send_it(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_as_a_browser_would_send_it(v) for v in obj]
    return obj


def test_verification_survives_a_browser_round_trip_but_not_a_changed_number(client):
    d = _apply(client)
    through_js = _as_a_browser_would_send_it(d["artifact"])
    assert through_js["inputs"]["monthly_income"] == 62000
    assert isinstance(through_js["inputs"]["monthly_income"], int)
    ok = client.post("/demo/api/verify", json={"artifact": through_js}).json()
    assert ok["valid"] is True and ok["signature_valid"] is True and ok["merkle_root_valid"] is True

    raised = copy.deepcopy(through_js)
    raised["inputs"]["monthly_income"] = 72000
    bad = client.post("/demo/api/verify", json={"artifact": raised}).json()
    assert bad["valid"] is False and bad["signature_valid"] is False

    nudged = copy.deepcopy(through_js)
    nudged["minimal_counterfactuals"][0]["changes"][0]["to"] = 9801
    assert client.post("/demo/api/verify", json={"artifact": nudged}).json()["valid"] is False

    # a numeric field disclosed through the browser still verifies; a changed one does not
    dis = client.get("/demo/api/disclose/%s/inputs" % d["decision_id"]).json()
    sent = _as_a_browser_would_send_it(dis)
    assert client.post("/demo/api/verify-disclosure", json={"disclosure": sent}).json()["valid"] is True
    sent["value"]["monthly_income"] = 72000
    assert client.post("/demo/api/verify-disclosure", json={"disclosure": sent}).json()["valid"] is False


def test_zero_knowledge_proof_is_built_and_checked_on_the_server(client):
    d = _apply(client)
    body = {"decision_id": d["decision_id"],
            "proposed_changes": [{"feature": "existing_emi_monthly", "to": 9800}]}
    z = client.post("/demo/api/zk", json=body).json()
    assert z["verified"] is True and z["implies_redecision"] == "approved"
    assert z["forged_copy"]["verified"] is False
    assert z["plain_redecision"]["result"] == "approved"
    assert z["size_bytes"] > 10000 and z["prove_ms"] > z["plain_redecision"]["latency_ms"]
    assert "existing_emi_monthly" in z["hidden_contested_values"]

    # the summary must survive a browser: no integer beyond what JavaScript can hold
    def too_big(o):
        if isinstance(o, bool):
            return False
        if isinstance(o, int):
            return abs(o) > 2 ** 53
        if isinstance(o, dict):
            return any(too_big(v) for v in o.values())
        if isinstance(o, list):
            return any(too_big(v) for v in o)
        return False
    assert not too_big(z)

    # nothing true to prove for a change that no approving certificate covers
    nothing = client.post("/demo/api/zk", json={
        "decision_id": d["decision_id"],
        "proposed_changes": [{"feature": "cibil_score", "to": 760}]})
    assert nothing.status_code == 409


def test_validation_errors_are_readable(client):
    r = client.post("/demo/api/apply", json={"application": dict(PRIYA, cibil_score=1200)})
    assert r.status_code == 422 and "cibil_score" in r.json()["detail"]
    r = client.post("/demo/api/contest", json={"decision_id": "dec_missing", "proposed_changes": []})
    assert r.status_code == 404
    d = _apply(client)
    r = client.post("/demo/api/contest", json={"decision_id": d["decision_id"], "proposed_changes": []})
    assert r.status_code == 422


def test_committed_evidence_and_slice_api_are_served(client):
    e = client.get("/demo/api/evidence").json()
    assert e["region"]["escalation"]["certificates"]["unsound_auto_decisions"] == 0
    assert len(e["gaps"]["open_gaps"]) >= 3
    # the reference implementation's own routes still answer on the same origin
    r = client.post("/v1/decide", json=PRIYA)
    assert r.status_code == 200 and r.json()["decision"] == "rejected"
    assert client.get("/v1/demo/personas").status_code == 200
    assert client.get("/").status_code == 200


def test_reset_restores_a_clean_state(client):
    d = _apply(client)
    client.post("/demo/api/policy", json={"foir_cap": 0.40})
    out = client.post("/demo/api/reset").json()
    assert out["policy"]["is_shipped_policy"] is True and out["policy"]["issued_artifacts"] == 0
    assert client.get("/v1/artifacts/%s" % d["decision_id"]).status_code == 404


def test_self_check_passes():
    results = demo_server.self_check()
    assert results and all(r["ok"] for r in results), results
