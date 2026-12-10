"""Issuer-signed permission credentials (VC-inspired)."""
import time
import uuid
from .keys import KeyPair, verify


class Issuer:
    def __init__(self):
        self.keys = KeyPair()
        self.revoked = set()

    @property
    def public_hex(self):
        return self.keys.public_hex

    def issue(self, agent_id, agent_pub, domain, allowed_actions, ttl=3600):
        """allowed_actions: {action: {constraint: value}}, e.g.
        {"approve_expense": {"max_amount": 5000}}"""
        now = time.time()
        body = {
            "credential_id": uuid.uuid4().hex,
            "agent_id": agent_id,
            "public_key": agent_pub,
            "domain": domain,
            "allowed_actions": allowed_actions,
            "issued_at": now,
            "not_before": now,
            "expires_at": now + ttl,
            "issuer": self.public_hex,
            "kid": self.public_hex,
        }
        return {"body": body, "issuer_sig": self.keys.sign(body, "T-cred-v1")}

    def revoke(self, credential_id):
        self.revoked.add(credential_id)


def credential_signature_valid(cred, issuer_pub_hex):
    return verify(issuer_pub_hex, cred["body"], cred["issuer_sig"], "T-cred-v1")
