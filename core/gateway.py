"""Verification gateway. Constraint grammar: ``max_<param>`` and ``min_<param>``.

``max_<param>`` constraints reject negative request values; malformed or missing
values are denied. ``max_calls_per_minute`` is reserved for per-action request
rate limits. Requests are limited to 128-character identity/action/nonce/audience
strings, 32 parameters, and 4096 canonical bytes for params and allowed actions.
Replay nonces are retained for ``2 * FRESHNESS_WINDOW + 5`` seconds.
"""
import math
import hashlib
import threading
import time
from collections import deque
from .keys import KeyPair, verify, canonical
from .credentials import credential_signature_valid
from .ledger import Ledger

FRESHNESS_WINDOW = 60


class Gateway:
    @staticmethod
    def _params_hash(params):
        try:
            raw = canonical(params)
        except Exception:
            raw = b"invalid-json-params"
        return hashlib.sha256(raw).hexdigest()

    def __init__(self, issuer_public_hex, is_revoked, ledger_key, backend_actions, whitelist,
                 mode="protected", domain="", anchor=None, anchor_interval=50, store=None):
        self.store = store
        self.issuer_public_hex = issuer_public_hex
        self.is_revoked = is_revoked
        self.actions = dict(backend_actions)
        self.whitelist = set(whitelist)
        self.mode = mode
        self.domain = domain
        self.ledger_key = ledger_key
        self.ledger = Ledger(self.ledger_key)
        if isinstance(anchor_interval, bool) or not isinstance(anchor_interval, int) or anchor_interval < 1:
            raise ValueError("anchor_interval must be a positive integer")
        self.anchor = anchor
        self.anchor_interval = anchor_interval
        self._last_anchor_block_count = 0
        self.plain_log = []
        self.seen_nonces = {}
        self.nonce_lock = threading.Lock()
        self._call_times = {}
        self.denial_lock = threading.Lock()
        self._denial_times = deque()
        self._suppressed_denials = 0
        self._last_denied_summary = None
        self._denied_summary_index = None

    def publish_anchor(self):
        """Publish the current signed head to the configured anchor on demand."""
        if self.anchor is None:
            return None
        signed_head = self.ledger.export_head()
        self.anchor.publish(signed_head)
        self._last_anchor_block_count = len(self.ledger.blocks)
        return signed_head

    def _append_ledger(self, data):
        self.ledger.append(data)
        if (self.anchor is not None
                and len(self.ledger.blocks) - self._last_anchor_block_count >= self.anchor_interval):
            self.publish_anchor()

    @staticmethod
    def _ledger_text(value):
        return str(value)[:128]

    @staticmethod
    def _hex_string(value, expected_length):
        if not isinstance(value, str) or len(value) != expected_length:
            return False
        try:
            return len(bytes.fromhex(value)) * 2 == expected_length
        except ValueError:
            return False

    def _append_denial(self, entry):
        now = time.time()
        with self.denial_lock:
            while self._denial_times and now - self._denial_times[0] >= 60:
                self._denial_times.popleft()
            if len(self._denial_times) < 1000:
                self._denial_times.append(now)
                self._append_ledger(entry)
                return
            self._denial_times.append(now)
            self._suppressed_denials += 1
            if self._last_denied_summary is None or now - self._last_denied_summary >= 60:
                self._last_denied_summary = now
                self._suppressed_denials = 1
                self._append_ledger({"event": "denied-summary", "count": self._suppressed_denials,
                                    "agent": "gateway", "action": "denied requests",
                                    "allowed": False, "reason": "denial flood summarized"})
                self._denied_summary_index = len(self.ledger.blocks) - 1
            else:
                self.ledger.update_block_data(self._denied_summary_index,
                    {"event": "denied-summary", "count": self._suppressed_denials,
                     "agent": "gateway", "action": "denied requests",
                     "allowed": False, "reason": "denial flood summarized"})
                if self.anchor is not None:
                    current_head = self.anchor.latest()
                    if current_head and current_head.get("index", -1) >= self._denied_summary_index:
                        self.publish_anchor()

    STEPS = [
        ("shape", "Is the request well formed?"),
        ("issuer", "Did the trusted issuer sign this pass?"),
        ("revoked", "Has the pass been revoked?"),
        ("expiry", "Is the pass still valid?"),
        ("domain", "Is this pass meant for this system?"),
        ("sig", "Did this agent's own key sign the request?"),
        ("owner", "Does the pass belong to this agent?"),
        ("scope", "Is this action allowed by the pass?"),
        ("limits", "Are the limits respected?"),
        ("replay", "Is this the first time we see this request?"),
    ]

    @staticmethod
    def _well_formed(req):
        try:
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
            if not isinstance(req.get("aud"), str) or not isinstance(req.get("ts"), (int, float)):
                return False
            if not isinstance(req.get("signature"), str) or not isinstance(req.get("cred_hash"), str):
                return False
            if not all(isinstance(body.get(k), typ)
                       and not (k in ("expires_at", "not_before") and isinstance(body.get(k), bool))
                       for k, typ in required.items()):
                return False
            if not isinstance(cred.get("issuer_sig"), str):
                return False
            if isinstance(req.get("ts"), bool) or not math.isfinite(req["ts"]):
                return False
            if any(len(req[k]) > 128 for k in ("agent_id", "action", "nonce", "aud")):
                return False
            if len(body["agent_id"]) > 128 or len(req["params"]) > 32:
                return False
            if len(canonical(req["params"])) > 4096 or len(canonical(body["allowed_actions"])) > 4096:
                return False
            if not Gateway._hex_string(req["signature"], 128) or not Gateway._hex_string(req["cred_hash"], 64):
                return False
            return True
        except Exception:
            return False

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
                if ck == "max_calls_per_minute":
                    if isinstance(cv, bool) or not isinstance(cv, int) or cv < 1:
                        return "invalid max_calls_per_minute constraint"
                    rate_key = (body["credential_id"], req["action"])
                    with self.nonce_lock:
                        calls = self._call_times.get(rate_key, ())
                        if len(calls) >= cv:
                            return "max_calls_per_minute exceeded"
                    continue
                kind, sep, param = ck.partition("_")
                if not sep or kind not in ("max", "min") or not param:
                    return f"unknown constraint kind: {ck}"
                if param not in req["params"]:
                    return f"missing parameter {param} required by limit"
                val = req["params"][param]
                if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
                    return f"invalid numeric parameter {param}"
                if isinstance(cv, bool) or not isinstance(cv, (int, float)) or not math.isfinite(cv):
                    return f"invalid limit for {param}"
                if kind == "max" and (val < 0 or val > cv):
                    return f"{param}={val} exceeds or violates max limit {cv}"
                if kind == "min" and val < cv:
                    return f"{param}={val} below minimum {cv}"
            return None

        def scope():
            if req["action"] not in body["allowed_actions"]:
                return f"action '{req['action']}' outside granted scope"
            if req["action"] not in self.actions:
                return f"backend unavailable for action '{req['action']}'"
            return None

        checks = {
            "shape": lambda: None,
            "issuer": lambda: None if credential_signature_valid(cred, self.issuer_public_hex) else "credential not signed by trusted issuer",
            "revoked": lambda: "credential revoked" if self.is_revoked(body["credential_id"]) else None,
            "expiry": lambda: "credential expired" if body["expires_at"] < time.time() else ("credential not yet valid" if time.time() < body["not_before"] - 5 else None),
            "domain": lambda: "credential domain does not match gateway domain" if body["domain"] != self.domain else None,
            "owner": lambda: None if body["agent_id"] == req["agent_id"] and body["credential_id"] == req["credential_id"] else "credential belongs to a different agent or credential id",
            "sig": lambda: None if verify(body["public_key"], signed, req["signature"], "T-req-v1") and req["cred_hash"] == hashlib.sha256(canonical(body)).hexdigest() else "request signature does not match agent key or credential body (impersonation)",
            "scope": scope,
            "limits": limits,
            "replay": lambda: "request audience does not match gateway domain" if req["aud"] != self.domain else ("request timestamp outside freshness window" if abs(time.time() - req["ts"]) > FRESHNESS_WINDOW else ("replayed request (nonce reused)" if (req["agent_id"], req["nonce"]) in self.seen_nonces else None)),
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

    def _reserve(self, req):
        """Atomically reserve a fresh nonce and an optional rate-limit slot."""
        if self.mode != "protected":
            return True, "reserved", None
        now = time.time()
        body = req["credential"]["body"]
        pair = (req["agent_id"], req["nonce"])
        constraints = body["allowed_actions"].get(req["action"], {})
        cap = constraints.get("max_calls_per_minute") if isinstance(constraints, dict) else None
        rate_key = (body["credential_id"], req["action"])
        with self.nonce_lock:
            if pair in self.seen_nonces or (self.store is not None and self.store.nonce_seen(*pair)):
                return False, "replayed request (nonce reused)", "replay"
            if cap is not None and (isinstance(cap, bool) or not isinstance(cap, int) or cap < 1):
                return False, "invalid max_calls_per_minute constraint", "limits"
            calls = self._call_times.setdefault(rate_key, deque())
            if cap is not None and len(calls) >= cap:
                return False, "max_calls_per_minute exceeded", "limits"
            if self.store is not None and not self.store.use_nonce(pair[0], pair[1], now):
                return False, "replayed request (nonce reused)", "replay"
            self.seen_nonces[pair] = now
            calls.append(now)
        return True, "reserved", None

    def _execute(self, req, params):
        """Write the intent, invoke the backend, and write its outcome."""
        agent, action = req["agent_id"], req["action"]
        if self.mode == "protected":
            try:
                self._append_ledger({"event": "intent", "agent": self._ledger_text(agent),
                                    "action": self._ledger_text(action), "allowed": True,
                                    "reason": "authorized", "params_hash": self._params_hash(params)})
            except Exception:
                return False, "ledger error", None, "ledger"
        try:
            result = self.actions[action](params)
        except Exception as exc:
            if self.mode == "protected":
                try:
                    self._append_ledger({"event": "outcome", "agent": self._ledger_text(agent),
                                        "action": self._ledger_text(action), "allowed": False,
                                        "reason": "backend error", "error": type(exc).__name__})
                except Exception:
                    return False, "ledger error", None, "ledger"
            return False, "backend error", None, "backend"
        if self.mode == "protected":
            try:
                self._append_ledger({"event": "outcome", "agent": self._ledger_text(agent),
                                    "action": self._ledger_text(action), "allowed": True,
                                    "reason": "success"})
            except Exception:
                return False, "ledger error", None, "ledger"
        return True, "success", result, None

    def handle(self, req):
        now = time.time()
        with self.nonce_lock:
            self.seen_nonces = {k: v for k, v in self.seen_nonces.items()
                                if now - v <= 2 * FRESHNESS_WINDOW + 5}
            if self.store is not None:
                self.store.prune_nonces(2 * FRESHNESS_WINDOW + 5)
            for rate_key, timestamps in list(self._call_times.items()):
                while timestamps and now - timestamps[0] >= 60:
                    timestamps.popleft()
                if not timestamps:
                    del self._call_times[rate_key]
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
            ok, reason, key = self._reserve(safe)
            if ok:
                ok, reason, result, key = self._execute(safe, params)
        entry = {"event": "denied" if not ok else "outcome", "agent": self._ledger_text(agent),
                 "action": self._ledger_text(action), "params_hash": self._params_hash(params),
                 "allowed": ok, "reason": self._ledger_text(reason)}
        if self.mode == "protected":
            if not ok and key != "backend":
                try:
                    self._append_denial(entry)
                except Exception:
                    ok, reason, key = False, "ledger error", "ledger"
        else: self.plain_log.append(entry)
        return {"allowed": ok, "reason": reason, "result": result, "key": key}
