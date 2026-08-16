"""Artifact assembler (Algorithm 2) + validation (Algorithm 7).

Two hard gates: (1) derivation-tree input-completeness, (2) RBI §6 coverage.
On either failure the assembler refuses to emit and the decision downgrades to
manual_review — no partial or non-compliant artifact is ever released.

Phase-2 additions (artifact v0.2): score certificates (region enlargement),
decision cutoffs, optional multi-agent trace, and a Merkle root over the
artifact fields (selective disclosure) signed alongside the full signature.
"""

from __future__ import annotations
import hashlib
import datetime as _dt
from typing import Dict, List

from . import (certificates, config, counterfactual, derivation, evidence,
               merkle, regulation, zkp)
from .manifests import PERSONAL_LOAN
from .schema import Artifact
from .signing import SIGNER, canonical


class AssemblyRefused(Exception):
    pass


def _decision_id(payload: dict) -> str:
    h = hashlib.sha256(canonical(payload)).hexdigest()
    return "dec_" + h[:12]


def generate_artifact(ctx: Dict, model, subject_ref: str = "cust_demo") -> Artifact:
    """ctx is the dict returned by decision.decide() or flows.run_flow()."""
    m = ctx.get("manifest") or PERSONAL_LOAN
    decision = ctx["decision"]
    x, clauses, score, contribs = ctx["x"], ctx["clauses"], ctx["score"], ctx["contribs"]

    tree = derivation.build(x, clauses, score, contribs, m)
    if not derivation.is_input_complete(tree, required=set(m.features)):
        raise AssemblyRefused("derivation tree is not input-complete")

    cfs = counterfactual.generate(x, model, m) if decision == "rejected" else []
    appeal = evidence.compose(cfs, m) if decision == "rejected" else None
    certs = certificates.generate(x, score, model, cfs, m) if decision == "rejected" else None

    mapping = regulation.build_mapping(decision, clauses, appeal, cfs)
    regulation.assert_coverage(mapping)  # raises RegulationCoverageError if incomplete

    inputs = {f: float(x[f]) for f in m.features}
    body = {
        "artifact_version": config.ARTIFACT_VERSION,
        "use_case_id": m.use_case_id,
        "issued_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="milliseconds"),
        "decision": decision,
        "manifest_version": m.manifest_version,
        "policy_bundle_version": m.policy_bundle_version,
        "model_version": getattr(model, "kind", "unknown"),
        "subject_ref": hashlib.sha256(subject_ref.encode()).hexdigest()[:16],
        "inputs": inputs,
        "monotone_features": dict(m.monotone_directions),
        "bound_policy_clauses": clauses,
        "minimal_counterfactuals": cfs,
        "appeal_path": appeal,
        "causal_derivation": tree,
        "regulation_mapping": mapping,
        "score_certificates": certs,
        "decision_cutoffs": {"approve": m.approve_cutoff, "review": m.review_cutoff},
        "agent_trace": ctx.get("agent_trace"),
    }
    body["decision_id"] = _decision_id(body)

    # v2.0: commit to every certificate coordinate. Derived AFTER decision_id
    # because the blinding factors are bound to it, and BEFORE the Merkle root
    # so the commitments get their own disclosable leaf. The key must always be
    # present (None when there are no certificates), otherwise the leaf set here
    # and in signing_payload() would differ and the root would not reproduce.
    body["certificate_commitments"] = [
        {"cert_id": c["cert_id"],
         "score": c["score"],
         "commitments": zkp.commit_certificate_point(
             c, m.monotone_directions, body["decision_id"])}
        for c in certs
    ] if certs else None

    body["merkle_root"] = merkle.root(body)
    body["merkle_root_signature"] = SIGNER.sign(
        {"decision_id": body["decision_id"], "merkle_root": body["merkle_root"]})

    artifact = Artifact(**body)
    artifact.signature = SIGNER.sign(artifact.signing_payload())
    return artifact


def validate(artifact: Artifact) -> Dict[str, bool]:
    """Algorithm 7: signature + completeness + §6 coverage + schema conformance."""
    sig_ok = bool(artifact.signature) and SIGNER.verify(artifact.signing_payload(), artifact.signature)
    complete = derivation.is_input_complete(artifact.causal_derivation,
                                            required=set(artifact.inputs))
    cov_ok = all(v["satisfied"] for v in artifact.regulation_mapping.values())
    merkle_ok = (artifact.merkle_root is None or
                 artifact.merkle_root == merkle.root(artifact.signing_payload()))
    return {
        "signature_valid": sig_ok,
        "derivation_complete": complete,
        "rbi6_coverage_full": cov_ok,
        "merkle_root_valid": merkle_ok,
        "valid": sig_ok and complete and cov_ok and merkle_ok,
    }


def disclose(artifact: Artifact, field: str) -> Dict:
    """Selective disclosure: reveal ONE artifact field with an inclusion proof.
    A verifier checks it against the signed Merkle root — nothing else leaks."""
    payload = artifact.signing_payload()
    return {
        "decision_id": artifact.decision_id,
        "field": field,
        "value": payload[field],
        "proof": merkle.prove(payload, field),
        "merkle_root": artifact.merkle_root,
        "merkle_root_signature": artifact.merkle_root_signature,
    }


def verify_disclosure(disclosure: Dict) -> bool:
    """Third-party check: signed root + inclusion proof -> the field is genuine."""
    root_ok = SIGNER.verify(
        {"decision_id": disclosure["decision_id"], "merkle_root": disclosure["merkle_root"]},
        disclosure["merkle_root_signature"])
    return root_ok and merkle.verify_disclosure(
        disclosure["merkle_root"], disclosure["field"],
        disclosure["value"], disclosure["proof"])
