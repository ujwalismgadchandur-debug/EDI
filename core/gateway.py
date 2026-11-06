"""Verification gateway. Sits between agents and the real system.

mode="naive"     -> whitelist by agent_id only (what existing pipelines do)
mode="protected" -> full cryptographic + policy checks, every decision logged to the ledger
"""
import time
from .keys import verify
from .credentials import credential_signature_valid
from .ledger import Ledger


class Gateway:
    def __init__(self, issuer, backend_actions, whitelist, mode="protected"):
        self.issuer = issuer
        self.actions = backend_actions      # {action: fn(params) -> str}
        self.whitelist = set(whitelist)
        self.mode = mode
        self.ledger = Ledger()              # tamper-evident (protected)
        self.plain_log = []                 # mutable log (naive)
        self.seen_nonces = set()

    # ---- checks -------------------------------------------------------
    STEPS = [
        ("issuer", "Did the trusted issuer sign this pass?"),
        ("revoked", "Has the pass been revoked?"),
        ("expiry", "Is the pass still valid?"),
        ("owner", "Does the pass belong to this agent?"),
        ("sig", "Did this agent's own key sign the request?"),
        ("scope", "Is this action allowed by the pass?"),
        ("limits", "Are the limits respected?"),
        ("replay", "Is this the first time we see this request?"),
    ]

    def trace(self, req):
        """Run checks in order without side effects. Returns [{key, q, ok, detail}]
        and stops at the first failure (later steps get ok=None = not reached)."""
        if self.mode == "naive":
            ok = req["agent_id"] in self.whitelist
            return [{"key": "name", "q": "Is the agent's name on the whitelist?", "ok": ok,
                     "detail": "agent_id on whitelist" if ok else "agent_id not on whitelist"}]
        cred = req.get("credential")
        body = cred["body"] if cred else {}
        signed = {k: req.get(k) for k in ("agent_id", "credential_id", "action", "params", "nonce")}

        def limits():
            for ck, cv in body["allowed_actions"].get(req["action"], {}).items():
                kind, _, param = ck.partition("_")
                val = req["params"].get(param)
                if val is None:
                    continue
                if kind == "max" and val > cv:
                    return f"{param}={val} exceeds limit {cv}"
                if kind == "min" and val < cv:
                    return f"{param}={val} below minimum {cv}"
            return None

        checks = {
            "issuer": lambda: None if cred and credential_signature_valid(cred, self.issuer.public_hex)
                      else "credential not signed by trusted issuer",
            "revoked": lambda: "credential revoked" if body["credential_id"] in self.issuer.revoked else None,
            "expiry": lambda: "credential expired" if body["expires_at"] < time.time() else None,
            "owner": lambda: None if body["agent_id"] == req["agent_id"]
                      else "credential belongs to a different agent",
            "sig": lambda: None if verify(body["public_key"], signed, req.get("signature", ""))
                   else "request signature does not match agent key (impersonation)",
            "scope": lambda: None if req["action"] in body["allowed_actions"]
                     else f"action '{req['action']}' outside granted scope",
            "limits": limits,
            "replay": lambda: "replayed request (nonce reused)" if req["nonce"] in self.seen_nonces else None,
        }
        out, failed = [], False
        for key, q in self.STEPS:
            if failed:
                out.append({"key": key, "q": q, "ok": None, "detail": "not reached"})
                continue
            problem = checks[key]()
            out.append({"key": key, "q": q, "ok": problem is None, "detail": problem or "passed"})
            failed = problem is not None
        return out

    def _check(self, req):
        if self.mode == "naive":
            t = self.trace(req)[0]
            return t["ok"], t["detail"]
        for s in self.trace(req):
            if s["ok"] is False:
                return False, s["detail"]
        return True, "all checks passed"

    # ---- main entry ---------------------------------------------------
    def handle(self, req):
        ok, reason = self._check(req)
        result = None
        if ok:
            self.seen_nonces.add(req["nonce"])
            result = self.actions[req["action"]](req["params"])
        entry = {"agent": req["agent_id"], "action": req["action"],
                 "params": req["params"], "allowed": ok, "reason": reason}
        if self.mode == "protected":
            self.ledger.append(entry)
        else:
            self.plain_log.append(entry)
        return {"allowed": ok, "reason": reason, "result": result}
