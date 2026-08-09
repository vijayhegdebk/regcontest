"""FastAPI service exposing the vertical slice.

    POST /v1/decide               -> {decision, artifact}
    GET  /v1/artifacts/{id}       -> signed artifact
    POST /v1/artifacts/{id}/verify-> validation result
    POST /v1/contest              -> {result | escalated, ...}  (no model re-query)

Run: uvicorn regcontest.service:app --reload
"""

from __future__ import annotations
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import assembler, decision as decision_mod, regulation
from .model import load_model
from .redecision import redecide
from .schema import Application, Artifact

app = FastAPI(title="RegContest — Phase-1 Vertical Slice", version="0.1.0")
_MODEL = load_model()
_STORE: Dict[str, Artifact] = {}


class ContestBody(BaseModel):
    decision_id: str
    proposed_changes: List[Dict]   # [{"feature": "...", "to": <num>}, ...]


@app.get("/")
def root():
    return {"service": "regcontest-slice", "model": getattr(_MODEL, "kind", "unknown"),
            "endpoints": ["/v1/decide", "/v1/artifacts/{id}", "/v1/artifacts/{id}/verify", "/v1/contest"]}


@app.post("/v1/decide")
def decide(application: Application):
    ctx = decision_mod.decide(application.model_dump(exclude_none=True), _MODEL)
    try:
        artifact = assembler.generate_artifact(ctx, _MODEL,
                                               subject_ref=application.subject_ref or "cust_demo")
    except (assembler.AssemblyRefused, regulation.RegulationCoverageError) as e:
        # Gate refusal is the designed behaviour (under-compliance is
        # unemittable), so it is a 422 for the caller — never a 500.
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
