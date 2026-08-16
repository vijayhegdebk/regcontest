"""FastAPI service exposing the vertical slice.

    POST /v1/decide               -> {decision, artifact}
    GET  /v1/artifacts/{id}       -> signed artifact
    POST /v1/artifacts/{id}/verify-> validation result
    POST /v1/contest              -> {result | escalated, ...}  (no model re-query)

Demo endpoints backing the showcase UI (presentation only, see demo.py):

    GET  /v1/demo/bank            -> fictional bank profile + architecture map
    GET  /v1/demo/personas        -> demo applicants (no payloads)
    GET  /v1/demo/journey         -> the narrated step script
    POST /v1/demo/personas/{id}/decide -> run a persona through the real pipeline

Run: uvicorn regcontest.service:app --reload
"""

from __future__ import annotations
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from . import assembler, decision as decision_mod, demo as demo_mod, service_v2
from .config import APPROVE_CUTOFF, FOIR_CAP, REVIEW_CUTOFF
from .model import load_model
from .redecision import redecide
from .schema import Application, Artifact

app = FastAPI(title="RegContest — Phase-1 Vertical Slice", version="0.1.0")

# The showcase UI is served by Vite on a different origin during development.
# Vite is also configured to proxy /v1, so this is a convenience for the case
# where someone opens the UI build directly against a running service.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5180", "http://127.0.0.1:5180",
                   "http://localhost:4173", "http://127.0.0.1:4173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_MODEL = load_model()
_STORE: Dict[str, Artifact] = {}

# v2 surface (regcontest/service_v2.py) — additive: it shares this store and
# model, adds no decision logic, and leaves every /v1 route untouched.
service_v2.bind(_STORE, _MODEL)
app.include_router(service_v2.router)


class ContestBody(BaseModel):
    decision_id: str
    proposed_changes: List[Dict]   # [{"feature": "...", "to": <num>}, ...]


@app.get("/")
def root():
    return {"service": "regcontest-slice", "model": getattr(_MODEL, "kind", "unknown"),
            "endpoints": ["/v1/decide", "/v1/artifacts/{id}", "/v1/artifacts/{id}/verify",
                          "/v1/contest", "/v1/demo/bank", "/v1/demo/personas",
                          "/v1/demo/journey"]}


@app.post("/v1/decide")
def decide(application: Application):
    ctx = decision_mod.decide(application.model_dump(exclude_none=True), _MODEL)
    try:
        artifact = assembler.generate_artifact(ctx, _MODEL,
                                               subject_ref=application.subject_ref or "cust_demo")
    except assembler.AssemblyRefused as e:
        raise HTTPException(status_code=422, detail=f"artifact refused: {e}")
    _STORE[artifact.decision_id] = artifact
    return {"decision": artifact.decision, "artifact": artifact.model_dump()}


@app.get("/v1/artifacts/{decision_id}")
def get_artifact(decision_id: str):
    a = _STORE.get(decision_id)
    if not a:
        raise HTTPException(status_code=404, detail="unknown decision_id")
    return a.model_dump()


@app.post("/v1/artifacts/{decision_id}/verify")
def verify(decision_id: str):
    a = _STORE.get(decision_id)
    if not a:
        raise HTTPException(status_code=404, detail="unknown decision_id")
    return assembler.validate(a)


@app.post("/v1/contest")
def contest(body: ContestBody):
    a = _STORE.get(body.decision_id)
    if not a:
        raise HTTPException(status_code=404, detail="unknown decision_id")
    return redecide(a, body.proposed_changes)


@app.get("/v1/artifacts/{decision_id}/disclose/{field}")
def disclose(decision_id: str, field: str):
    """Selective disclosure (Phase-2): one field + Merkle proof, nothing else."""
    a = _STORE.get(decision_id)
    if not a:
        raise HTTPException(status_code=404, detail="unknown decision_id")
    try:
        return assembler.disclose(a, field)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ----------------------------------------------------------- demo surface ---
# Backs the showcase UI. These endpoints add no decision logic: the persona
# route runs the same decide() + generate_artifact() path as /v1/decide, so
# whatever the UI displays is what the real pipeline produced.


@app.get("/v1/demo/bank")
def demo_bank():
    return {
        "bank": demo_mod.DEMO_BANK,
        "architecture": demo_mod.ARCHITECTURE,
        "thresholds": {"approve_cutoff": APPROVE_CUTOFF,
                       "review_cutoff": REVIEW_CUTOFF,
                       "foir_cap": FOIR_CAP},
        "model_kind": getattr(_MODEL, "kind", "unknown"),
    }


@app.get("/v1/demo/personas")
def demo_personas():
    return {"personas": demo_mod.persona_summary()}


@app.get("/v1/demo/journey")
def demo_journey():
    return {"steps": demo_mod.JOURNEY_STEPS}


@app.post("/v1/demo/personas/{persona_id}/decide")
def demo_persona_decide(persona_id: str):
    """Run one demo persona through the real pipeline and store the artifact.

    Returns the decision, the artifact, its validation result, and the trace
    fields the UI narrates (score, FOIR, binding clause). `band_matches_note`
    reports whether the live outcome still matches the persona's documented
    expectation -- surfaced rather than hidden, so a retrained model shows up
    in the UI instead of silently invalidating the script.
    """
    p = demo_mod.PERSONA_BY_ID.get(persona_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"unknown persona '{persona_id}'")

    ctx = decision_mod.decide(dict(p["application"]), _MODEL)
    try:
        artifact = assembler.generate_artifact(ctx, _MODEL, subject_ref=f"demo_{persona_id}")
    except assembler.AssemblyRefused as e:
        raise HTTPException(status_code=422, detail=f"artifact refused: {e}")
    _STORE[artifact.decision_id] = artifact

    binding = [c for c in ctx["clauses"] if c["outcome"] == "fail"]
    return {
        "persona": {k: v for k, v in p.items() if k != "application"},
        "application": p["application"],
        "decision": artifact.decision,
        "score": round(float(ctx["score"]), 6),
        "features": {k: float(v) for k, v in ctx["x"].items()},
        "binding_clauses": binding,
        "contributions": ctx["contribs"],
        "artifact": artifact.model_dump(),
        "validation": assembler.validate(artifact),
        "band_matches_note": artifact.decision == p["expected_band"],
        "expected_band": p["expected_band"],
    }
