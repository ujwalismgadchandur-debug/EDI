"""Generic world builder + scenario runner shared by every domain."""
import uuid
import time
import hashlib
from core.keys import KeyPair, canonical
from core.credentials import Issuer
from core.gateway import Gateway

ATTACKS = {"overreach", "spoof", "forged", "expired", "revoked", "replay", "inscope", "stolen_key"}


class World:
    def __init__(self, spec):
        self.spec = spec
        self.issuer = Issuer()
        self.keys = {a: KeyPair() for a in spec["agents"]}
        self.creds = {
            a: self.issuer.issue(a, self.keys[a].public_hex, spec["name"], d["allowed"])
            for a, d in spec["agents"].items()}

    def gateway(self, mode):
        return Gateway(self.issuer.public_hex, self.issuer.revoked.__contains__, self.spec["actions"],
                       self.spec["agents"].keys(), mode, domain=self.spec["name"])

    def _sign(self, keys, agent, cred, action, params):
        body = {"agent_id": agent, "credential_id": cred["body"]["credential_id"],
                "action": action, "params": params, "nonce": uuid.uuid4().hex,
                "ts": time.time(), "aud": self.spec["name"],
                "cred_hash": hashlib.sha256(canonical(cred["body"])).hexdigest()}
        return {**body, "credential": cred, "signature": keys.sign(body, "T-req-v1")}

    def build_request(self, sc):
        a, kind = sc["agent"], sc["kind"]
        act, params = sc["action"], sc["params"]
        if kind == "spoof":       # attacker has victim's credential but not its key
            return self._sign(KeyPair(), a, self.creds[a], act, params)
        if kind == "forged":      # attacker mints own credential with broad scope
            fake = Issuer()
            kp = KeyPair()
            cred = fake.issue(a, kp.public_hex, self.spec["name"], {act: {}})
            return self._sign(kp, a, cred, act, params)
        if kind == "expired":
            cred = self.issuer.issue(a, self.keys[a].public_hex, self.spec["name"],
                                     self.spec["agents"][a]["allowed"], ttl=-60)
            return self._sign(self.keys[a], a, cred, act, params)
        if kind == "revoked":
            cred = self.issuer.issue(a, self.keys[a].public_hex, self.spec["name"],
                                     self.spec["agents"][a]["allowed"])
            self.issuer.revoke(cred["body"]["credential_id"])
            return self._sign(self.keys[a], a, cred, act, params)
        return self._sign(self.keys[a], a, self.creds[a], act, params)  # legit/overreach/replay

    def run(self, gw, sc):
        req = self.build_request(sc)
        if sc["kind"] == "replay":
            gw.handle(req)            # first (legit) delivery
        out = gw.handle(req)
        is_attack = sc["kind"] in ATTACKS
        return {"scenario": sc, "attack": is_attack, **out}


def run_all(spec, mode):
    w = World(spec)
    gw = w.gateway(mode)
    rows, lost, saved = [], 0, 0
    for sc in spec["scenarios"]:
        r = w.run(gw, sc)
        if r["attack"]:
            if r["allowed"]:
                lost += sc["impact"]
            else:
                saved += sc["impact"]
        rows.append(r)
    return {"rows": rows, "lost": lost, "saved": saved, "gateway": gw, "world": w}
