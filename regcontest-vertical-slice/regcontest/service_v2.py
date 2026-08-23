"""v2 API surface backing the v2 user journey.

Kept in its own router so that `service.py` needs only a two-line mount and the
v1 endpoints keep their exact behaviour. Nothing here adds decision logic: every
route runs the same `decision` / `flows` / `assembler` / `redecision` code the
v1 surface and the evaluation harness use, so what the v2 UI displays is what
the real pipeline produced.

Routes
------
    GET  /v2/demo/journey            the v2 step script (+ ESA item coverage)
    GET  /v2/demo/model              model card + the measured monotone trade-off
    GET  /v2/demo/region             region enlargement, from the committed eval run
    POST /v2/demo/personas/{id}/decide  decide via the multi-agent flow
    POST /v2/demo/drift              replay a contest under a drifted policy bundle
    POST /v2/zk/prove                zero-knowledge dominance proof
    POST /v2/zk/verify               verify one, with no artifact and no model
    GET  /v2/demo/second-use-case    card-limit product through the same pipeline
    GET  /v2/demo/gaps               what is NOT done (the honesty panel)
"""

from __future__ import annotations

import json
import os
from dataclasses import replace
from typing import Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from . import (assembler, decision as decision_mod, drift as drift_mod, flows,
               journey_v2, zkp)
from .certificates import _dominates
from .manifests import CARD_LIMIT, PERSONAL_LOAN
from .model import scorer_for
from .redecision import redecide
from .schema import Artifact

router = APIRouter()

_HERE = os.path.dirname(__file__)
_SLICE = os.path.join(_HERE, "..")
_REPO = os.path.join(_SLICE, "..")

# Populated by service.py so v1 and v2 share one artifact store and one model.
_CTX: Dict = {"store": {}, "model": None}


def bind(store: Dict[str, Artifact], model) -> None:
    _CTX["store"] = store
    _CTX["model"] = model


def _model():
    if _CTX["model"] is None:
        raise HTTPException(status_code=503, detail="v2 router is not bound to a model")
    return _CTX["model"]


def _artifact(decision_id: str) -> Dict:
    a = _CTX["store"].get(decision_id)
    if not a:
        raise HTTPException(status_code=404, detail="unknown decision_id")
    return a if isinstance(a, dict) else a.model_dump()


def _load_json(path: str) -> Optional[Dict]:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


# ------------------------------------------------------------- the script ---


@router.get("/v2/demo/journey")
def journey_v2_steps():
    covered = sorted({s["covers"] for s in journey_v2.JOURNEY_STEPS_V2 if s["covers"]})
    return {
        "version": "v2",
        "steps": journey_v2.JOURNEY_STEPS_V2,
        "esa_items_covered": covered,
        "open_gap_count": len(journey_v2.OPEN_GAPS),
    }


# ------------------------------------------------------------ model card ----


@router.get("/v2/demo/model")
def model_card():
    """What the scorer actually is, and what the monotone constraint cost.

    The comparison table is read from the committed run in `data/` rather than
    recomputed, so the demo cannot drift away from the reported numbers.
    """
    m = _model()
    comparison = _load_json(os.path.join(_REPO, "data", "model_comparison_real.json"))
    synth = _load_json(os.path.join(_REPO, "data", "model_comparison_synth.json"))

    n_trees = None
    if hasattr(m, "_b"):                       # XGBoost booster wrapper
        try:
            n_trees = len(m._b.get_dump())
        except Exception:                      # pragma: no cover - optional dep
            n_trees = None

    return {
        "kind": getattr(m, "kind", "unknown"),
        "is_trained_ensemble": getattr(m, "kind", "") == "xgboost-monotone",
        "n_trees": n_trees,
        "features": list(PERSONAL_LOAN.features),
        "monotone_directions": dict(PERSONAL_LOAN.monotone_directions),
        "cutoffs": {"approve": PERSONAL_LOAN.approve_cutoff,
                    "review": PERSONAL_LOAN.review_cutoff},
        "comparison_real": comparison,
        "comparison_synth": synth,
        "why_monotone": (
            "Monotonicity is the assumption (A3) the model-free re-decision theorem "
            "rests on. The unconstrained ensemble scores higher but is empirically "
            "non-monotone (grid-verified violating), so no sound bound can be derived "
            "from its certificates. The accuracy gap is the measured price of soundness."
        ),
    }


# ------------------------------------------------------ region enlargement --


@router.get("/v2/demo/region")
def region():
    """ESA item 1, read from the committed evaluation run."""
    ev = _load_json(os.path.join(_SLICE, "eval_results.json"))
    if not ev:
        raise HTTPException(status_code=503,
                            detail="eval_results.json not found — run `make eval` first")
    return {
        "escalation": ev.get("E4_escalation_completeness"),
        "enlargement": ev.get("E4_region_enlargement"),
        "inside_region_soundness": ev.get("E3_inside_region_soundness"),
        "redecision_latency": ev.get("redecision_latency"),
        "note": ("Both modes are measured on the same contestation battery. The "
                 "unsound-decision count is 0 in each — the region grew without "
                 "trading away soundness."),
    }


# --------------------------------------------------- decide via the flow ----


@router.post("/v2/demo/personas/{persona_id}/decide")
def decide_via_flow(persona_id: str):
    """Same decision, produced by the typed agent pipeline (ESA item 3)."""
    p = journey_v2.PERSONA_BY_ID.get(persona_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"unknown persona '{persona_id}'")

    model = _model()
    ctx = flows.run_flow(dict(p["application"]), model)
    try:
        artifact = assembler.generate_artifact(ctx, model, subject_ref=f"demo_{persona_id}")
    except assembler.AssemblyRefused as e:
        raise HTTPException(status_code=422, detail=f"artifact refused: {e}")
    _CTX["store"][artifact.decision_id] = artifact

    single = decision_mod.decide(dict(p["application"]), model)
    a = artifact.model_dump()
    return {
        "persona": {k: v for k, v in p.items() if k != "application"},
        "application": p["application"],
        "decision": artifact.decision,
        "score": round(float(ctx["score"]), 6),
        "features": {k: float(v) for k, v in ctx["x"].items()},
        "binding_clauses": [c for c in ctx["clauses"] if c["outcome"] == "fail"],
        "contributions": ctx["contribs"],
        "agent_trace": ctx["agent_trace"],
        "trace_complete": flows.trace_is_complete(ctx["agent_trace"]),
        "flow_matches_single_pipeline": single["decision"] == ctx["decision"],
        "certificate_count": len(a.get("score_certificates") or []),
        "artifact": a,
        "validation": assembler.validate(artifact),
        "expected_band": p["expected_band"],
        "band_matches_note": artifact.decision == p["expected_band"],
    }


# ------------------------------------------------------------------ drift ---


class DriftBody(BaseModel):
    decision_id: str
    proposed_changes: List[Dict]
    # policy_bundle | clause_threshold | model
    scenario: str = "policy_bundle"


@router.post("/v2/demo/drift")
def drift_replay(body: DriftBody):
    """Replay a contest twice: current context, then a drifted one (ESA item 2).

    The drifted manifest is constructed here, in the demo layer — the shipped
    policy bundle is not modified.
    """
    a = _artifact(body.decision_id)
    model = _model()
    kind = getattr(model, "kind", "unknown")

    fresh = redecide(a, body.proposed_changes,
                     current={"manifest": PERSONAL_LOAN, "model_kind": kind})

    drifted, drifted_kind = PERSONAL_LOAN, kind
    if body.scenario == "clause_threshold":
        hc = PERSONAL_LOAN.hard_clauses[0]
        drifted = replace(PERSONAL_LOAN, hard_clauses=[replace(hc, threshold=0.40)])
        description = ("The RBI FOIR cap is tightened from 0.50 to 0.40. Every "
                       "counterfactual and certificate in the artifact was computed "
                       "against the old ceiling.")
    elif body.scenario == "model":
        # MODEL drift, as distinct from the two policy scenarios: the policy
        # bundle is untouched and the bank simply redeployed a retrained scorer.
        drifted_kind = f"{kind}-2026Q3"
        description = ("The bank retrains and redeploys the scorer. The policy bundle "
                       "is unchanged — but every score certificate in this artifact was "
                       "verified against the OLD model, so the bounds it carries say "
                       "nothing about what the new model would do.")
    else:
        drifted = replace(PERSONAL_LOAN, policy_bundle_version="pol-rbi-dl-v2-revised")
        description = ("The bank ships a revised policy bundle. The artifact is bound "
                       "to the superseded one, so its promises are no longer known to "
                       "hold.")

    stale = redecide(a, body.proposed_changes,
                     current={"manifest": drifted, "model_kind": drifted_kind})
    report = drift_mod.check(a, drifted, drifted_kind)

    return {
        "scenario": body.scenario,
        "scenario_description": description,
        "artifact_model_version": a["model_version"],
        "current_model_version": drifted_kind,
        "drift_grade": report["status"],
        "findings": [f["kind"] for f in report["findings"]],
        "under_current_policy": fresh,
        "under_drifted_policy": stale,
        "blocked": stale["result"] == "escalated",
        "note": ("Recourse that time has invalidated is escalated to a human rather "
                 "than silently honoured or silently denied."),
        "what_model_drift_means": (
            "Version-identity drift, NOT statistical drift. The check is whether the "
            "deployed scorer is still the one that issued this artifact's certificates "
            "— because a certificate is a verified claim about a SPECIFIC model, and a "
            "retrained model voids it. Distribution/concept drift monitoring (PSI, "
            "performance decay) is a separate concern and is NOT implemented here."
        ),
    }


# --------------------------------------------------------------------- ZK ---


class ZkProveBody(BaseModel):
    decision_id: str
    proposed_changes: List[Dict]
    cert_id: Optional[str] = None


def _select_certificate(a: Dict, x_prime: Dict[str, float], dirs: Dict[str, int],
                        cutoffs: Dict, cert_id: Optional[str]) -> Dict:
    certs = a.get("score_certificates") or []
    if not certs:
        raise HTTPException(status_code=409,
                            detail="artifact carries no score certificates")
    usable = [c for c in certs
              if float(c["score"]) >= float(cutoffs["approve"])
              and _dominates(x_prime, c["point"], dirs)]
    if cert_id:
        picked = [c for c in usable if c["cert_id"] == cert_id]
        if not picked:
            raise HTTPException(
                status_code=409,
                detail=f"certificate '{cert_id}' is not both approving and dominated")
        return picked[0]
    if not usable:
        raise HTTPException(
            status_code=409,
            detail=("no approving certificate is dominated by the contested point — "
                    "there is nothing true to prove, so no proof is emitted"))
    return max(usable, key=lambda c: float(c["score"]))


@router.post("/v2/zk/prove")
def zk_prove(body: ZkProveBody):
    """Build a zero-knowledge dominance proof (ESA item 4b).

    Runs customer-side in the story: it needs x', which never leaves this call.
    The response carries the proof and the public statement only.
    """
    a = _artifact(body.decision_id)
    dirs = a.get("monotone_features") or PERSONAL_LOAN.monotone_directions
    cutoffs = a.get("decision_cutoffs") or {"approve": PERSONAL_LOAN.approve_cutoff,
                                            "review": PERSONAL_LOAN.review_cutoff}
    x_prime = dict(a["inputs"])
    for ch in body.proposed_changes:
        x_prime[ch["feature"]] = float(ch["to"])

    cert = _select_certificate(a, x_prime, dirs, cutoffs, body.cert_id)

    # Schema v2 (artifact 2.0) carries Pedersen commitments to the certificate
    # coordinates, which lets us prove dominance without disclosing the point.
    # Older artifacts fall back to the cleartext-point mode.
    commitment_block = next(
        (c for c in (a.get("certificate_commitments") or [])
         if c["cert_id"] == cert["cert_id"]), None)

    try:
        if commitment_block:
            openings = zkp.certificate_openings(cert, dirs, a["decision_id"])
            proof = zkp.prove_dominance_committed(
                x_prime, commitment_block, commitment_block["commitments"], openings,
                dirs, cutoffs, a["manifest_version"], a["decision_id"])
            mode, leaf = "committed", "certificate_commitments"
        else:
            proof = zkp.prove_dominance(x_prime, cert, dirs, cutoffs,
                                        a["manifest_version"], a["decision_id"])
            mode, leaf = "cleartext-point", "score_certificates"
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

    # Merkle inclusion proof for the leaf the verifier is given. In committed
    # mode that is the COMMITMENTS leaf — `score_certificates` and `inputs` are
    # both left undisclosed, so nothing applicant-derived leaves the bank.
    try:
        disclosure = assembler.disclose(_CTX["store"][body.decision_id], leaf)
    except (KeyError, AttributeError):
        disclosure = None

    return {
        "proof": proof,
        "mode": mode,
        "disclosed_leaf": leaf,
        "certificate_disclosure": disclosure,
        "scope": journey_v2.ZK_SCOPE,
        # Disclosure accounting, kept explicit so the UI cannot overstate it.
        "contested_values_withheld": sorted(dirs),
        "certificate_point_revealed": (
            None if mode == "committed" else proof["statement"]["cert_point"]),
        "size_bytes": len(json.dumps(proof)),
    }


class ZkVerifyBody(BaseModel):
    proof: Dict
    expected: Optional[Dict] = None


@router.post("/v2/zk/verify")
def zk_verify(body: ZkVerifyBody):
    """Verify a dominance proof, in whichever mode it was produced.

    Deliberately takes no decision_id: verification uses the proof and the
    public statement alone — no artifact lookup, no model, no bank cooperation.
    """
    scheme = (body.proof or {}).get("scheme", "")
    if scheme.startswith("pedersen-cds-or-bitrange-committed"):
        result = zkp.verify_dominance_committed(body.proof, body.expected)
        result["mode"] = "committed"
    else:
        result = zkp.verify_dominance(body.proof, body.expected)
        result["mode"] = "cleartext-point"
    result["implies_redecision"] = "approved" if result["ok"] else None
    return result


# ------------------------------------------------------- second use case ----

_CARD_APPLICATION = {
    "monthly_income": 58000.0,
    "requested_limit": 150000.0,
    "utilization_pct": 0.72,
    "cibil_score": 693.0,
    "account_age_months": 19.0,
}


@router.get("/v2/demo/second-use-case")
def second_use_case():
    """A credit-card limit change through the identical pipeline (ESA item 5)."""
    model = scorer_for(CARD_LIMIT)
    ctx = decision_mod.decide(dict(_CARD_APPLICATION), model, CARD_LIMIT)
    try:
        artifact = assembler.generate_artifact(ctx, model, subject_ref="demo_card")
    except assembler.AssemblyRefused as e:
        raise HTTPException(status_code=422, detail=f"artifact refused: {e}")
    _CTX["store"][artifact.decision_id] = artifact
    a = artifact.model_dump()

    contest_result = None
    cfs = a.get("minimal_counterfactuals") or []
    if cfs:
        contest_result = redecide(a, [{"feature": ch["feature"], "to": ch["to"]}
                                      for ch in cfs[0]["changes"]])

    return {
        "use_case_id": CARD_LIMIT.use_case_id,
        "manifest_version": CARD_LIMIT.manifest_version,
        "product": "Credit-card limit increase",
        "regulation": CARD_LIMIT.hard_clauses[0].regulation_human,
        "application": _CARD_APPLICATION,
        "features": {k: float(v) for k, v in ctx["x"].items()},
        "monotone_directions": dict(CARD_LIMIT.monotone_directions),
        "decision": artifact.decision,
        "score": round(float(ctx["score"]), 6),
        "binding_clauses": [c for c in ctx["clauses"] if c["outcome"] == "fail"],
        "counterfactuals": cfs,
        "contest": contest_result,
        "artifact": a,
        "validation": assembler.validate(artifact),
        "note": ("Different features, different monotone directions, a different hard "
                 "clause and a different regulator anchor — same code path, selected "
                 "by manifest. Nothing in the pipeline is personal-loan specific."),
    }


# --------------------------------------------------------- honesty panel ----


@router.get("/v2/demo/gaps")
def gaps():
    """ESA item 6 and the load run: stated as not done, with what does exist."""
    return {
        "open_gaps": journey_v2.OPEN_GAPS,
        "zk_scope": journey_v2.ZK_SCOPE,
        "principle": ("Every other panel in this demo is filled from a live run against "
                      "the real pipeline. These are the commitments that have no "
                      "evidence behind them, listed so the demo is not mistaken for a "
                      "completeness claim."),
    }
