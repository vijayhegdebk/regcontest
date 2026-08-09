"""Artifact signing (Algorithm 2 / 7).

Uses Ed25519 (via `cryptography`) when available — the design choice in the
schema. Falls back to HMAC-SHA256 so the slice never fails to run; the prefix
('ed25519:' vs 'hmac:') records which was used.
"""

from __future__ import annotations
import hashlib
import hmac
import json
import os
from typing import Any

_KEYS_DIR = os.path.join(os.path.dirname(__file__), "..", "keys")

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey, Ed25519PublicKey,
    )
    from cryptography.hazmat.primitives import serialization
    _HAVE_ED = True
except Exception:  # pragma: no cover
    _HAVE_ED = False


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def _ensure_dir():
    os.makedirs(_KEYS_DIR, exist_ok=True)


class Signer:
    def __init__(self):
        _ensure_dir()
        if _HAVE_ED:
            self.scheme = "ed25519"
            pk_path = os.path.join(_KEYS_DIR, "ed25519_private.bin")
            if os.path.exists(pk_path):
                with open(pk_path, "rb") as fh:
                    self._sk = Ed25519PrivateKey.from_private_bytes(fh.read())
            else:
                self._sk = Ed25519PrivateKey.generate()
                with open(pk_path, "wb") as fh:
                    fh.write(self._sk.private_bytes(
                        serialization.Encoding.Raw,
                        serialization.PrivateFormat.Raw,
                        serialization.NoEncryption()))
            self._pk = self._sk.public_key()
        else:
            self.scheme = "hmac"
            key_path = os.path.join(_KEYS_DIR, "hmac.key")
            if os.path.exists(key_path):
                with open(key_path, "rb") as fh:
                    self._key = fh.read()
            else:
                self._key = os.urandom(32)
                with open(key_path, "wb") as fh:
                    fh.write(self._key)

    def sign(self, payload: dict) -> str:
        msg = canonical(payload)
        if self.scheme == "ed25519":
            return "ed25519:" + self._sk.sign(msg).hex()
        return "hmac:" + hmac.new(self._key, msg, hashlib.sha256).hexdigest()

    def verify(self, payload: dict, signature: str) -> bool:
        msg = canonical(payload)
        try:
            scheme, hexsig = signature.split(":", 1)
        except ValueError:
            return False
        if scheme == "ed25519" and self.scheme == "ed25519":
            try:
                self._pk.verify(bytes.fromhex(hexsig), msg)
                return True
            except Exception:
                return False
        if scheme == "hmac" and self.scheme == "hmac":
            expected = hmac.new(self._key, msg, hashlib.sha256).hexdigest()
            return hmac.compare_digest(expected, hexsig)
        return False


# Process-wide signer (a single bank identity for the slice).
SIGNER = Signer()
