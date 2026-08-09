"""Merkle-tree selective disclosure (Phase-2, ESA item 4 — the pre-ZKP step).

The artifact's top-level fields become leaves of a Merkle tree; the root is
embedded in the artifact and separately signed. A customer (or ombudsman) can
then prove ONE field of the artifact — e.g. the bound policy clause or the
decision — to a third party, without revealing income, EMIs or the rest of
the artifact:

    disclose(artifact, "decision")  ->  {value, proof}       (customer side)
    verify_disclosure(root, field, value, proof)  -> bool    (verifier side)

This is the honest v2 stepping stone the plan scoped ("ZKP-amenable schema"):
commitment + selective disclosure now; zero-knowledge predicates later.
"""

from __future__ import annotations
import hashlib
from typing import Any, Dict, List, Tuple

from .signing import canonical

# Fields excluded from the tree: the tree commits to content, not to the
# signatures/commitment over that content.
_META = ("signature", "merkle_root", "merkle_root_signature")


def _h(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def _leaf_hash(field: str, value: Any) -> bytes:
    return _h(field.encode("utf-8") + b"\x00" + canonical(value))


def _leaves(payload: Dict) -> List[Tuple[str, bytes]]:
    fields = sorted(k for k in payload if k not in _META)
    return [(f, _leaf_hash(f, payload[f])) for f in fields]


def root(payload: Dict) -> str:
    level = [h for _, h in _leaves(payload)]
    if not level:
        return ""
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level) - 1, 2):
            nxt.append(_h(level[i] + level[i + 1]))
        if len(level) % 2:                # odd node is carried up unchanged
            nxt.append(level[-1])
        level = nxt
    return level[0].hex()


def prove(payload: Dict, field: str) -> List[Dict]:
    """Inclusion path for `field`: [{sibling_hex, position}] bottom-up."""
    leaves = _leaves(payload)
    names = [f for f, _ in leaves]
    if field not in names:
        raise KeyError(f"field '{field}' not in artifact payload")
    idx = names.index(field)
    level = [h for _, h in leaves]
    path: List[Dict] = []
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level) - 1, 2):
            if i == idx or i + 1 == idx:
                sib, pos = (level[i + 1], "R") if i == idx else (level[i], "L")
                path.append({"sibling": sib.hex(), "position": pos})
                idx = len(nxt)
            nxt.append(_h(level[i] + level[i + 1]))
        if len(level) % 2:
            if idx == len(level) - 1:     # carried node: no sibling this round
                idx = len(nxt)
            nxt.append(level[-1])
        level = nxt
    return path


def verify_disclosure(root_hex: str, field: str, value: Any, path: List[Dict]) -> bool:
    h = _leaf_hash(field, value)
    for step in path:
        sib = bytes.fromhex(step["sibling"])
        h = _h(h + sib) if step["position"] == "R" else _h(sib + h)
    return h.hex() == root_hex
