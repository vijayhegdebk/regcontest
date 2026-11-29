"""Final-review story demo server (M.Tech track).

A thin presentation layer over the UNMODIFIED reference implementation in
``regcontest-vertical-slice/``. It adds no decision logic: every decision,
artifact, re-decision, verification and disclosure returned here is produced by
the slice's own functions. What this layer adds is only what a live, story-led
demonstration needs:

* it serves the story UI (``demo/ui``) from the same origin as the API, so the
  demo is one process, one port, one command;
* it measures what the pipeline does while it runs -- per-stage time and the
  number of times the credit model is called -- by wrapping the slice's
  functions at import time (no slice file is edited, and the wrappers only
  observe: arguments and return values pass through untouched);
* it keeps one piece of demo-only state: the "current policy" that the bank's
  policy desk can tighten on screen to show the drift guard. The shipped policy
  bundle is never modified.

The slice's own HTTP API (``/v1/*`` and ``/v2/*``) is mounted unchanged under
the same origin, sharing the same artifact store and model.

Run it with ``python run_demo.py`` from the ``demo`` folder (see README.md).
"""

from __future__ import annotations

import copy
import datetime as _dt
import platform
import subprocess
import sys
import threading
import time
from dataclasses import replace
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
DEMO_DIR = HERE.parent
UI_DIR = DEMO_DIR / "ui"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import slice_locator  # noqa: E402  (standard library only)

# Normally <repo>/regcontest-vertical-slice; searched for upward from this folder.
SLICE, _TRIED = slice_locator.find_slice(DEMO_DIR)
if SLICE is None:  # pragma: no cover
    raise SystemExit(slice_locator.not_found_message(DEMO_DIR, _TRIED))
REPO = SLICE.parent

if str(SLICE) not in sys.path:
    sys.path.insert(0, str(SLICE))

from fastapi import FastAPI, HTTPException, Request  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, ValidationError  # noqa: E402

from regcontest import (  # noqa: E402
    assembler, certificates, counterfactual, demo as demo_mod, derivation,
    drift as drift_mod, evidence, flows, merkle, regulation, service as slice_service,
    service_v2, zkp,
)
from regcontest.manifests import PERSONAL_LOAN, REGISTRY, Manifest  # noqa: E402
from regcontest.redecision import redecide  # noqa: E402
from regcontest.regulation import RegulationCoverageError  # noqa: E402
from regcontest.schema import Application, Artifact  # noqa: E402
from regcontest.signing import SIGNER  # noqa: E402

# The slice's own store and model: artifacts issued through this demo are
# visible to /v1 and /v2, and vice versa.
STORE: Dict[str, Artifact] = slice_service._STORE
MODEL = slice_service._MODEL
MODEL_KIND: str = getattr(MODEL, "kind", "unknown")

SHIPPED_FOIR_CAP: float = PERSONAL_LOAN.hard_clauses[0].threshold
TIGHTENED_BUNDLE_VERSION = "pol-rbi-dl-v2-demo-tightened"

# --------------------------------------------------------------------------
# Instrumentation: observe the real pipeline, change nothing.
# --------------------------------------------------------------------------

_LOCK = threading.RLock()
_REC: Dict[str, Any] = {"active": False, "stages": [], "predict": 0}


def _install_instrumentation() -> None:
    """Wrap the slice's functions so a run can be timed and model calls counted.

    Idempotent. The wrappers forward arguments and results unchanged.
    """
    if getattr(MODEL, "_rc_demo_instrumented", False):
        return

    original_predict = MODEL.predict

    def counted_predict(x):
        _REC["predict"] += 1
        return original_predict(x)

    MODEL.predict = counted_predict
    MODEL._rc_demo_instrumented = True

    def timed(stage_id: str, fn):
        def wrapper(*args, **kwargs):
            t0 = time.perf_counter()
            p0 = _REC["predict"]
            try:
                return fn(*args, **kwargs)
            finally:
                if _REC["active"]:
                    _REC["stages"].append((stage_id,
                                           (time.perf_counter() - t0) * 1000.0,
                                           _REC["predict"] - p0))
        wrapper.__wrapped__ = fn
        return wrapper

    derivation.build = timed("derivation_tree", derivation.build)
    derivation.is_input_complete = timed("completeness_gate", derivation.is_input_complete)
    counterfactual.generate = timed("counterfactuals", counterfactual.generate)
    evidence.compose = timed("appeal_path", evidence.compose)
    certificates.generate = timed("certificates", certificates.generate)
    regulation.build_mapping = timed("rbi6_mapping", regulation.build_mapping)
    regulation.assert_coverage = timed("rbi6_gate", regulation.assert_coverage)
    zkp.commit_certificate_point = timed("commitments", zkp.commit_certificate_point)
    merkle.root = timed("merkle_root", merkle.root)
    SIGNER.sign = timed("sign", SIGNER.sign)


_install_instrumentation()

# --------------------------------------------------------------------------
# Demo-only state: the policy the bank currently runs.
# --------------------------------------------------------------------------

_POLICY: Dict[str, float] = {"foir_cap": SHIPPED_FOIR_CAP}


def current_manifest() -> Manifest:
    """The manifest for the bank's CURRENT policy.

    Identical to the shipped manifest unless the policy desk tightened the FOIR
    cap, in which case a modified COPY is built here in the demo layer.
    """
    cap = _POLICY["foir_cap"]
    if abs(cap - SHIPPED_FOIR_CAP) < 1e-12:
        return PERSONAL_LOAN
    clause = PERSONAL_LOAN.hard_clauses[0]
    return replace(PERSONAL_LOAN,
                   policy_bundle_version=TIGHTENED_BUNDLE_VERSION,
                   hard_clauses=[replace(clause, threshold=cap)])


def _policy_view() -> Dict:
    m = current_manifest()
    stale: List[Dict] = []
    for decision_id, art in list(STORE.items()):
        a = _as_dict(art)
        if a.get("manifest_version") != PERSONAL_LOAN.manifest_version:
            continue
        report = drift_mod.check(a, m, MODEL_KIND)
        if report["status"] == "stale":
            stale.append({"decision_id": decision_id,
                          "findings": [f["kind"] for f in report["findings"]]})
    return {
        "foir_cap": m.hard_clauses[0].threshold,
        "shipped_foir_cap": SHIPPED_FOIR_CAP,
        "is_shipped_policy": m is PERSONAL_LOAN,
        "policy_bundle_version": m.policy_bundle_version,
        "shipped_policy_bundle_version": PERSONAL_LOAN.policy_bundle_version,
        "clause_id": m.hard_clauses[0].clause_id,
        "clause_title": m.hard_clauses[0].title,
        "regulation_human": m.hard_clauses[0].regulation_human,
        "approve_cutoff": m.approve_cutoff,
        "review_cutoff": m.review_cutoff,
        "stale_artifacts": stale,
        "issued_artifacts": len(STORE),
    }


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _as_dict(artifact) -> Dict:
    return artifact if isinstance(artifact, dict) else artifact.model_dump()


def _stored(decision_id: str):
    art = STORE.get(decision_id)
    if not art:
        raise HTTPException(status_code=404, detail=(
            "Unknown decision_id '%s'. The server was probably restarted since this "
            "decision was issued -- restart the story." % decision_id))
    return art


def _restore_number_types(value: Any, reference: Any) -> Any:
    """Undo the one thing a browser does to an artifact that is not tampering.

    JSON has a single number type and JavaScript writes the float 14000.0 back as
    14000. The signature and the Merkle leaves are computed over a canonical form
    that keeps Python's distinction, so an artifact that merely passed through
    the browser would fail verification. Where the original holds a float and the
    supplied value is the SAME number written as an integer, the float type is
    restored. Values are never taken from the original: any number that differs,
    and any other change, is left exactly as supplied and fails verification.
    (A production verifier would avoid this with a type-stable canonical JSON
    such as RFC 8785.)
    """
    if (isinstance(reference, float) and isinstance(value, int)
            and not isinstance(value, bool) and float(value) == reference):
        return float(value)
    if isinstance(reference, dict) and isinstance(value, dict):
        return {k: _restore_number_types(v, reference.get(k)) for k, v in value.items()}
    if isinstance(reference, list) and isinstance(value, list) and len(reference) == len(value):
        return [_restore_number_types(v, r) for v, r in zip(value, reference)]
    return value


def _git_commit() -> Optional[str]:
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(REPO),
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip() or None
    except Exception:
        return None


_STAGE_META: Dict[str, Dict[str, str]] = {
    # --- the bank's existing decision stack ---------------------------------
    "intake": {"label": "Application intake", "owner": "bank",
               "code": "regcontest/flows.py  run_flow()  [agent_intake]",
               "what": "Takes the five declared inputs and derives the ratios policy needs."},
    "policy": {"label": "Policy engine", "owner": "bank",
               "code": "regcontest/policy.py  evaluate()  [agent_policy]",
               "what": "Hard regulatory clauses. A violated hard clause rejects on its own."},
    "scoring": {"label": "Credit model", "owner": "bank",
                "code": "regcontest/model.py  predict()  [agent_scoring]",
                "what": "Monotone gradient-boosted ensemble scores the application."},
    "adjudication": {"label": "Decision rule", "owner": "bank",
                     "code": "regcontest/flows.py  run_flow()  [agent_adjudication]",
                     "what": "Policy gate first, then the score against the two cutoffs."},
    # --- what RegContest adds, in the same request --------------------------
    "derivation_tree": {"label": "Causal derivation tree", "owner": "regcontest",
                        "code": "regcontest/derivation.py  build()",
                        "what": "A typed tree from every input, through policy and model, to the decision."},
    "completeness_gate": {"label": "Completeness gate", "owner": "regcontest",
                          "code": "regcontest/derivation.py  is_input_complete()",
                          "what": "Refuses to emit an artifact whose tree does not account for every input."},
    "counterfactuals": {"label": "Minimal counterfactuals", "owner": "regcontest",
                        "code": "regcontest/counterfactual.py  generate()",
                        "what": "Smallest single changes that flip the outcome, each checked against the model."},
    "appeal_path": {"label": "Appeal path", "owner": "regcontest",
                    "code": "regcontest/evidence.py  compose()",
                    "what": "Which evidence would support each change, and the escalation SLA."},
    "certificates": {"label": "Score certificates", "owner": "regcontest",
                     "code": "regcontest/certificates.py  generate()",
                     "what": "A small lattice of points whose scores are verified now, so no model is needed later."},
    "rbi6_mapping": {"label": "RBI section-6 mapping", "owner": "regcontest",
                     "code": "regcontest/regulation.py  build_mapping()",
                     "what": "Each grievance-redressal obligation is tied to the artifact field that discharges it."},
    "rbi6_gate": {"label": "Regulatory coverage gate", "owner": "regcontest",
                  "code": "regcontest/regulation.py  assert_coverage()",
                  "what": "Refuses to emit an artifact that leaves an obligation uncovered."},
    "commitments": {"label": "Certificate commitments", "owner": "regcontest",
                    "code": "regcontest/zkp.py  commit_certificate_point()",
                    "what": "Pedersen commitments to every certificate coordinate, for zero-knowledge proofs."},
    "merkle_root": {"label": "Merkle root", "owner": "regcontest",
                    "code": "regcontest/merkle.py  root()",
                    "what": "One hash over all artifact fields, so a single field can be disclosed and proven."},
    "sign": {"label": "Signature", "owner": "regcontest",
             "code": "regcontest/signing.py  Signer.sign()",
             "what": "The bank signs the artifact and, separately, the Merkle root."},
}

_AGENT_TO_STAGE = {"agent_intake": "intake", "agent_policy": "policy",
                   "agent_scoring": "scoring", "agent_adjudication": "adjudication"}

_ASSEMBLY_ORDER = ["derivation_tree", "completeness_gate", "counterfactuals", "appeal_path",
                   "certificates", "rbi6_mapping", "rbi6_gate", "commitments", "merkle_root",
                   "sign"]


def _count_leaves(node: Dict) -> int:
    kids = node.get("children") or []
    if not kids:
        return 1 if node.get("type") == "feature" else 0
    return sum(_count_leaves(k) for k in kids)


def _stage(stage_id: str, ms: Optional[float], model_calls: int, summary: str,
           status: str = "done", runs: int = 1) -> Dict:
    meta = _STAGE_META[stage_id]
    return {"id": stage_id, "label": meta["label"], "owner": meta["owner"],
            "code": meta["code"], "what": meta["what"], "status": status,
            "ms": None if ms is None else round(ms, 3), "model_calls": model_calls,
            "runs": runs, "summary": summary}


def _adjudication_summary(ctx: Dict, manifest: Manifest) -> str:
    violated = [c for c in ctx["clauses"] if c["outcome"] == "violated"]
    score = float(ctx["score"])
    if violated:
        c = violated[0]
        return ("hard clause violated (%s %.3f, limit %s) -> REJECTED regardless of score"
                % (c["metric_id"], c["actual_value"], c["threshold"]))
    if score >= manifest.approve_cutoff:
        return "score %.3f >= approve cutoff %.2f -> APPROVED" % (score, manifest.approve_cutoff)
    if score >= manifest.review_cutoff:
        return ("score %.3f is between the cutoffs %.2f and %.2f -> MANUAL REVIEW"
                % (score, manifest.review_cutoff, manifest.approve_cutoff))
    return "score %.3f < review cutoff %.2f -> REJECTED" % (score, manifest.review_cutoff)


def run_pipeline(application: Dict, subject_ref: str,
                 manifest: Optional[Manifest] = None) -> Dict:
    """Run one application through the REAL pipeline and report what happened.

    decision = flows.run_flow(...)            (the bank's stack, as typed agents)
    artifact = assembler.generate_artifact()  (what RegContest adds)
    """
    m = manifest or current_manifest()
    with _LOCK:
        _REC.update(active=True, stages=[], predict=0)
        try:
            t0 = time.perf_counter()
            ctx = flows.run_flow(dict(application), MODEL, m)
            t_flow = time.perf_counter()
            artifact = assembler.generate_artifact(ctx, MODEL, subject_ref=subject_ref)
            t_end = time.perf_counter()
        finally:
            _REC["active"] = False
        recorded = list(_REC["stages"])
        total_calls = int(_REC["predict"])

    STORE[artifact.decision_id] = artifact
    a = artifact.model_dump()
    x = ctx["x"]

    # ---- bank stack: straight from the flow's own agent trace --------------
    stages: List[Dict] = []
    for step in ctx["agent_trace"]:
        sid = _AGENT_TO_STAGE[step["agent_id"]]
        if sid == "intake":
            derived = ", ".join("%s = %.3f" % (k, float(x[k])) for k in step["produced"]) or "no derived metric"
            summary = "5 inputs received; derived %s" % derived
            calls = 0
        elif sid == "policy":
            summary = "; ".join("%s %.3f %s %s -> %s" % (
                c["metric_id"], c["actual_value"], "<=" if c["op"] == "le" else ">=",
                c["threshold"], c["outcome"]) for c in ctx["clauses"])
            calls = 0
        elif sid == "scoring":
            summary = "score %.3f from %s (monotone in all %d features)" % (
                float(ctx["score"]), MODEL_KIND, len(m.features))
            calls = 1
        else:
            summary = _adjudication_summary(ctx, m)
            calls = 0
        stages.append(_stage(sid, step["duration_ms"], calls, summary))

    # ---- RegContest: aggregated from the instrumented calls ----------------
    agg: Dict[str, List[float]] = {}
    for sid, ms, calls in recorded:
        slot = agg.setdefault(sid, [0, 0.0, 0])
        slot[0] += 1
        slot[1] += ms
        slot[2] += calls

    cfs = a.get("minimal_counterfactuals") or []
    certs = a.get("score_certificates") or []
    appeal = a.get("appeal_path") or {}
    mapping = a.get("regulation_mapping") or {}
    adverse = a["decision"] == "rejected"
    not_adverse = "not generated: the decision is not a rejection, so there is nothing to flip"

    for sid in _ASSEMBLY_ORDER:
        runs, ms, calls = agg.get(sid, [0, None, 0])
        if sid == "derivation_tree":
            summary = "%d input leaves under policy and model nodes" % _count_leaves(a["causal_derivation"])
        elif sid == "completeness_gate":
            summary = "every one of the %d inputs is accounted for -> artifact may be emitted" % len(a["inputs"])
        elif sid == "counterfactuals":
            summary = ("%d minimal changes found; each verified against the model (%d model calls)"
                       % (len(cfs), calls)) if adverse else not_adverse
        elif sid == "appeal_path":
            summary = ("%d evidence options; human escalation within %s hours"
                       % (len(appeal.get("options") or []), appeal.get("escalation_sla_hours"))
                       ) if adverse else not_adverse
        elif sid == "certificates":
            summary = ("%d points with model-verified scores signed into the artifact (%d model calls)"
                       % (len(certs), calls)) if adverse else not_adverse
        elif sid == "rbi6_mapping":
            ok = sum(1 for v in mapping.values() if v.get("satisfied"))
            summary = "%d of %d RBI Digital Lending section-6 obligations discharged" % (ok, len(mapping))
        elif sid == "rbi6_gate":
            summary = "no obligation left uncovered -> artifact may be emitted"
        elif sid == "commitments":
            summary = ("%d certificates x %d coordinates committed (Pedersen), for zero-knowledge proofs"
                       % (len(certs), len(m.features))) if certs else not_adverse
        elif sid == "merkle_root":
            summary = "root %s... over %d artifact fields" % (a["merkle_root"][:12], len(artifact.signing_payload()))
        else:  # sign
            summary = "%s signature over the artifact, and over the Merkle root" % SIGNER.scheme
        status = "done" if runs else "skipped"
        stages.append(_stage(sid, ms if runs else None, int(calls), summary, status, int(runs)))

    by_stage = {s["id"]: s["model_calls"] for s in stages if s["model_calls"]}
    return {
        "decision_id": a["decision_id"],
        "decision": a["decision"],
        "score": round(float(ctx["score"]), 6),
        "application": {k: float(application[k]) for k in m.features},
        "features": {k: float(v) for k, v in x.items()},
        "clauses": ctx["clauses"],
        "binding_clauses": [c for c in ctx["clauses"] if c["outcome"] == "violated"],
        "contributions": ctx["contribs"],
        "artifact": a,
        "artifact_bytes": len(artifact.model_dump_json()),
        "validation": assembler.validate(artifact),
        "trace_complete": flows.trace_is_complete(ctx["agent_trace"], m),
        "model_invoked": True,
        "pipeline": {
            "stages": stages,
            "decision_ms": round((t_flow - t0) * 1000.0, 3),
            "artifact_ms": round((t_end - t_flow) * 1000.0, 3),
            "total_ms": round((t_end - t0) * 1000.0, 3),
            "model_calls": {"total": total_calls, "by_stage": by_stage},
            "measured_on": "this machine, this request, single process",
        },
        "policy": _policy_view(),
    }


def explain_checks(a: Dict, changes: List[Dict], out: Dict, manifest: Manifest) -> List[Dict]:
    """The runtime's checks, in the order redecision.redecide() performs them.

    Derived from redecide()'s own return value: this function decides nothing.
    """
    reason = out.get("reason", "")
    result = out.get("result")
    cutoffs = a.get("decision_cutoffs") or {"approve": manifest.approve_cutoff,
                                            "review": manifest.review_cutoff}
    checks: List[Dict] = []
    stopped = False

    def add(cid: str, label: str, failed: bool, ok_text: str, fail_text: str, **extra):
        nonlocal stopped
        if stopped:
            checks.append(dict({"id": cid, "label": label, "status": "skipped",
                                "detail": "not reached"}, **extra))
            return
        checks.append(dict({"id": cid, "label": label,
                            "status": "fail" if failed else "pass",
                            "detail": fail_text if failed else ok_text}, **extra))
        if failed:
            stopped = True

    add("signature", "Artifact signature", reason == "artifact signature invalid",
        "the bank's %s signature on the artifact verifies" % SIGNER.scheme,
        "signature does not verify -- the artifact was altered; nothing is replayed")

    drift = out.get("drift")
    is_loan = a.get("manifest_version") == PERSONAL_LOAN.manifest_version
    report = drift or (drift_mod.check(a, manifest, MODEL_KIND if is_loan else None)
                       if not stopped else None)
    add("drift", "Still valid under today's policy and model", drift is not None,
        "policy bundle, clause thresholds and model are the ones this artifact was issued under"
        + ("" if not report or report["status"] == "valid" else " (some counterfactuals have expired)"),
        "stale: " + "; ".join(f.get("detail", f["kind"]) for f in (drift or {}).get("findings", [])),
        report=report)

    outside = "outside the re-decidable region" in reason or "adverse direction" in reason
    add("region", "Change is inside the re-decidable region", outside,
        "every changed feature is a declared monotone feature: " + ", ".join(
            sorted({str(ch.get("feature")) for ch in changes})),
        reason)

    metrics = out.get("metrics") or {}
    policy_fail = reason == "hard policy constraint still violated"
    metric_text = "; ".join(
        "%s = %.3f against limit %s" % (c.get("metric_id") or c["clause_id"],
                                       metrics.get(c.get("metric_id") or c["clause_id"], float("nan")),
                                       c["threshold"])
        for c in a.get("bound_policy_clauses") or [])
    add("policy", "Hard policy clauses, re-checked analytically", policy_fail,
        "satisfied on the contested figures -- " + metric_text,
        "still violated on the contested figures -- " + metric_text + "; rejection is certain",
        metrics=metrics)

    bounds = out.get("score_bounds")
    lower, upper = (bounds or [None, None])[0], (bounds or [None, None])[1]
    if result == "approved":
        text = "lower bound %.3f >= approve cutoff %.2f, so approval is guaranteed" % (lower, cutoffs["approve"])
    elif result == "rejected" and not policy_fail:
        text = "upper bound %.3f < review cutoff %.2f, so rejection is guaranteed" % (upper, cutoffs["review"])
    elif result == "manual_review":
        text = "score is provably between the cutoffs %.2f and %.2f" % (cutoffs["review"], cutoffs["approve"])
    else:
        text = "bounds [%s, %s] do not pin a decision band" % (
            "none" if lower is None else "%.3f" % lower, "none" if upper is None else "%.3f" % upper)
    bounds_fail = (result == "escalated") and not stopped
    add("bounds", "Score bounds from the signed certificates", bounds_fail, text,
        text + " -- cannot be decided without the model",
        lower=lower, upper=upper, cutoffs=cutoffs)

    # Mark the check that settled the outcome (None when the runtime escalated).
    for c in checks:
        c["decides"] = None
    if result != "escalated":
        settled = [c for c in checks if c["status"] == "fail"] or checks[-1:]
        settled[0]["decides"] = result
    return checks


def run_contest(decision_id: str, changes: List[Dict], evidence_note: Optional[Dict] = None) -> Dict:
    """Re-decide a contest from the stored artifact alone (redecision.redecide)."""
    art = _stored(decision_id)
    a = _as_dict(art)
    m = current_manifest()
    clean = []
    for ch in changes:
        try:
            clean.append({"feature": str(ch["feature"]), "to": float(ch["to"])})
        except (KeyError, TypeError, ValueError):
            raise HTTPException(status_code=422, detail="each change needs a 'feature' and a numeric 'to'")
    if not clean:
        raise HTTPException(status_code=422, detail="a contest needs at least one proposed change")

    # The drift guard compares against the personal-loan policy the desk controls;
    # artifacts of another product (the card-limit use case) are replayed as issued.
    is_loan = a.get("manifest_version") == PERSONAL_LOAN.manifest_version
    if not is_loan:
        m = REGISTRY.get(a.get("manifest_version"), PERSONAL_LOAN)
    current = {"manifest": m, "model_kind": MODEL_KIND} if is_loan else None

    with _LOCK:
        _REC.update(active=True, stages=[], predict=0)
        try:
            out = redecide(art, clean, current=current)
        finally:
            _REC["active"] = False
        model_calls = int(_REC["predict"])

    contested = dict(a["inputs"])
    for ch in clean:
        contested[ch["feature"]] = ch["to"]
    return dict(out, **{
        "decision_id": decision_id,
        "original_decision": a["decision"],
        "proposed_changes": [dict(ch, **{"from": a["inputs"].get(ch["feature"])}) for ch in clean],
        "contested_inputs": contested,
        "cutoffs": a.get("decision_cutoffs"),
        "model_calls": model_calls,
        "checks": explain_checks(a, clean, out, m),
        "evidence": evidence_note,
        "code": "regcontest/redecision.py  redecide()  -- this module never imports the model",
        "policy": _policy_view(),
    })


# --------------------------------------------------------------------------
# HTTP layer
# --------------------------------------------------------------------------

app = FastAPI(title="RegContest - final review story demo", version="1.0",
              docs_url="/demo/docs", redoc_url=None, openapi_url="/demo/openapi.json")


@app.middleware("http")
async def _no_cache(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.startswith("/ui/") or path.startswith("/demo/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


class ApplyBody(BaseModel):
    application: Dict[str, Any]
    applicant: Optional[Dict[str, Any]] = None


class ContestBody(BaseModel):
    decision_id: str
    proposed_changes: List[Dict[str, Any]]
    evidence: Optional[Dict[str, Any]] = None


class ReassessBody(BaseModel):
    decision_id: str
    proposed_changes: List[Dict[str, Any]]
    applicant: Optional[Dict[str, Any]] = None


class VerifyBody(BaseModel):
    artifact: Dict[str, Any]


class DisclosureBody(BaseModel):
    disclosure: Dict[str, Any]


class PolicyBody(BaseModel):
    foir_cap: float


class ZkBody(BaseModel):
    decision_id: str
    proposed_changes: List[Dict[str, Any]]


def _validated_application(raw: Dict) -> Dict:
    try:
        parsed = Application(**{k: raw.get(k) for k in PERSONAL_LOAN.features})
    except ValidationError as e:
        problems = ["%s: %s" % (".".join(str(p) for p in err["loc"]), err["msg"]) for err in e.errors()]
        raise HTTPException(status_code=422, detail="; ".join(problems))
    return {k: float(getattr(parsed, k)) for k in PERSONAL_LOAN.features}


def _subject_ref(applicant: Optional[Dict]) -> str:
    applicant = applicant or {}
    key = str(applicant.get("persona_id") or applicant.get("name") or "walk_in")
    safe = "".join(ch.lower() if ch.isalnum() else "_" for ch in key).strip("_") or "walk_in"
    return "demo_" + safe


def _decide(application: Dict, applicant: Optional[Dict]) -> Dict:
    try:
        return run_pipeline(application, _subject_ref(applicant))
    except assembler.AssemblyRefused as e:
        raise HTTPException(status_code=422, detail=(
            "artifact refused (%s): no partial artifact is released; the case goes to "
            "manual review" % e))
    except RegulationCoverageError as e:
        raise HTTPException(status_code=422, detail=(
            "artifact refused, regulatory coverage incomplete (%s); the case goes to "
            "manual review" % e))


_FORM_FIELDS = [
    {"feature": "monthly_income", "label": "Monthly income (documented)", "unit": "inr",
     "min": 10000, "max": 500000, "step": 500,
     "hint": "Take-home income you can evidence with salary slips."},
    {"feature": "existing_emi_monthly", "label": "EMIs you already pay each month", "unit": "inr",
     "min": 0, "max": 300000, "step": 100,
     "hint": "All current loan instalments added together."},
    {"feature": "requested_emi", "label": "EMI of the loan you are asking for", "unit": "inr",
     "min": 0, "max": 300000, "step": 100,
     "hint": "The monthly instalment of the new loan."},
    {"feature": "cibil_score", "label": "CIBIL score", "unit": "score",
     "min": 300, "max": 900, "step": 1,
     "hint": "Credit bureau score, 300 to 900."},
    {"feature": "employment_tenure_months", "label": "Time in current job", "unit": "months",
     "min": 0, "max": 480, "step": 1,
     "hint": "Months with your present employer."},
]


@app.get("/demo/api/health")
def health():
    return {"ok": True, "model_kind": MODEL_KIND, "issued_artifacts": len(STORE)}


@app.get("/demo/api/bootstrap")
def bootstrap():
    m = PERSONAL_LOAN
    try:
        card = service_v2.model_card()
        model_card = {"kind": card.get("kind"), "n_trees": card.get("n_trees"),
                      "is_trained_ensemble": card.get("is_trained_ensemble")}
    except Exception:
        model_card = {"kind": MODEL_KIND}
    return {
        "mode": "live",
        "bank": demo_mod.DEMO_BANK,
        "personas": [dict(p) for p in demo_mod.PERSONAS],
        "form_fields": _FORM_FIELDS,
        "monotone_directions": dict(m.monotone_directions),
        "actionable_features": list(m.actionable_features),
        "evidence_catalog": [{"type": e["type"], "affects": sorted(e["affects"]),
                              "description": e["description"]} for e in m.evidence_catalog],
        "use_case_id": m.use_case_id,
        "manifest_version": m.manifest_version,
        "model": model_card,
        "signature_scheme": SIGNER.scheme,
        "policy": _policy_view(),
        "architecture": demo_mod.ARCHITECTURE,
        "build": {"commit": _git_commit(), "python": platform.python_version(),
                  "platform": platform.system(),
                  "started_at": _STARTED_AT,
                  "slice": "regcontest-vertical-slice (unmodified)"},
        "disclaimer": demo_mod.DEMO_BANK["disclaimer"],
    }


@app.post("/demo/api/apply")
def apply(body: ApplyBody):
    """Customer submits an application -> decision + signed artifact (model IS called)."""
    out = _decide(_validated_application(body.application), body.applicant)
    out["applicant"] = body.applicant
    return out


@app.post("/demo/api/contest")
def contest(body: ContestBody):
    """Customer contests -> re-decided from the artifact alone (model is NOT called)."""
    return run_contest(body.decision_id, body.proposed_changes, body.evidence)


@app.post("/demo/api/reassess")
def reassess(body: ReassessBody):
    """Bank officer's path for an escalated contest: the full pipeline is run again on
    the contested figures. The model IS called and a new artifact supersedes the old."""
    a = _as_dict(_stored(body.decision_id))
    application = dict(a["inputs"])
    for ch in body.proposed_changes:
        if ch.get("feature") not in application:
            raise HTTPException(status_code=422, detail=(
                "'%s' is not an input of this product; the officer must handle it outside "
                "the automated pipeline" % ch.get("feature")))
        application[ch["feature"]] = ch.get("to")
    out = _decide(_validated_application(application), body.applicant)
    out["applicant"] = body.applicant
    out["supersedes"] = body.decision_id
    out["previous_decision"] = a["decision"]
    return out


@app.post("/demo/api/verify")
def verify(body: VerifyBody):
    """Auditor: verify an artifact exactly as supplied (so tampering can be shown)."""
    supplied = body.artifact
    original = STORE.get(str(supplied.get("decision_id")))
    if original is not None:
        supplied = _restore_number_types(supplied, _as_dict(original))
    try:
        artifact = Artifact(**supplied)
    except (ValidationError, TypeError) as e:
        raise HTTPException(status_code=422, detail="not a well-formed artifact: %s" % e)
    result = assembler.validate(artifact)
    mapping = artifact.regulation_mapping or {}
    return dict(result, **{
        "decision_id": artifact.decision_id,
        "decision": artifact.decision,
        "signature_scheme": SIGNER.scheme,
        "rbi6": [{"provision": k, "obligation": v.get("obligation"),
                  "artifact_field": v.get("artifact_field"), "satisfied": bool(v.get("satisfied"))}
                 for k, v in mapping.items()],
        "matches_stored_copy": (artifact.decision_id in STORE
                                and _as_dict(STORE[artifact.decision_id]) == artifact.model_dump()),
        "model_invoked": False,
        "code": "regcontest/assembler.py  validate()",
    })


@app.get("/demo/api/disclose/{decision_id}/{field}")
def disclose(decision_id: str, field: str):
    """Auditor: one artifact field plus its Merkle inclusion proof, nothing else."""
    try:
        return assembler.disclose(_stored(decision_id), field)
    except KeyError:
        raise HTTPException(status_code=404, detail="the artifact has no field '%s'" % field)


@app.post("/demo/api/verify-disclosure")
def verify_disclosure(body: DisclosureBody):
    d = dict(body.disclosure)
    original = STORE.get(str(d.get("decision_id")))
    if original is not None and "value" in d:
        reference = original.signing_payload().get(str(d.get("field")))
        d["value"] = _restore_number_types(d["value"], reference)
    try:
        root_ok = SIGNER.verify({"decision_id": d["decision_id"], "merkle_root": d["merkle_root"]},
                                d["merkle_root_signature"])
        inclusion_ok = merkle.verify_disclosure(d["merkle_root"], d["field"], d["value"], d["proof"])
    except (KeyError, TypeError, ValueError) as e:
        raise HTTPException(status_code=422, detail="not a well-formed disclosure: %s" % e)
    return {"valid": bool(root_ok and inclusion_ok), "root_signature_valid": bool(root_ok),
            "inclusion_proof_valid": bool(inclusion_ok), "field": d["field"],
            "proof_length": len(d["proof"]), "model_invoked": False,
            "code": "regcontest/assembler.py  verify_disclosure()"}


def _alter_one_number(obj: Any, path: str = "proof") -> Optional[str]:
    """Add 1 to the first large integer found in a proof (in place); return where."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, int) and not isinstance(v, bool) and v > 2 ** 64:
                obj[k] = v + 1
                return "%s.%s" % (path, k)
            found = _alter_one_number(v, "%s.%s" % (path, k))
            if found:
                return found
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, int) and not isinstance(v, bool) and v > 2 ** 64:
                obj[i] = v + 1
                return "%s[%d]" % (path, i)
            found = _alter_one_number(v, "%s[%d]" % (path, i))
            if found:
                return found
    return None


@app.post("/demo/api/zk")
def zero_knowledge(body: ZkBody):
    """Auditor extra: prove in zero knowledge that a contest dominates an approving
    certificate, then verify the proof -- both with the slice's own functions
    (/v2/zk/prove and /v2/zk/verify), run here on the server.

    The page receives a summary, not the proof: the proof holds 256-bit integers,
    and a browser's JSON number type cannot carry them without loss (a proof that
    passes through JavaScript no longer verifies). A copy with one number altered
    is verified as well, to show that the check is real.
    """
    _stored(body.decision_id)
    changes = [{"feature": str(ch.get("feature")), "to": ch.get("to")} for ch in body.proposed_changes]
    t0 = time.perf_counter()
    proved = service_v2.zk_prove(service_v2.ZkProveBody(decision_id=body.decision_id,
                                                        proposed_changes=changes))
    prove_ms = (time.perf_counter() - t0) * 1000.0
    verdict = service_v2.zk_verify(service_v2.ZkVerifyBody(proof=proved["proof"]))

    forged = copy.deepcopy(proved["proof"])
    altered = _alter_one_number(forged)
    forged_verdict = service_v2.zk_verify(service_v2.ZkVerifyBody(proof=forged)) if altered else None

    plain = run_contest(body.decision_id, changes)
    return {
        "decision_id": body.decision_id,
        "mode": proved["mode"],
        "disclosed_leaf": proved["disclosed_leaf"],
        "prove_ms": round(prove_ms, 1),
        "verify_ms": verdict.get("verify_ms"),
        "size_bytes": proved["size_bytes"],
        "n_range_bits": verdict.get("n_range_bits"),
        "verified": bool(verdict.get("ok")),
        "reasons": verdict.get("reasons"),
        "learned": verdict.get("learned"),
        "implies_redecision": verdict.get("implies_redecision"),
        "hidden_contested_values": verdict.get("hidden_contested_values"),
        "revealed_by_statement": verdict.get("revealed_by_statement"),
        "certificate_point_revealed": proved.get("certificate_point_revealed"),
        "forged_copy": None if forged_verdict is None else {
            "altered": altered, "verified": bool(forged_verdict.get("ok")),
            "reasons": forged_verdict.get("reasons")},
        "plain_redecision": {"result": plain["result"], "latency_ms": plain["latency_ms"]},
        "model_invoked": False,
        "note": ("Proved and verified on the server; the proof's 256-bit integers cannot pass "
                 "through a browser's JSON number type without loss."),
        "code": "regcontest/zkp.py  prove_dominance_committed() / verify_dominance_committed()",
    }


@app.get("/demo/api/policy")
def get_policy():
    return _policy_view()


@app.post("/demo/api/policy")
def set_policy(body: PolicyBody):
    """Policy desk (demo-only): change the FOIR cap the bank currently enforces."""
    if not (0.20 <= body.foir_cap <= 0.80):
        raise HTTPException(status_code=422, detail="FOIR cap must be between 0.20 and 0.80")
    _POLICY["foir_cap"] = round(float(body.foir_cap), 4)
    return _policy_view()


@app.post("/demo/api/reset")
def reset():
    """Start the story again: forget issued artifacts and restore the shipped policy."""
    STORE.clear()
    _POLICY["foir_cap"] = SHIPPED_FOIR_CAP
    return {"ok": True, "policy": _policy_view()}


@app.get("/demo/api/evidence")
def committed_evidence():
    """The committed evaluation numbers and the open gaps, for the closing scoreboard.

    Nothing here is computed live: these are read from the result files committed in
    regcontest-vertical-slice/ (see /v2/demo/region) and from the slice's own list of
    work that is NOT done.
    """
    try:
        region = service_v2.region()
    except HTTPException as e:
        region = {"unavailable": e.detail}
    return {"region": region, "gaps": service_v2.gaps(),
            "source": "regcontest-vertical-slice/eval_results.json (committed evaluation run)"}


@app.exception_handler(Exception)
async def _unexpected(request: Request, exc: Exception):  # pragma: no cover
    return JSONResponse(status_code=500, content={"detail": "%s: %s" % (type(exc).__name__, exc)})


@app.get("/demo/recording")
def recording():
    """The recorded run used by replay mode (``/?replay=1``), when one exists."""
    path = DEMO_DIR / "recordings" / "session.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="no recorded run in demo/recordings/")
    return FileResponse(str(path), media_type="application/json")


@app.get("/")
def index():
    return FileResponse(str(UI_DIR / "index.html"))


app.mount("/ui", StaticFiles(directory=str(UI_DIR), html=False), name="ui")

_STARTED_AT = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def warm_up() -> None:
    """Run one throw-away decision so the first on-screen latency is representative
    (the first XGBoost prediction in a process is much slower than the rest)."""
    try:
        run_pipeline(dict(demo_mod.PERSONAS[0]["application"]), "demo_warmup")
    finally:
        STORE.clear()


def self_check() -> List[Dict]:
    """Exercise the whole story once, in-process, and report pass/fail lines.

    Used by ``run_demo.py --check`` on the day of the review. Leaves no state behind.
    """
    results: List[Dict] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append({"name": name, "ok": bool(ok), "detail": detail})

    saved_cap = _POLICY["foir_cap"]
    try:
        _POLICY["foir_cap"] = SHIPPED_FOIR_CAP
        priya = dict(demo_mod.PERSONA_BY_ID["priya"]["application"])
        d = run_pipeline(priya, "demo_selfcheck")
        check("decision issued with a signed artifact", d["validation"]["valid"],
              "%s, %d model calls, %.0f ms" % (d["decision"], d["pipeline"]["model_calls"]["total"],
                                               d["pipeline"]["total_ms"]))
        cfs = d["artifact"].get("minimal_counterfactuals") or []
        check("rejection carries counterfactuals", d["decision"] == "rejected" and len(cfs) > 0,
              "%d counterfactuals" % len(cfs))
        if cfs:
            change = [{"feature": c["feature"], "to": c["to"]} for c in cfs[0]["changes"]]
            c1 = run_contest(d["decision_id"], change)
            check("contest re-decided without the model",
                  c1["result"] == "approved" and c1["model_calls"] == 0 and c1["model_invoked"] is False,
                  "%s in %.2f ms, model calls %d" % (c1["result"], c1["latency_ms"], c1["model_calls"]))
            _POLICY["foir_cap"] = 0.40
            c2 = run_contest(d["decision_id"], change)
            check("stale artifact is escalated after a policy change",
                  c2["result"] == "escalated" and "stale" in c2["reason"], c2["reason"])
            _POLICY["foir_cap"] = SHIPPED_FOIR_CAP
        tampered = dict(d["artifact"], decision="approved")
        check("tampered artifact fails verification",
              assembler.validate(Artifact(**tampered))["valid"] is False)
        dis = assembler.disclose(STORE[d["decision_id"]], "decision")
        check("selective disclosure verifies", assembler.verify_disclosure(dis))
        check("forged disclosure is rejected",
              assembler.verify_disclosure(dict(dis, value="approved")) is False)
        check("story UI files are present", (UI_DIR / "index.html").exists(), str(UI_DIR))
    except Exception as e:  # pragma: no cover
        check("self-check ran to completion", False, "%s: %s" % (type(e).__name__, e))
    finally:
        _POLICY["foir_cap"] = saved_cap
        STORE.clear()
    return results


# The slice's own API, unchanged, on the same origin. This MUST stay last: a mount
# at "/" matches every path that no route above has claimed.
app.mount("/", slice_service.app)
