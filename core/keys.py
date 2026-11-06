"""Ed25519 helpers. Each agent / the issuer owns a keypair (DID-inspired identity)."""
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey)
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature


class KeyPair:
    def __init__(self):
        self._priv = Ed25519PrivateKey.generate()
        self.public_hex = self._priv.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()

    def sign(self, obj) -> str:
        return self._priv.sign(canonical(obj)).hex()


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def verify(public_hex: str, obj, signature_hex: str) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_hex)).verify(
            bytes.fromhex(signature_hex), canonical(obj))
        return True
    except (InvalidSignature, ValueError):
        return False
