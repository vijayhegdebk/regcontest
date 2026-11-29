"""Tests for the final-review demo server.

Run from the repository root (or anywhere):

    python -m pytest RegContest-Final-Review/demo/tests -q

They exercise the demo API end to end through FastAPI's TestClient, which needs
``httpx``; when httpx is not installed the module is skipped (the launcher's
``--check`` covers the same story without it).
"""

from __future__ import annotations

import copy
import json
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
# A weak applicant: the model rejects and no single change that reverses the rejection
# exists, so the assembler's second gate refuses to issue an artifact.
WEAK = {"monthly_income": 40000, "existing_emi_monthly": 5000, "requested_emi": 5000,
        "cibil_score": 560, "employment_tenure_months": 10}
COVERAGE_REASON = ("No verified change that would reverse the rejection was found, so no automatic "
                   "rejection is released; a loan officer must decide.")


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
    # The FOIR cap is the bank's own policy in this demo, never called regulatory on screen.
    assert not any("regulat" in p["blurb"].lower() for p in b["personas"])


def test_apply_runs_the_real_pipeline_and_counts_model_calls(client):
    d = _apply(client)
    assert d["decision"] == "rejected"
    assert d["validation"]["valid"] is True
    assert d["features"]["foir"] == pytest.approx(26000 / 62000, abs=1e-6)
    stages = {s["id"]: s for s in d["pipeline"]["stages"]}
    assert list(stages)[:4] == ["intake", "policy", "scoring", "adjudication"]
    assert stages["scoring"]["model_calls"] == 1        # measured during flows.run_flow, not assumed
    assert d["model_invoked"] is True
    assert stages["rbi6_mapping"]["label"] == "Obligation mapping"
    assert stages["rbi6_mapping"]["summary"] == "5 of 5 grievance-redressal obligations mapped to an artifact field"
    assert stages["rbi6_gate"]["summary"] == "no obligation left unmapped -> artifact may be emitted"
    assert stages["certificates"]["summary"] == (
        "%d points: the application's own score plus %d scored now (%d model calls)"
        % (len(d["artifact"]["score_certificates"]), stages["certificates"]["model_calls"],
           stages["certificates"]["model_calls"]))
    assert len(d["artifact"]["score_certificates"]) == stages["certificates"]["model_calls"] + 1
    wording = json.dumps([[s["label"], s["what"], s["summary"]] for s in d["pipeline"]["stages"]])
    assert "discharg" not in wording and "section" not in wording.lower()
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
    assert n["previous_decision_id"] == d["decision_id"]
    assert n["supersedes"] == d["decision_id"]          # the older name of the same field
    # a NEW artifact is issued; the earlier one is neither linked nor revoked
    assert d["decision_id"] not in json.dumps(n["artifact"])
    assert client.post("/demo/api/verify", json={"artifact": d["artifact"]}).json()["valid"] is True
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
    assert ok["model_calls"] == 0 and ok["model_invoked"] is False      # counted, not assumed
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
    assert good["model_calls"] == 0 and good["model_invoked"] is False  # counted, not assumed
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
    assert z["model_calls"] == 0 and z["model_invoked"] is False        # counted, not assumed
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


def test_the_model_call_counter_counts(client):
    """The counter behind every "model calls" figure really sees MODEL.predict."""
    x = demo_server.PERSONAL_LOAN.derive(dict(PRIYA))
    _, none = demo_server._count_model_calls(lambda: None)
    _, three = demo_server._count_model_calls(lambda: [demo_server.MODEL.predict(x) for _ in range(3)])
    assert (none, three) == (0, 3)


def _refusal_checks(r, artifacts_before, client):
    assert r["refused"] is True and r["refusal_id"].startswith("ref_")
    assert r["gate"] == "coverage" and r["missing"] == ["6.3", "6.5"]
    assert [m["label"] for m in r["missing_obligations"]] == ["6.3", "6.5"]
    assert r["reason"] == COVERAGE_REASON
    assert r["model_decision"] == "rejected" and 0.0 <= r["score"] < 0.40
    assert "decision_id" not in r and "artifact" not in r and "decision" not in r
    # the model WAS called, and the calls are reported stage by stage
    calls = r["pipeline"]["model_calls"]
    assert r["model_invoked"] is True and calls["total"] > 1
    assert calls["total"] == sum(calls["by_stage"].values())
    stages = r["pipeline"]["stages"]
    assert [s["id"] for s in stages][:4] == ["intake", "policy", "scoring", "adjudication"]
    assert stages[-1]["id"] == "rbi6_gate" and stages[-1]["status"] == "refused"
    assert all(s["status"] == "done" for s in stages[:-1])
    assert not {"commitments", "merkle_root", "sign"} & {s["id"] for s in stages}   # never ran
    assert r["pipeline"]["total_ms"] > 0
    # nothing was stored
    assert client.get("/demo/api/health").json()["issued_artifacts"] == artifacts_before
    # nothing the customer could not read: no Python list, no section sign, no slice label
    text = json.dumps(r, ensure_ascii=False)
    assert chr(0xa7) not in text and "['" not in text and "rbi.dl" not in text


def test_refused_application_is_an_outcome_and_stores_nothing(client):
    resp = client.post("/demo/api/apply", json={"application": WEAK,
                                                "applicant": {"name": "Walk-in applicant", "persona_id": None}})
    assert resp.status_code == 200, resp.text
    r = resp.json()
    _refusal_checks(r, 0, client)
    assert r["application"] == {k: float(v) for k, v in WEAK.items()}
    assert r["features"]["foir"] == pytest.approx(0.25)
    assert r["clauses"][0]["outcome"] == "satisfied" and r["contributions"]
    assert r["applicant"] == {"name": "Walk-in applicant", "persona_id": None}
    assert r["policy"]["issued_artifacts"] == 0
    assert r["code"] == "regcontest/assembler.py generate_artifact(), second gate"
    # the same holds for the main character's own figures with a CIBIL score of 600
    r2 = client.post("/demo/api/apply", json={"application": dict(PRIYA, cibil_score=600)})
    assert r2.status_code == 200
    _refusal_checks(r2.json(), 0, client)
    assert r2.json()["refusal_id"] != r["refusal_id"]
    # an ordinary application is unaffected
    assert "refused" not in _apply(client)


def test_reassessment_that_ends_refused_is_an_outcome(client):
    d = _apply(client)
    changes = [{"feature": "cibil_score", "to": 600}, {"feature": "existing_emi_monthly", "to": 13000}]
    c = client.post("/demo/api/contest", json={"decision_id": d["decision_id"], "proposed_changes": changes}).json()
    assert c["result"] == "escalated" and c["model_calls"] == 0
    resp = client.post("/demo/api/reassess", json={"decision_id": d["decision_id"], "proposed_changes": changes})
    assert resp.status_code == 200, resp.text
    r = resp.json()
    _refusal_checks(r, 1, client)
    assert r["previous_decision_id"] == d["decision_id"] and r["previous_decision"] == "rejected"
    assert r["application"]["cibil_score"] == pytest.approx(600)


def test_self_check_passes():
    results = demo_server.self_check()
    assert len(results) == 10, results
    assert [r["name"] for r in results[:2]] == ["credit model is the trained monotone XGBoost",
                                                "signatures are Ed25519"]
    assert [r["detail"] for r in results[:2]] == ["xgboost-monotone", "ed25519"]
    assert all(r["ok"] for r in results), results
    assert len(demo_server.STORE) == 0                  # the self-check leaves no state behind


def test_self_check_notices_a_wrong_environment(monkeypatch):
    # Without the xgboost package the slice falls back to its analytic scorer.
    monkeypatch.setattr(demo_server, "MODEL_KIND", "analytic")
    results = demo_server.self_check()
    assert results[0] == {"name": "credit model is the trained monotone XGBoost", "ok": False, "detail": "analytic"}
    assert results[1]["ok"] is True


def test_launcher_check_prints_the_exact_remedy(monkeypatch, capsys):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import run_demo
    failing = [{"name": "credit model is the trained monotone XGBoost", "ok": False, "detail": "analytic"},
               {"name": "signatures are Ed25519", "ok": False, "detail": "hmac"},
               {"name": "decision issued with a signed artifact", "ok": True, "detail": "rejected"}]
    monkeypatch.setattr(demo_server, "self_check", lambda: failing)
    monkeypatch.setenv("RC_DEMO_NO_RELAUNCH", "1")
    monkeypatch.setattr(sys, "argv", ["run_demo.py", "--check"])
    assert run_demo.main() == 1
    out = capsys.readouterr().out
    assert out.isascii()
    lines = [line.strip() for line in out.splitlines()]
    assert "[FAIL] credit model is the trained monotone XGBoost  -- analytic" in lines
    assert "[FAIL] signatures are Ed25519  -- hmac" in lines
    assert '"%s" -m pip install xgboost' % sys.executable in lines
    assert '"%s" -m pip install cryptography' % sys.executable in lines
    assert lines[-1] == ("2 CHECK(S) FAILED - fix the lines marked FAIL; if you cannot, present from "
                         "the offline replay file.")

    monkeypatch.setattr(demo_server, "self_check", lambda: [dict(r, ok=True) for r in failing])
    assert run_demo.main() == 0
    out = capsys.readouterr().out
    assert out.splitlines()[-1] == "ALL CHECKS PASSED - the demo is ready." and "pip install" not in out


def test_launcher_port_probe_sees_a_running_server_but_not_a_closed_one():
    """The probe never reports a port with a live listener as free, and a port that was just
    released (a demo stopped and started again) is free again, so the page finds the new server."""
    import socket
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import run_demo
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)    # as uvicorn binds
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    port = listener.getsockname()[1]
    try:
        # one real connection, so that closing leaves the port in TIME_WAIT on this side
        client = socket.create_connection(("127.0.0.1", port))
        accepted, _ = listener.accept()
        accepted.close()
        client.close()
        assert run_demo._port_is_free("127.0.0.1", port) is False
    finally:
        listener.close()
    assert run_demo._port_is_free("127.0.0.1", port) is True
