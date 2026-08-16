"""Zero-knowledge proof of certificate dominance (Phase-2 v2, ESA item 4b).

WHAT THIS CLOSES
----------------
`merkle.py` gave the artifact a commitment + selective disclosure: a holder can
reveal ONE field with an inclusion proof. That is a commitment scheme, not a
zero-knowledge one -- disclosing a field reveals its value. ESA item 4 was
therefore only half done ("ZKP-amenable schema; zero-knowledge predicates
later"). This module builds the missing half.

THE PREDICATE
-------------
The re-decision runtime auto-approves when the contested point x' dominates a
score certificate c whose generation-time-verified score clears the approve
cutoff (see `certificates.py` / `redecision.py`). Dominance is a conjunction of
per-feature inequalities in the monotone directions:

    for every monotone feature f:   d_f * x'_f  >=  d_f * c_f

Each conjunct is an inequality on a secret value against a PUBLIC constant, so
the whole statement is provable in zero knowledge with Pedersen commitments and
a bit-decomposition range proof. The one NEW thing a verifier learns is a single
bit -- "dominance holds" -- and therefore, by the soundness theorem, that the
correct re-decision is APPROVE. It learns nothing about x' itself: neither the
contested values nor the margin by which they clear the certificate.

TWO MODES -- AND WHY THE SECOND ONE EXISTS
------------------------------------------
`prove_dominance` / `verify_dominance`  (cleartext-point mode, artifact <= 0.2)
    The certificate point travels in the public statement. Score certificates
    are built by perturbing the applicant's own inputs -- `cert_base` IS the
    original input vector -- so revealing one discloses her position AT DECISION
    TIME. Hidden: her CONTESTED position x' and her margin over the bar.
    Kept for artifacts issued before schema v2.

`prove_dominance_committed` / `verify_dominance_committed`   (artifact 2.0)
    The assembler publishes a Pedersen commitment D_f per certificate
    coordinate; the statement carries NO cert_point. Dominance is proved against
    the committed point, the slack commitment being formed homomorphically:

        d=+1:  C_delta = X_f * D_f^-1        (value  qx - qc)
        d=-1:  C_delta = D_f * X_f^-1        (value  qc - qx)

    The verifier recomputes C_delta from the bank's published D_f and the
    prover's X_f and checks the range proof on it, learning neither operand.
    This closes the decision-time leak: nothing about the applicant -- at
    decision time or after contesting -- appears in what the verifier receives.

HOW IT COMPOSES WITH WHAT ALREADY EXISTS
----------------------------------------
    1. Bank signs the artifact, including `merkle_root`          (assembler)
    2. Customer discloses ONLY the `score_certificates` leaf     (merkle.py)
       + `decision_cutoffs` leaf, each with an inclusion proof.
       `inputs` is NEVER disclosed.
    3. Customer proves, in zero knowledge, that their x'
       dominates a named certificate from that leaf             (this module)
    4. Verifier concludes the re-decision is APPROVE.

Step 4 needs no model, no bank cooperation, and no applicant financials. That
is the customer-side recourse property the project is about, with the privacy
leak that the cleartext `inputs` field otherwise forces removed.

CONSTRUCTION
------------
Group      Schnorr group: 2048-bit prime p, 256-bit prime order q subgroup,
           generated below and verified at import (see `selftest_group`).
           g is a generator of the order-q subgroup; h is derived by hashing a
           fixed domain-separation string into the subgroup, so log_g(h) is
           unknown to everybody -- required for Pedersen binding.
Commitment Pedersen: C = g^v * h^r mod p. Perfectly hiding, computationally
           binding under discrete log.
Range      v in [0, 2^n): commit to each bit, prove each bit is 0 or 1 with a
           Chaum-Pedersen OR-proof (CDS disjunction), and let the verifier
           check prod C_i^(2^i) == C, which pins the linear relation.
Challenge  Fiat-Shamir over a transcript that includes the group parameters
           AND the full public statement, so a proof cannot be replayed against
           a different certificate, manifest or cutoff.

QUANTISATION (and why it stays sound)
-------------------------------------
Range proofs need integers, and features are floats. Each feature declares a
public unit u (see ZK_UNITS). We prove dominance on quantised values, rounding
each side AWAY from the claim:

    d=+1 (higher is better):  floor(x'/u) >= ceil(c/u)  ==>  x' >= c
    d=-1 (lower is better):   ceil(x'/u)  <= floor(c/u) ==>  x' <= c

Both implications are exact, so a verified proof always implies real-valued
dominance. The rounding is conservative in the safe direction: a point that
dominates by less than one unit may fail to prove, which escalates. It can
never certify a point that does not dominate.

COST (measured, not estimated -- see tests/test_v2.py::test_zk_cost)
--------------------------------------------------------------------
Zero knowledge is not free. Non-ZK re-decision is sub-millisecond; a dominance
proof over the personal-loan manifest is ~63 bits of range proof and takes
roughly a second to build and verify in pure Python. The demo reports both
numbers side by side rather than hiding the premium.

SCOPE / NON-CLAIMS
------------------
- Prototype cryptography for a thesis artifact: constant-time behaviour, side
  channels and formal proof extraction are OUT of scope and not claimed.
- Soundness of the SIGMA PROTOCOL is standard (CDS-OR + Pedersen); it is not
  machine-checked here. What the tests assert is completeness, and rejection of
  tampered/forged/replayed proofs.
- This proves dominance over a certificate. It does not prove anything about
  the model beyond what the signed certificate already asserts.
"""

from __future__ import annotations

import hashlib
import math
import os
import secrets
import time
from typing import Dict, List, Optional, Tuple

# --------------------------------------------------------------- the group ---
# Generated with a 64-round Miller-Rabin search (scratch script), then verified
# at import by `selftest_group()`: q prime, p prime, q | p-1, ord(g) = q.

_P = 16594431156958099113000568225145587457473305750741653077823642750092941394992049269019373188293950831590020351214403298962406263299914404759628949103409727072995987013853099615414800721266862842040918536141162530141202058286697255213644875328599116435802459845522364814702532253040676596865230842307857384447253839965171350000699998032573037762593023169254207803663643340571992359138177209517288302038409573705839005564106619943785117279286384173446914917380524737275802334054985910468435948500853507532650839798902503259291741738729647281506701868963712063047284081099254016720115422794233301214542559841490539408623
_Q = 98103648947547970364062015171426008817325222308111345566404130750050079357559
_G = 9163148167584045686476258178623832139826000219708874455478183484153374198064069092415088122126979215956752716154697964904359386228886580472329645522884008350240670470155168857369403143715952929488731940283723620575960747507166711042821223081353074878036168048481653897128726403296453732673163947720218998228204002226393767901249904769691251769077440841994590339454426174290809927179245012397836876811639167013136156477433638983007793464234788912503156687128040851062321486834639088648594426864816460646898925586596419703835264454502879290306010966036095498908461785677169359380415671665605972609158479856263273453092

_DOMAIN = b"RegContest/zkp/v2"


def _hash_to_subgroup(label: bytes) -> int:
    """Nothing-up-my-sleeve second generator: hash into Z_p*, then raise to
    (p-1)/q so the result has order q. log_g(h) is unknown by construction."""
    e = (_P - 1) // _Q
    ctr = 0
    while True:
        seed = hashlib.sha256(_DOMAIN + b"/H/" + label + ctr.to_bytes(4, "big")).digest()
        cand = int.from_bytes(seed * 8, "big") % _P          # 2048 bits of material
        if cand > 1:
            h = pow(cand, e, _P)
            if h != 1:
                return h
        ctr += 1


_H = _hash_to_subgroup(b"pedersen-blinding")


# ------------------------------------------------- fixed-base acceleration ---
# Most exponentiations in this module are g^x or h^x. Precomputing a windowed
# table turns each into ~64 modular multiplications instead of ~256 squarings,
# which is the difference between a demo that runs and one that times out.

_WINDOW = 4


def _build_table(base: int, nbits: int = 256, w: int = _WINDOW) -> List[List[int]]:
    tbl, cur = [], base
    for _ in range(0, nbits, w):
        row = [1]
        for _ in range((1 << w) - 1):
            row.append(row[-1] * cur % _P)
        tbl.append(row)
        for _ in range(w):
            cur = cur * cur % _P
    return tbl


_TG = _build_table(_G)
_TH = _build_table(_H)


def _fb_pow(tbl: List[List[int]], e: int, w: int = _WINDOW) -> int:
    """Fixed-base exponentiation using a precomputed window table."""
    e %= _Q
    r, i, mask = 1, 0, (1 << w) - 1
    while e:
        d = e & mask
        if d:
            r = r * tbl[i][d] % _P
        e >>= w
        i += 1
    return r


def _gpow(e: int) -> int:
    return _fb_pow(_TG, e)


def _hpow(e: int) -> int:
    return _fb_pow(_TH, e)


def _inv(a: int) -> int:
    return pow(a, _P - 2, _P)


# g^-1 is a constant used once per bit-proof on both the prove and verify path.
# Computing it inline costs a full 2048-bit-exponent modexp each time, which
# dominated everything else; cache it once.
_G_INV = _inv(_G)


_SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
                 59, 61, 67, 71, 73, 79, 83, 89, 97)


def is_prime(n: int, rounds: int = 40) -> bool:
    """Miller-Rabin. Used only by `selftest_group()`, never on the hot path."""
    if n < 2:
        return False
    for sp in _SMALL_PRIMES:
        if n % sp == 0:
            return n == sp
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def selftest_group() -> Dict:
    """Verify the embedded parameters rather than trusting them."""
    checks = {
        "q_prime": is_prime(_Q),
        "p_prime": is_prime(_P),
        "q_divides_p_minus_1": (_P - 1) % _Q == 0,
        "g_order_q": pow(_G, _Q, _P) == 1 and _G != 1,
        "h_order_q": pow(_H, _Q, _P) == 1 and _H != 1,
        "p_bits": _P.bit_length(),
        "q_bits": _Q.bit_length(),
    }
    checks["ok"] = all(v is True for k, v in checks.items() if k.endswith(("prime", "_1", "_q")))
    return checks


# ------------------------------------------------------------ commitments ---


def commit(v: int, r: int) -> int:
    """Pedersen commitment C = g^v * h^r mod p."""
    return _gpow(v % _Q) * _hpow(r % _Q) % _P


def _rand() -> int:
    return secrets.randbelow(_Q)


# ------------------------------------------------------- Fiat-Shamir hash ---


def _enc(x) -> bytes:
    """Fixed-width encoding. Group elements are 2048-bit; rendering them as
    decimal strings on every challenge was measurably the hot path."""
    if isinstance(x, int):
        return x.to_bytes(288, "big")
    return str(x).encode("utf-8")


def _prefix_hash():
    hsh = hashlib.sha256()
    hsh.update(_DOMAIN)
    for v in (_P, _Q, _G, _H):
        hsh.update(b"\x1f")
        hsh.update(_enc(v))
    return hsh


# The group half of every transcript is constant; hash it once and clone.
_PREFIX = _prefix_hash()


def _challenge(*parts) -> int:
    """Bind the challenge to the group AND the full public statement."""
    hsh = _PREFIX.copy()
    for p in parts:
        hsh.update(b"\x1f")
        hsh.update(_enc(p))
    return int.from_bytes(hsh.digest(), "big") % _Q


# --------------------------------------------------------- bit OR-proof -----
# Prove C commits to 0 or 1, i.e. know r with C = h^r OR C*g^-1 = h^r.
# Standard CDS disjunction of two DLOG-knowledge proofs over base h.


def _prove_bit(bit: int, r: int, C: int, ctx: str) -> Dict:
    Y = [C, C * _G_INV % _P]             # Y[0] for bit 0, Y[1] for bit 1
    real, fake = bit, 1 - bit

    e_fake = _rand()
    z_fake = _rand()
    t_fake = _hpow(z_fake) * pow(Y[fake], (-e_fake) % _Q, _P) % _P

    w = _rand()
    t_real = _hpow(w)

    t = [None, None]
    t[real], t[fake] = t_real, t_fake

    e = _challenge(ctx, C, t[0], t[1])
    e_real = (e - e_fake) % _Q
    z_real = (w + e_real * r) % _Q

    e_arr, z_arr = [None, None], [None, None]
    e_arr[real], e_arr[fake] = e_real, e_fake
    z_arr[real], z_arr[fake] = z_real, z_fake
    return {"t0": t[0], "t1": t[1], "e0": e_arr[0], "z0": z_arr[0], "z1": z_arr[1]}


def _verify_bit(C: int, pr: Dict, ctx: str) -> bool:
    try:
        t0, t1 = int(pr["t0"]), int(pr["t1"])
        e0, z0, z1 = int(pr["e0"]) % _Q, int(pr["z0"]) % _Q, int(pr["z1"]) % _Q
    except (KeyError, TypeError, ValueError):
        return False
    e = _challenge(ctx, C, t0, t1)
    e1 = (e - e0) % _Q
    Y = [C, C * _G_INV % _P]
    if _hpow(z0) != t0 * pow(Y[0], e0, _P) % _P:
        return False
    if _hpow(z1) != t1 * pow(Y[1], e1, _P) % _P:
        return False
    return True


# --------------------------------------------------------- range proof ------


def _prove_range(v: int, r: int, nbits: int, ctx: str) -> Dict:
    """Prove the value committed as g^v h^r lies in [0, 2^nbits)."""
    if not (0 <= v < (1 << nbits)):
        raise ValueError("value outside the declared range")
    bits = [(v >> i) & 1 for i in range(nbits)]

    # Blinding factors must satisfy sum(r_i * 2^i) == r (mod q) so that
    # prod C_i^(2^i) == C exactly; solve for the top one.
    rs = [_rand() for _ in range(nbits - 1)]
    acc = sum(ri * (1 << i) for i, ri in enumerate(rs)) % _Q
    top_inv = pow(pow(2, nbits - 1, _Q), _Q - 2, _Q)
    rs.append((r - acc) % _Q * top_inv % _Q)

    Cs = [commit(bits[i], rs[i]) for i in range(nbits)]
    proofs = [_prove_bit(bits[i], rs[i], Cs[i], f"{ctx}|bit{i}") for i in range(nbits)]
    return {"n": nbits, "commitments": [str(c) for c in Cs], "bits": proofs}


def _recombine(Cs: List[int], nbits: int) -> int:
    """prod C_i^(2^i), computed Horner-style: n squarings + n multiplications."""
    acc = Cs[nbits - 1]
    for i in range(nbits - 2, -1, -1):
        acc = acc * acc % _P
        acc = acc * Cs[i] % _P
    return acc


def _verify_range(C: int, pr: Dict, ctx: str) -> bool:
    try:
        n = int(pr["n"])
        Cs = [int(c) for c in pr["commitments"]]
        bits = pr["bits"]
    except (KeyError, TypeError, ValueError):
        return False
    if n <= 0 or len(Cs) != n or len(bits) != n:
        return False
    if _recombine(Cs, n) != C % _P:                  # pins v = sum b_i 2^i
        return False
    return all(_verify_bit(Cs[i], bits[i], f"{ctx}|bit{i}") for i in range(n))


# ------------------------------------------------------- the public schema ---
# Quantisation units and proof widths. PUBLIC parameters -- they are part of
# the statement and are hashed into every challenge.

ZK_UNITS: Dict[str, float] = {
    "monthly_income": 100.0,
    "existing_emi_monthly": 100.0,
    "requested_emi": 100.0,
    "cibil_score": 1.0,
    "employment_tenure_months": 1.0,
    # card-limit manifest
    "requested_limit": 100.0,
    "utilization_pct": 0.001,
    "account_age_months": 1.0,
}

ZK_WIDTHS: Dict[str, int] = {
    "monthly_income": 15,             # <= 20,000 units of Rs.100  = Rs.2,000,000
    "existing_emi_monthly": 14,       # <= 10,000 units            = Rs.1,000,000
    "requested_emi": 14,
    "cibil_score": 10,                # <= 1024 points
    "employment_tenure_months": 10,   # <= 1024 months
    "requested_limit": 15,
    "utilization_pct": 11,            # <= 2.048 in units of 0.001
    "account_age_months": 10,
}

DEFAULT_UNIT, DEFAULT_WIDTH = 1.0, 20


def _unit(f: str) -> float:
    return ZK_UNITS.get(f, DEFAULT_UNIT)


def _width(f: str) -> int:
    return ZK_WIDTHS.get(f, DEFAULT_WIDTH)


def _quantise(value: float, unit: float, mode: str) -> int:
    q = value / unit
    return math.floor(q + 1e-9) if mode == "floor" else math.ceil(q - 1e-9)


def quantise_certificate(c_value: float, direction: int, feature: str) -> int:
    """The bar, rounded so it is never easier to clear than the real certificate."""
    u = _unit(feature)
    return _quantise(c_value, u, "ceil" if direction >= 0 else "floor")


def quantise_contested(x_value: float, direction: int, feature: str) -> int:
    """The claim, rounded so it is never better than the real contested value."""
    u = _unit(feature)
    return _quantise(x_value, u, "floor" if direction >= 0 else "ceil")


def slack_units(x_value: float, c_value: float, direction: int, feature: str) -> int:
    """Quantised dominance slack, rounded against the claim (see module docstring)."""
    qx = quantise_contested(x_value, direction, feature)
    qc = quantise_certificate(c_value, direction, feature)
    return qx - qc if direction >= 0 else qc - qx


# ------------------------------------- committed certificates (schema v2) ----
# In the v1 construction the certificate point travels in the clear inside the
# public statement. Certificate points are built by perturbing the applicant's
# own inputs, so that discloses her position at decision time.
#
# Schema v2 removes that leak: the assembler publishes a Pedersen commitment per
# certificate coordinate, and dominance is proved against the COMMITTED point.
# The slack commitment is obtained homomorphically and never opened:
#
#     d=+1:  C_delta = X_f * D_f^-1     (value  qx - qc)
#     d=-1:  C_delta = D_f * X_f^-1     (value  qc - qx)
#
# The verifier recomputes C_delta from the bank's published D_f and the prover's
# X_f, then checks the range proof on it. It never learns qc or qx.

_BLIND_KEY_PATH = os.path.join(os.path.dirname(__file__), "..", "keys", "zk_blinding.key")


def _blinding_secret() -> bytes:
    """Bank-side secret used to DERIVE commitment blinding factors.

    Deterministic derivation keeps the scheme stateless: the bank can recompute
    any opening on demand and hand it to the customer over the authenticated
    channel it already uses, instead of persisting a per-artifact secret store.
    """
    os.makedirs(os.path.dirname(_BLIND_KEY_PATH), exist_ok=True)
    if os.path.exists(_BLIND_KEY_PATH):
        with open(_BLIND_KEY_PATH, "rb") as fh:
            return fh.read()
    secret = secrets.token_bytes(32)
    with open(_BLIND_KEY_PATH, "wb") as fh:
        fh.write(secret)
    return secret


def _blinding(decision_id: str, cert_id: str, feature: str) -> int:
    h = hashlib.sha256()
    h.update(_DOMAIN + b"/blind/")
    h.update(_blinding_secret())
    for part in (decision_id, cert_id, feature):
        h.update(b"\x1f")
        h.update(part.encode("utf-8"))
    return int.from_bytes(h.digest(), "big") % _Q


def commit_certificate_point(cert: Dict, dirs: Dict[str, int],
                             decision_id: str) -> Dict[str, str]:
    """Bank side, at artifact-generation time. Returns {feature: commitment}."""
    out = {}
    for f in sorted(dirs):
        qc = quantise_certificate(float(cert["point"][f]), int(dirs[f]), f)
        out[f] = str(commit(qc, _blinding(decision_id, cert["cert_id"], f)))
    return out


def certificate_openings(cert: Dict, dirs: Dict[str, int],
                         decision_id: str) -> Dict[str, Dict[str, int]]:
    """Bank side, released to the CUSTOMER so she can prove against the
    commitments. These are never published and never sent to a verifier."""
    return {
        f: {"value": quantise_certificate(float(cert["point"][f]), int(dirs[f]), f),
            "blinding": _blinding(decision_id, cert["cert_id"], f)}
        for f in sorted(dirs)
    }


def _slack_commitment(X: int, D: int, direction: int) -> int:
    return X * _inv(D) % _P if direction >= 0 else D * _inv(X) % _P


def statement_committed(cert_meta: Dict, commitments: Dict[str, str],
                        dirs: Dict[str, int], cutoffs: Dict,
                        manifest_version: str, decision_id: str) -> Dict:
    """Public statement for the committed mode. Note what is ABSENT: there is no
    cert_point field, so the applicant's decision-time position is not in it."""
    feats = sorted(dirs)
    return {
        "decision_id": decision_id,
        "manifest_version": manifest_version,
        "cert_id": cert_meta["cert_id"],
        "cert_score": float(cert_meta["score"]),
        "cert_commitments": {f: str(commitments[f]) for f in feats},
        "directions": {f: int(dirs[f]) for f in feats},
        "units": {f: _unit(f) for f in feats},
        "widths": {f: _width(f) for f in feats},
        "approve_cutoff": float(cutoffs["approve"]),
        "claim": "committed x' dominates the COMMITTED certificate point on every "
                 "monotone feature, hence score(x') >= cert_score >= approve_cutoff",
    }


def prove_dominance_committed(x_prime: Dict[str, float], cert_meta: Dict,
                              commitments: Dict[str, str], openings: Dict[str, Dict],
                              dirs: Dict[str, int], cutoffs: Dict,
                              manifest_version: str, decision_id: str) -> Dict:
    """Customer side. Needs x' and the bank-issued openings; reveals neither."""
    t0 = time.perf_counter()
    if float(cert_meta["score"]) < float(cutoffs["approve"]):
        raise ValueError("certificate score does not clear the approve cutoff")

    stmt = statement_committed(cert_meta, commitments, dirs, cutoffs,
                               manifest_version, decision_id)
    per_feature, n_bits = {}, 0

    for f in sorted(dirs):
        if f not in x_prime:
            raise ValueError(f"contested vector is missing monotone feature '{f}'")
        d = int(dirs[f])
        qx = quantise_contested(float(x_prime[f]), d, f)
        qc = openings[f]["value"]
        sc = openings[f]["blinding"] % _Q

        delta = qx - qc if d >= 0 else qc - qx
        if delta < 0:
            raise ValueError(f"x' does not dominate the certificate on '{f}'")
        w = _width(f)
        if delta >= (1 << w):
            raise ValueError(f"slack on '{f}' exceeds the declared proof width")

        tx = _rand()
        X = commit(qx, tx)
        D = int(commitments[f])
        if X * _inv(D) % _P != commit(qx - qc, (tx - sc) % _Q):
            raise ValueError(f"opening for '{f}' does not match the published commitment")

        r_delta = (tx - sc) % _Q if d >= 0 else (sc - tx) % _Q
        C_delta = _slack_commitment(X, D, d)
        ctx = _ctx(stmt, f)
        per_feature[f] = {
            "contested_commitment": str(X),
            "range_proof": _prove_range(delta, r_delta, w, ctx),
        }
        n_bits += w

    return {
        "scheme": "pedersen-cds-or-bitrange-committed/v2",
        "statement": stmt,
        "per_feature": per_feature,
        "n_range_bits": n_bits,
        "prove_ms": round((time.perf_counter() - t0) * 1000, 2),
    }


def verify_dominance_committed(proof: Dict, expected: Optional[Dict] = None) -> Dict:
    """Verify a committed-mode proof.

    Inputs are the proof and the bank's published commitments (carried in the
    statement, and pinnable via `expected` against a Merkle-disclosed copy). No
    artifact, no model, no cleartext certificate point.
    """
    t0 = time.perf_counter()
    reasons: List[str] = []

    try:
        stmt = proof["statement"]
        dirs = stmt["directions"]
        commitments = stmt["cert_commitments"]
    except (KeyError, TypeError):
        return {"ok": False, "reasons": ["malformed proof"], "verify_ms": 0.0}

    if proof.get("scheme") != "pedersen-cds-or-bitrange-committed/v2":
        reasons.append("unknown proof scheme")

    if expected:
        for k, v in expected.items():
            if k not in stmt:
                reasons.append(f"statement is missing pinned field '{k}'")
            elif stmt[k] != v:
                reasons.append(f"statement field '{k}' does not match the verifier's copy")

    if float(stmt.get("cert_score", -1)) < float(stmt.get("approve_cutoff", 2)):
        reasons.append("certificate score does not clear the approve cutoff")

    for f in sorted(dirs):
        if float(stmt["units"].get(f, -1)) != _unit(f):
            reasons.append(f"declared unit for '{f}' is not the published unit")
        if int(stmt["widths"].get(f, -1)) != _width(f):
            reasons.append(f"declared width for '{f}' is not the published width")

    per_feature = proof.get("per_feature") or {}
    if set(per_feature) != set(dirs):
        reasons.append("proof does not cover exactly the monotone features")
    if set(commitments) != set(dirs):
        reasons.append("commitments do not cover exactly the monotone features")

    if not reasons:
        for f in sorted(dirs):
            try:
                X = int(per_feature[f]["contested_commitment"])
                D = int(commitments[f])
            except (KeyError, TypeError, ValueError):
                reasons.append(f"malformed commitment for '{f}'")
                continue
            C_delta = _slack_commitment(X, D, int(dirs[f]))
            if not _verify_range(C_delta, per_feature[f]["range_proof"], _ctx(stmt, f)):
                reasons.append(f"range proof failed for '{f}'")

    return {
        "ok": not reasons,
        "reasons": reasons,
        "verify_ms": round((time.perf_counter() - t0) * 1000, 2),
        "n_range_bits": proof.get("n_range_bits"),
        "learned": ("dominance holds on every monotone feature; therefore the "
                    "re-decision is APPROVE" if not reasons else "nothing"),
        "hidden_contested_values": sorted(dirs),
        # The whole point of schema v2: nothing about the applicant is revealed.
        "revealed_by_statement": [],
    }


# ------------------------------------------------------- dominance proof -----


def statement(cert: Dict, dirs: Dict[str, int], cutoffs: Dict,
              manifest_version: str, decision_id: str) -> Dict:
    """The PUBLIC statement. Everything here is known to the verifier and is
    hashed into every challenge, so a proof is bound to this exact claim."""
    feats = sorted(dirs)
    return {
        "decision_id": decision_id,
        "manifest_version": manifest_version,
        "cert_id": cert["cert_id"],
        "cert_point": {f: float(cert["point"][f]) for f in feats},
        "cert_score": float(cert["score"]),
        "directions": {f: int(dirs[f]) for f in feats},
        "units": {f: _unit(f) for f in feats},
        "widths": {f: _width(f) for f in feats},
        "approve_cutoff": float(cutoffs["approve"]),
        "claim": "committed x' dominates cert_point on every monotone feature, "
                 "hence score(x') >= cert_score >= approve_cutoff",
    }


def _ctx(stmt: Dict, feature: str) -> str:
    """Per-feature transcript context, binding the whole statement."""
    keyed = "|".join(f"{k}={stmt[k]}" for k in sorted(stmt))
    return f"{keyed}|f={feature}"


def prove_dominance(x_prime: Dict[str, float], cert: Dict, dirs: Dict[str, int],
                    cutoffs: Dict, manifest_version: str, decision_id: str) -> Dict:
    """Build the ZK proof. Runs customer-side; needs x' but never reveals it.

    Raises ValueError when x' does not actually dominate the certificate -- an
    honest prover cannot produce a proof for a false statement, and we refuse
    loudly rather than emitting something a verifier will silently reject.
    """
    t0 = time.perf_counter()
    stmt = statement(cert, dirs, cutoffs, manifest_version, decision_id)
    if float(cert["score"]) < float(cutoffs["approve"]):
        raise ValueError("certificate score does not clear the approve cutoff")

    per_feature, n_bits = {}, 0
    for f in sorted(dirs):
        if f not in x_prime:
            raise ValueError(f"contested vector is missing monotone feature '{f}'")
        d = int(dirs[f])
        delta = slack_units(float(x_prime[f]), float(cert["point"][f]), d, f)
        if delta < 0:
            raise ValueError(f"x' does not dominate the certificate on '{f}'")
        w = _width(f)
        if delta >= (1 << w):
            raise ValueError(f"slack on '{f}' exceeds the declared proof width")

        r = _rand()
        C = commit(delta, r)
        ctx = _ctx(stmt, f)
        per_feature[f] = {
            "slack_commitment": str(C),
            "range_proof": _prove_range(delta, r, w, ctx),
        }
        n_bits += w

    return {
        "scheme": "pedersen-cds-or-bitrange/v2",
        "statement": stmt,
        "per_feature": per_feature,
        "n_range_bits": n_bits,
        "prove_ms": round((time.perf_counter() - t0) * 1000, 2),
    }


def verify_dominance(proof: Dict, expected: Optional[Dict] = None) -> Dict:
    """Verify a dominance proof. Needs ONLY the proof and the public statement
    -- no model, no artifact inputs, no bank cooperation.

    `expected` optionally pins statement fields the verifier independently knows
    (e.g. from a Merkle-disclosed certificate leaf); any mismatch fails.
    """
    t0 = time.perf_counter()
    reasons: List[str] = []

    try:
        stmt = proof["statement"]
        dirs = stmt["directions"]
    except (KeyError, TypeError):
        return {"ok": False, "reasons": ["malformed proof"], "verify_ms": 0.0}

    if proof.get("scheme") != "pedersen-cds-or-bitrange/v2":
        reasons.append("unknown proof scheme")

    if expected:
        for k, v in expected.items():
            if k not in stmt:
                reasons.append(f"statement is missing pinned field '{k}'")
            elif stmt[k] != v:
                reasons.append(f"statement field '{k}' does not match the verifier's copy")

    if float(stmt.get("cert_score", -1)) < float(stmt.get("approve_cutoff", 2)):
        reasons.append("certificate score does not clear the approve cutoff")

    # The declared units/widths must match this build's public schema, else a
    # prover could pick a coarse unit and prove a weaker statement.
    for f in sorted(dirs):
        if float(stmt["units"].get(f, -1)) != _unit(f):
            reasons.append(f"declared unit for '{f}' is not the published unit")
        if int(stmt["widths"].get(f, -1)) != _width(f):
            reasons.append(f"declared width for '{f}' is not the published width")

    per_feature = proof.get("per_feature") or {}
    if set(per_feature) != set(dirs):
        reasons.append("proof does not cover exactly the monotone features")

    if not reasons:
        for f in sorted(dirs):
            blk = per_feature[f]
            try:
                C = int(blk["slack_commitment"])
            except (KeyError, TypeError, ValueError):
                reasons.append(f"malformed commitment for '{f}'")
                continue
            if not _verify_range(C, blk["range_proof"], _ctx(stmt, f)):
                reasons.append(f"range proof failed for '{f}'")

    return {
        "ok": not reasons,
        "reasons": reasons,
        "verify_ms": round((time.perf_counter() - t0) * 1000, 2),
        "n_range_bits": proof.get("n_range_bits"),
        "learned": ("dominance holds on every monotone feature; therefore the "
                    "re-decision is APPROVE" if not reasons else "nothing"),
        # Precise accounting, so callers cannot restate this as "learns nothing".
        "hidden_contested_values": sorted(dirs),
        "revealed_by_statement": sorted(stmt.get("cert_point", {})),
    }
