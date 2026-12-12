"""Generic world builder + scenario runner shared by every domain."""
import uuid
import time
import hashlib
from core.keys import KeyPair, canonical
from core.credentials import Issuer
from core.gateway import Gateway
from core.anchor import MemoryAnchor

ATTACKS = {"overreach", "spoof", "forged", "expired", "revoked", "replay"}
LIMITS = {"inscope", "stolen_key"}


class World:
    def __init__(self, spec, store=None):
        self.spec = spec
        self.store = store
        self.issuer = Issuer(store)
        self.gateway_key = KeyPair()
        self.keys = {a: KeyPair() for a in spec["agents"]}
        self.creds = {
            a: self.issuer.issue(a, self.keys[a].public_hex, spec["name"], d["allowed"], ttl=86400)
            for a, d in spec["agents"].items()}

    def gateway(self, mode, anchor=None, anchor_interval=50):
        return Gateway(issuer_public_hex=self.issuer.public_hex,
                       is_revoked=self.issuer.revoked.__contains__, ledger_key=self.gateway_key,
                       backend_actions=self.spec["actions"], whitelist=self.spec["agents"].keys(),
                       mode=mode, domain=self.spec["name"], anchor=anchor,
                       anchor_interval=anchor_interval, store=self.store)

    def _sign(self, keys, agent, cred, action, params):
        body = {"agent_id": agent, "credential_id": cred["body"]["credential_id"],
                "action": action, "params": params, "nonce": uuid.uuid4().hex,
                "ts": int(time.time()), "aud": self.spec["name"],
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
        if kind in {"legit", "overreach", "replay", "inscope", "stolen_key"}:
            cred = self.creds[a]
            if cred["body"]["expires_at"] - time.time() <= 60:
                cred = self.issuer.issue(a, self.keys[a].public_hex, self.spec["name"],
                                         self.spec["agents"][a]["allowed"], ttl=86400)
                self.creds[a] = cred
            return self._sign(self.keys[a], a, cred, act, params)
        return self._sign(self.keys[a], a, self.creds[a], act, params)  # legit/overreach/replay

    def run(self, gw, sc):
        req = self.build_request(sc)
        if sc["kind"] == "replay":
            gw.handle(req)            # first (legit) delivery
        out = gw.handle(req)
        is_attack = sc["kind"] in ATTACKS or sc["kind"] in LIMITS
        return {"scenario": sc, "attack": is_attack,
                "expected_blocked": sc["kind"] in ATTACKS, **out}


def run_all(spec, mode, world=None, anchor=None, anchor_interval=50):
    w = world or World(spec)
    if mode == "protected" and anchor is None:
        anchor = MemoryAnchor()
    gw = w.gateway(mode, anchor=anchor, anchor_interval=anchor_interval)
    rows, lost, saved = [], 0, 0
    for sc in spec["scenarios"]:
        r = w.run(gw, sc)
        if r["attack"]:
            if r["allowed"]:
                lost += sc["impact"]
            else:
                saved += sc["impact"]
        rows.append(r)
    if mode == "protected":
        gw.publish_anchor()
    return {"rows": rows, "lost": lost, "saved": saved, "gateway": gw, "world": w,
            "anchor": gw.anchor}
