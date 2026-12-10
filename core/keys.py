"""Ed25519 helpers. Each agent / the issuer owns a keypair (DID-inspired identity)."""
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey)
from cryptography.hazmat.primitives import serialization


class KeyPair:
    def __init__(self):
        self._priv = Ed25519PrivateKey.generate()
        self.public_hex = self._priv.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()

    def sign(self, obj, context: str) -> str:
        return self._priv.sign(context.encode("utf-8") + b"\0" + canonical(obj)).hex()


def canonical(obj) -> bytes:
    """Canonical JSON encoding approximating RFC 8785 (JCS); floats are discouraged."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False,
                      ensure_ascii=False).encode("utf-8")


def verify(public_hex: str, obj, signature_hex: str, context: str) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_hex)).verify(
            bytes.fromhex(signature_hex), context.encode("utf-8") + b"\0" + canonical(obj))
        return True
    except Exception:
        return False
