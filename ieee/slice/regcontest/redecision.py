"""Re-Decisioning Runtime (Algorithm 6) — the soundness-critical module.

DESIGN INVARIANT: this module never imports or calls the scoring model.
A decision is auto-emitted only where monotonicity makes it provably correct.

Phase-1 (mode="witness"): auto-APPROVE only when the contested inputs dominate
a pre-computed counterfactual witness; adverse-direction changes escalate.

Phase-2 (mode="certificates", default — ESA item 1, region enlargement): the
artifact carries a lattice of score certificates (points with generation-time
verified scores). Monotonicity turns every comparable certificate into a bound:

    x' dominates cert  =>  score(x') >= cert.score      (lower bound)
    cert dominates x'  =>  score(x') <= cert.score      (upper bound)

If the bounds pin the decision band, the runtime auto-decides — approve,
manual_review or reject — still without the model, in either direction of
change. Everything unprovable escalates, so Theorem 2 (escalation
completeness) is preserved; the region R(A) is strictly enlarged.

Drift guard (ESA item 2): when the caller supplies the current deployment
context, a stale artifact (policy/threshold/model drift) escalates instead of
being replayed — recourse that time invalidated is never silently honoured.
"""

from __future__ import annotations
import time
from typing import Dict, List, Optional

from . import drift as drift_mod
from .certificates import score_bounds
from .manifests import Manifest, PERSONAL_LOAN, REGISTRY
from .policy import reeval_hard_clauses, hard_violated
from .signing import SIGNER

ESCALATE = "escalated"


def _apply(inputs: Dict[str, float], changes: List[Dict]) -> Dict[str, float]:
    x = dict(inputs)
    for ch in changes:
        x[ch["feature"]] = float(ch["to"])
    return x


def _dominates_witness(x_prime: Dict[str, float], cf: Dict, dirs: Dict[str, int]) -> bool:
    """Phase-1 test: x' at least as favourable as the CF witness on every CF feature."""
    for ch in cf["changes"]:
        f = ch["feature"]
        d = dirs[f]
        if x_prime[f] * d < float(ch["to"]) * d - 1e-9:
            return False
    return True


def redecide(artifact, changes: List[Dict], mode: str = "certificates",
             current: Optional[Dict] = None) -> Dict:
    """artifact: a schema.Artifact (or dict). changes: [{feature, to}, ...].

    mode: "certificates" (Phase-2 region) or "witness" (Phase-1 region, kept
    for the E4 region-size comparison).
    current: optional {"manifest": Manifest, "model_kind": str} deployment
    context; when given, a drift-stale artifact escalates.
    """
    t0 = time.perf_counter()
    a = artifact if isinstance(artifact, dict) else artifact.model_dump()

    # 0. Integrity
    payload = {k: v for k, v in a.items() if k != "signature"}
    if not (a.get("signature") and SIGNER.verify(payload, a["signature"])):
        return _out(ESCALATE, "artifact signature invalid", t0)

    # 0b. Drift guard — stale promises are never replayed.
    if current is not None:
        report = drift_mod.check(a, current.get("manifest"), current.get("model_kind"))
        if report["status"] == "stale":
            kinds = sorted({f["kind"] for f in report["findings"]})
            return _out(ESCALATE, f"artifact is stale under current deployment: {kinds}",
                        t0, drift=report)

    manifest = REGISTRY.get(a["manifest_version"], PERSONAL_LOAN)
    dirs = a.get("monotone_features") or manifest.monotone_directions
    inputs = a["inputs"]

    # 1. Region test — every changed feature must be monotone (in F_mu),
    # UNLESS the artifact carries box certificates (IEEE track, B2): boxes give
    # sound ensemble bounds with no monotonicity assumption, so non-F_mu
    # changes fall through to the box-membership path instead of escalating.
    has_boxes = mode != "witness" and bool(a.get("box_certificates"))
    outside_mu = [ch["feature"] for ch in changes if ch["feature"] not in dirs]
    if outside_mu and not has_boxes:
        return _out(ESCALATE,
                    f"feature '{outside_mu[0]}' is outside the re-decidable region", t0)
    if mode == "witness":
        for ch in changes:
            f = ch["feature"]
            delta = float(ch["to"]) - float(inputs[f])
            if delta * dirs[f] < 0:
                return _out(ESCALATE, f"change to '{f}' is in the adverse direction", t0)

    x_prime = _apply(inputs, changes)

    # 2. Policy side — re-evaluate hard monotone clauses analytically (no model).
    clauses2 = reeval_hard_clauses(a["bound_policy_clauses"], x_prime, manifest)
    if hard_violated(clauses2):
        return _out("rejected", "hard policy constraint still violated", t0,
                    metrics=_metrics(clauses2))

    # 3. Model side — bound the score without invoking the model.
    if mode != "witness" and not outside_mu and a.get("score_certificates"):
        cutoffs = a.get("decision_cutoffs") or {"approve": manifest.approve_cutoff,
                                                "review": manifest.review_cutoff}
        lower, upper = score_bounds(x_prime, a["score_certificates"], dirs)
        if lower is not None and lower >= cutoffs["approve"]:
            return _out("approved",
                        f"certificate lower bound {lower} clears the approve cutoff "
                        f"{cutoffs['approve']}; monotonicity guarantees approval "
                        f"without re-invoking the model",
                        t0, score_bounds=[lower, upper], metrics=_metrics(clauses2))
        if upper is not None and upper < cutoffs["review"]:
            return _out("rejected",
                        f"certificate upper bound {upper} is below the review cutoff "
                        f"{cutoffs['review']}; monotonicity guarantees rejection "
                        f"without re-invoking the model",
                        t0, score_bounds=[lower, upper], metrics=_metrics(clauses2))
        if (lower is not None and upper is not None
                and lower >= cutoffs["review"] and upper < cutoffs["approve"]):
            return _out("manual_review",
                        f"score provably inside the manual-review band "
                        f"[{cutoffs['review']}, {cutoffs['approve']})",
                        t0, score_bounds=[lower, upper], metrics=_metrics(clauses2))
        if not has_boxes:
            return _out(ESCALATE,
                        "policy satisfied but certificate bounds do not pin the decision "
                        "band — approval not provable without the model",
                        t0, score_bounds=[lower, upper], metrics=_metrics(clauses2))

    # 3b. Cutoff-free band certificates (IEEE track, C1): decisions from band
    # labels + dominance alone; the artifact carries no numeric scores/cutoffs.
    if mode != "witness" and not outside_mu and a.get("band_certificates"):
        lo_rank, up_rank = -1, 3
        for c in a["band_certificates"]:
            if all(x_prime[f] * d >= c["point"][f] * d - 1e-9 for f, d in dirs.items()):
                lo_rank = max(lo_rank, int(c["band"]))
            if all(c["point"][f] * d >= x_prime[f] * d - 1e-9 for f, d in dirs.items()):
                up_rank = min(up_rank, int(c["band"]))
        if lo_rank == 2:
            return _out("approved", "a dominated band certificate carries the approve band; "
                        "monotonicity guarantees approval without the model",
                        t0, metrics=_metrics(clauses2))
        if up_rank == 0:
            return _out("rejected", "a dominating band certificate carries the reject band",
                        t0, metrics=_metrics(clauses2))
        if lo_rank >= 1 and up_rank <= 1:
            return _out("manual_review", "band certificates pin the review band",
                        t0, metrics=_metrics(clauses2))

    # 3c. Box certificates (IEEE track, B2): sound tree-ensemble bounds over a
    # box containing x' — no monotonicity assumption; covers non-F_mu changes.
    if has_boxes:
        from .boxbounds import box_decide
        bd = box_decide(x_prime, a["box_certificates"])
        if bd is not None:
            name = {0: "rejected", 1: "manual_review", 2: "approved"}[bd]
            return _out(name, "contested point lies inside a decisive box certificate; "
                        "exact ensemble bounds pin the decision band without the model",
                        t0, metrics=_metrics(clauses2))
        return _out(ESCALATE, "no certificate (dominance or box) pins the decision band",
                    t0, metrics=_metrics(clauses2))
    if mode != "witness" and a.get("band_certificates"):
        return _out(ESCALATE, "band certificates do not pin the decision band",
                    t0, metrics=_metrics(clauses2))

    # 3'. Phase-1 fallback — witness domination (also used for v0.1 artifacts).
    for cf in a.get("minimal_counterfactuals", []):
        if _dominates_witness(x_prime, cf, dirs):
            return _out("approved",
                        f"contested inputs dominate witness {cf['cf_id']}; "
                        f"monotonicity guarantees approval without re-invoking the model",
                        t0, witness=cf["cf_id"], metrics=_metrics(clauses2))

    return _out(ESCALATE,
                "policy satisfied but no counterfactual witness is dominated — "
                "approval not provable without the model", t0, metrics=_metrics(clauses2))


class CutoffBearingArtifact(Exception):
    """Raised when a cutoff-free re-decision is asked to read a cutoff-bearing artifact."""


def redecide_cutoff_free(artifact, changes: List[Dict],
                         current: Optional[Dict] = None) -> Dict:
    """Strict cutoff-free re-decision.

    `redecide()` above is permissive: it serves band/box artifacts and the older
    raw-score artifacts through one entry point, and for the latter it falls back
    to the manifest's numeric cutoffs when the artifact carries none. That
    fallback is correct for the raw-score channel, but it means `redecide()`
    alone cannot witness the cutoff-free property — the runtime still has a path
    that reads thresholds.

    This entry point closes that gap, so the claim is enforced rather than
    documented:

      * it REFUSES any artifact carrying `score_certificates` or
        `decision_cutoffs`, rather than silently taking the raw-score path;
      * it decides from band labels and box membership only, so no numeric
        threshold is read from the artifact OR from the manifest.

    The bank-side manifest still holds cutoffs — it must, to score new
    applications — but nothing on this path consults them. Bands were assigned
    against those cutoffs once, at generation time, on the bank's side.

    Raises CutoffBearingArtifact if the artifact is not cutoff-free.
    """
    a = artifact if isinstance(artifact, dict) else artifact.model_dump()
    leaked = [f for f in ("score", "decision_cutoffs", "score_certificates")
              if a.get(f) is not None]
    if leaked:
        raise CutoffBearingArtifact(
            f"artifact carries cutoff-bearing field(s) {leaked}; use redecide() for "
            "raw-score artifacts, or strip them with "
            "assembler.to_cutoff_free_artifact() first")
    if not (a.get("band_certificates") or a.get("box_certificates")):
        raise CutoffBearingArtifact(
            "artifact carries neither band nor box certificates; there is nothing "
            "for a cutoff-free runtime to decide from")
    return redecide(a, changes, mode="certificates", current=current)


def _metrics(clauses: List[Dict]) -> Dict[str, float]:
    return {c.get("metric_id") or c["clause_id"]: c["actual_value"] for c in clauses}


def _out(result, reason, t0, **extra):
    out = {"result": result, "reason": reason, "model_invoked": False,
           "latency_ms": round((time.perf_counter() - t0) * 1000, 3)}
    out.update(extra)
    return out
