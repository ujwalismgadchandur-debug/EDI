"""Verification gateway. Constraint grammar: ``max_<param>`` and ``min_<param>``.

Limits are numeric and are checked against request parameters. Unknown constraint
kinds and malformed values are denied.
"""
import math
import threading
import time
from .keys import verify
from .credentials import credential_signature_valid
from .ledger import Ledger


class Gateway:
    def __init__(self, issuer_public_hex, is_revoked, backend_actions, whitelist, mode="protected", domain=""):
        self.issuer_public_hex = issuer_public_hex
        self.is_revoked = is_revoked
        self.actions = backend_actions
        self.whitelist = set(whitelist)
        self.mode = mode
        self.domain = domain
        self.ledger = Ledger()
        self.plain_log = []
        self.seen_nonces = {}
        self.nonce_lock = threading.Lock()
        self._call_times = {}

    STEPS = [
        ("shape", "Is the request well formed?"),
        ("issuer", "Did the trusted issuer sign this pass?"),
        ("revoked", "Has the pass been revoked?"),
        ("expiry", "Is the pass still valid?"),
        ("domain", "Is this pass meant for this system?"),
        ("owner", "Does the pass belong to this agent?"),
        ("sig", "Did this agent's own key sign the request?"),
        ("scope", "Is this action allowed by the pass?"),
        ("limits", "Are the limits respected?"),
        ("replay", "Is this the first time we see this request?"),
    ]

    @staticmethod
    def _well_formed(req):
        if not isinstance(req, dict):
            return False
        if not isinstance(req.get("agent_id"), str) or not isinstance(req.get("action"), str):
            return False
        if not isinstance(req.get("params"), dict) or not isinstance(req.get("nonce"), str):
            return False
        if not isinstance(req.get("signature"), str) or not isinstance(req.get("credential_id"), str):
            return False
        cred = req.get("credential")
        if not isinstance(cred, dict) or not isinstance(cred.get("body"), dict):
            return False
        body = cred["body"]
        required = {"credential_id": str, "agent_id": str, "public_key": str,
                    "allowed_actions": dict, "expires_at": (int, float), "not_before": (int, float),
                    "domain": str, "issuer": str, "kid": str}
        return (all(isinstance(body.get(k), typ) and not (k in ("expires_at", "not_before") and isinstance(body.get(k), bool))
                    for k, typ in required.items()) and isinstance(cred.get("issuer_sig"), str)
                and isinstance(req.get("aud"), str) and isinstance(req.get("ts"), (int, float))
                and isinstance(req.get("cred_hash"), str)
                and not isinstance(req.get("ts"), bool) and math.isfinite(req.get("ts")))

    def trace(self, req):
        """Run checks without side effects; later checks are marked not reached."""
        if not self._well_formed(req):
            out = [{"key": key, "q": q, "ok": False if i == 0 else None,
                    "detail": "malformed request" if i == 0 else "not reached"}
                   for i, (key, q) in enumerate(self.STEPS)]
            return out
        if self.mode == "naive":
            ok = req["agent_id"] in self.whitelist
            return [{"key": "name", "q": "Is the agent's name on the whitelist?", "ok": ok,
                     "detail": "agent_id on whitelist" if ok else "agent_id not on whitelist"}]
        cred, body = req["credential"], req["credential"]["body"]
        signed = {k: req.get(k) for k in ("agent_id", "credential_id", "action", "params", "nonce", "ts", "aud", "cred_hash")}

        def limits():
            constraints = body["allowed_actions"].get(req["action"], {})
            if not isinstance(constraints, dict):
                return "malformed constraints"
            for ck, cv in constraints.items():
                if not isinstance(ck, str):
                    return "unknown constraint kind"
                kind, sep, param = ck.partition("_")
                if ck == "max_calls_per_minute":
                    times = [t for t in self._call_times.get(body["credential_id"], []) if time.time() - t < 60]
                    if len(times) >= cv:
                        return "max_calls_per_minute exceeded"
                    continue
                if not sep or kind not in ("max", "min") or not param:
                    return f"unknown constraint kind: {ck}"
                if param not in req["params"]:
                    return f"missing parameter {param} required by limit"
                val = req["params"][param]
                if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
                    return f"invalid numeric parameter {param}"
                if kind == "max" and (val < 0 or val > cv):
                    return f"{param}={val} exceeds or violates max limit {cv}"
                if kind == "min" and val < cv:
                    return f"{param}={val} below minimum {cv}"
            return None

        checks = {
            "shape": lambda: None,
            "issuer": lambda: None if credential_signature_valid(cred, self.issuer_public_hex) else "credential not signed by trusted issuer",
            "revoked": lambda: "credential revoked" if self.is_revoked(body["credential_id"]) else None,
            "expiry": lambda: "credential expired" if body["expires_at"] < time.time() else ("credential not yet valid" if time.time() < body["not_before"] - 5 else None),
            "domain": lambda: "credential/request audience does not match gateway domain" if body["domain"] != self.domain or req["aud"] != self.domain else None,
            "owner": lambda: None if body["agent_id"] == req["agent_id"] and body["credential_id"] == req["credential_id"] else "credential belongs to a different agent or credential id",
            "sig": lambda: None if verify(body["public_key"], signed, req["signature"], "T-req-v1") and req["cred_hash"] == __import__("hashlib").sha256(__import__("core.keys", fromlist=["canonical"]).canonical(body)).hexdigest() else "request signature does not match agent key or credential body (impersonation)",
            "scope": lambda: None if req["action"] in body["allowed_actions"] and req["action"] in self.actions else f"action '{req['action']}' outside granted scope or backend unavailable",
            "limits": limits,
            "replay": lambda: "request timestamp outside freshness window" if abs(time.time() - req["ts"]) > 60 else ("replayed request (nonce reused)" if (req["agent_id"], req["nonce"]) in self.seen_nonces else None),
        }
        out, failed = [], False
        for key, q in self.STEPS:
            if failed:
                out.append({"key": key, "q": q, "ok": None, "detail": "not reached"})
                continue
            try:
                problem = checks[key]()
            except Exception as exc:
                problem = f"check error: {exc}"
            out.append({"key": key, "q": q, "ok": problem is None, "detail": problem or "passed"})
            failed = problem is not None
        return out

    def _check(self, req):
        trace = self.trace(req)
        for step in trace:
            if step["ok"] is False:
                return False, step["detail"], step["key"]
        return True, "all checks passed", None

    def handle(self, req):
        safe = req if isinstance(req, dict) else {}
        agent, action, params = safe.get("agent_id"), safe.get("action"), safe.get("params")
        if not isinstance(agent, str): agent = ""
        if not isinstance(action, str): action = ""
        if not isinstance(params, dict): params = {}
        try:
            ok, reason, key = self._check(req)
        except Exception:
            ok, reason, key = False, "malformed request", "shape"
        result = None
        if ok:
            try:
                now = time.time()
                pair = (safe["agent_id"], safe["nonce"])
                with self.nonce_lock:
                    self.seen_nonces = {k: v for k, v in self.seen_nonces.items() if now - v <= 60}
                    if pair in self.seen_nonces:
                        ok, reason, key = False, "replayed request (nonce reused)", "replay"
                    else:
                        self.seen_nonces[pair] = now
                if not ok:
                    raise RuntimeError("duplicate request")
                if self.mode == "protected":
                    self.ledger.append({"event": "intent", "agent": agent, "action": action,
                                        "allowed": True, "reason": "authorized", "params_hash": __import__("hashlib").sha256(__import__("core.keys", fromlist=["canonical"]).canonical(params)).hexdigest()})
                else:
                    pass
                if isinstance(req, dict) and isinstance(req.get("credential"), dict):
                    cid = req["credential"]["body"].get("credential_id")
                    if cid:
                        self._call_times.setdefault(cid, []).append(time.time())
                result = self.actions[action](params)
            except Exception as exc:
                if key != "replay":
                    ok, reason, key = False, f"backend error: {exc}", "backend"
                if key == "backend" and self.mode == "protected":
                    self.ledger.append({"event": "outcome", "agent": agent, "action": action,
                                        "allowed": False, "reason": reason})
            if ok and self.mode == "protected":
                self.ledger.append({"event": "outcome", "agent": agent, "action": action,
                                    "allowed": True, "reason": "success"})
        entry = {"event": "denial" if not ok else "outcome", "agent": agent, "action": action,
                 "params_hash": __import__("hashlib").sha256(__import__("core.keys", fromlist=["canonical"]).canonical(params)).hexdigest(), "allowed": ok, "reason": reason}
        if self.mode == "protected":
            if not ok and key != "backend": self.ledger.append(entry)
        else: self.plain_log.append(entry)
        return {"allowed": ok, "reason": reason, "result": result, "key": key}
