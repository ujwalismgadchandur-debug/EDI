import copy
import threading
import time

import pytest

from core.keys import KeyPair, canonical
from core.ledger import Ledger, verify_anchor
from core.gateway import FRESHNESS_WINDOW
from core.anchor import FileAnchor, MemoryAnchor, verify_against_anchor
from domains import ALL
from domains.base import World


def setup_world(domain="Bank"):
    world = World(ALL[domain])
    scenario = ALL[domain]["scenarios"][0]
    return world, world.gateway("protected"), scenario, world.build_request(scenario)


@pytest.mark.parametrize("field,value", [
    ("agent_id", "other"), ("credential_id", "other"), ("action", "other"),
    ("params", {"amount": 1, "to": "x"}), ("nonce", "other"), ("ts", 1),
    ("aud", "other"), ("cred_hash", "0" * 64), ("signature", "00" * 64),
])
def test_signed_request_field_mutation_denied_at_sig(field, value):
    _, gw, _, req = setup_world()
    req[field] = value
    assert gw.handle(req)["key"] == "sig"


@pytest.mark.parametrize("mutate", [
    lambda r: r.pop("action"), lambda r: r.update(params=[]),
    lambda r: r.update(credential=None), lambda r: r.update(signature=4),
    lambda r: r.update(nonce=None),
])
def test_malformed_requests_are_denied_and_logged(mutate):
    _, gw, _, req = setup_world()
    mutate(req)
    out = gw.handle(req)
    assert out["allowed"] is False and out["key"] == "shape"
    assert len(gw.ledger.blocks) == 2


@pytest.mark.parametrize("mutate", [
    lambda r: r.update(agent_id="a" * 129), lambda r: r.update(action="a" * 129),
    lambda r: r.update(nonce="n" * 129), lambda r: r.update(aud="d" * 129),
    lambda r: r.update(params={str(i): i for i in range(33)}),
    lambda r: r.update(params={"x": "v" * 4097}),
    lambda r: r.update(signature="z" * 128), lambda r: r.update(cred_hash="g" * 64),
])
def test_oversize_or_bad_hex_inputs_fail_shape(mutate):
    _, gw, _, req = setup_world()
    mutate(req)
    out = gw.handle(req)
    assert out["key"] == "shape" and out["allowed"] is False
    assert gw.ledger.blocks[-1]["data"]["event"] == "denied"


def test_allowed_actions_size_limit():
    _, gw, _, req = setup_world()
    req["credential"] = copy.deepcopy(req["credential"])
    req["credential"]["body"]["allowed_actions"]["x" * 4100] = {}
    assert gw.handle(req)["key"] == "shape"


def test_denial_strings_are_truncated_in_ledger():
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    agent = scenario["agent"]
    constraint = "unknown_" + "x" * 300
    cred = world.issuer.issue(agent, world.keys[agent].public_hex, "Bank",
                              {"transfer": {constraint: 1}})
    req = world._sign(world.keys[agent], agent, cred, "transfer", scenario["params"])
    gw = world.gateway("protected")
    assert gw.handle(req)["key"] == "limits"
    assert len(gw.ledger.blocks[-1]["data"]["reason"]) == 128


def test_denial_flood_emits_summary_block():
    _, gw, _, _ = setup_world()
    request = {"agent_id": "x" * 129}
    results = [gw.handle(request) for _ in range(1100)]
    assert all(not result["allowed"] and result["reason"] == "malformed request" for result in results)
    denied = [block["data"] for block in gw.ledger.blocks if block["data"].get("event") == "denied"]
    summaries = [block["data"] for block in gw.ledger.blocks if block["data"].get("event") == "denied-summary"]
    assert len(denied) == 1000
    assert len(summaries) == 1 and summaries[0]["count"] == 100
    assert gw.ledger.verify() is None


def test_limits_missing_negative_nan_string_bool_and_bounds():
    world, gw, _, req = setup_world()
    sc = dict(agent="transfer-agent", kind="legit", action="transfer",
              params={"amount": 12000, "to": "VENDOR-77"})
    # A correctly signed request for each malformed policy value.
    for value in (None, -1, "1", True, 50001):
        sc["params"] = {"amount": value, "to": "VENDOR-77"}
        request = world.build_request(sc)
        assert gw.handle(request)["key"] == "limits", value
    request = world.build_request(sc)
    request["params"]["amount"] = float("nan")
    from core import gateway as gateway_module
    original_verify = gateway_module.verify
    gateway_module.verify = lambda *_args: True
    try:
        assert gw.handle(request)["key"] == "shape"  # canonical JSON rejects NaN before policy evaluation
    finally:
        gateway_module.verify = original_verify
    sc["params"] = {"to": "VENDOR-77"}
    assert gw.handle(world.build_request(sc))["key"] == "limits"
    sc["params"] = {"amount": 50000, "to": "VENDOR-77"}
    assert world.gateway("protected").handle(world.build_request(sc))["allowed"]


def test_stale_request_denied():
    agent = "transfer-agent"
    world = World(ALL["Bank"])
    req = world.build_request(ALL["Bank"]["scenarios"][0])
    req["ts"] = 1
    body = {k: req[k] for k in ("agent_id", "credential_id", "action", "params", "nonce", "ts", "aud", "cred_hash")}
    req["signature"] = world.keys[agent].sign(body, "T-req-v1")
    assert world.gateway("protected").handle(req)["key"] == "replay"


def test_future_timestamp_remains_replay_until_stale(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr("core.gateway.time.time", lambda: now[0])
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    req = world.build_request(scenario)
    req["ts"] = int(now[0]) + FRESHNESS_WINDOW - 5
    signed = {k: req[k] for k in ("agent_id", "credential_id", "action", "params", "nonce", "ts", "aud", "cred_hash")}
    req["signature"] = world.keys[scenario["agent"]].sign(signed, "T-req-v1")
    gw = world.gateway("protected")
    assert gw.handle(req)["allowed"]
    for offset in (61, 100, 115):
        now[0] = 1000.0 + offset
        replayed = gw.handle(req)
        assert replayed["key"] == "replay" and "replayed" in replayed["reason"]
    now[0] = 1121.0
    stale = gw.handle(req)
    assert stale["key"] == "replay" and "freshness window" in stale["reason"]


def test_demo_credentials_refresh_before_expiry_and_requests_use_integer_ts():
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    agent = scenario["agent"]
    world.creds[agent] = world.issuer.issue(agent, world.keys[agent].public_hex, "Bank",
                                            world.spec["agents"][agent]["allowed"], ttl=30)
    req = world.build_request(scenario)
    assert isinstance(req["ts"], int)
    assert req["credential"]["body"]["expires_at"] - time.time() > 86000


def test_reserved_rate_limit_counts_only_requests_that_pass_checks():
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    agent = scenario["agent"]
    cred = world.issuer.issue(agent, world.keys[agent].public_hex, "Bank",
                              {"transfer": {"max_amount": 50000, "max_calls_per_minute": 1}})
    gw = world.gateway("protected")
    bad = world._sign(world.keys[agent], agent, cred, "read_kyc", {"customer": "C-1"})
    assert gw.handle(bad)["key"] == "scope"
    good1 = world._sign(world.keys[agent], agent, cred, "transfer", {"amount": 100, "to": "A"})
    assert gw.handle(good1)["allowed"]
    good2 = world._sign(world.keys[agent], agent, cred, "transfer", {"amount": 100, "to": "B"})
    count_before = len(gw._call_times[(cred["body"]["credential_id"], "transfer")])
    trace = gw.trace(good2)
    assert next(step for step in trace if step["key"] == "limits")["ok"] is False
    assert len(gw._call_times[(cred["body"]["credential_id"], "transfer")]) == count_before
    assert gw.handle(good2)["key"] == "limits"


def test_trace_rejects_invalid_rate_limit_configuration():
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    agent = scenario["agent"]
    cred = world.issuer.issue(agent, world.keys[agent].public_hex, "Bank",
                              {"transfer": {"max_calls_per_minute": 0}})
    req = world._sign(world.keys[agent], agent, cred, "transfer", {"amount": 1, "to": "A"})
    gw = world.gateway("protected")
    step = next(step for step in gw.trace(req) if step["key"] == "limits")
    assert step["ok"] is False
    assert "invalid max_calls_per_minute" in step["detail"]
    assert gw.handle(req)["key"] == "limits"


def test_not_before_skew_boundary(monkeypatch):
    monkeypatch.setattr("core.gateway.time.time", lambda: 1000.0)
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    req = world.build_request(scenario)
    req["credential"]["body"]["not_before"] = 1006.0
    body = req["credential"]["body"]
    req["credential"]["issuer_sig"] = world.issuer.keys.sign(body, "T-cred-v1")
    from core.keys import canonical
    import hashlib
    req["cred_hash"] = hashlib.sha256(canonical(body)).hexdigest()
    signed = {k: req[k] for k in ("agent_id", "credential_id", "action", "params", "nonce", "ts", "aud", "cred_hash")}
    req["signature"] = world.keys[scenario["agent"]].sign(signed, "T-req-v1")
    gw = world.gateway("protected")
    assert gw.handle(req)["key"] == "expiry"  # 5 seconds of skew are allowed; 6 are not
    body["not_before"] = 1005.0
    req["credential"]["issuer_sig"] = world.issuer.keys.sign(body, "T-cred-v1")
    req = world.build_request(scenario)
    assert world.gateway("protected").handle(req)["allowed"]


def test_expiry_boundary(monkeypatch):
    monkeypatch.setattr("core.gateway.time.time", lambda: 1000.0)
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    req = world.build_request(scenario)
    body = req["credential"]["body"]
    body["expires_at"] = 1000.0
    req["credential"]["issuer_sig"] = world.issuer.keys.sign(body, "T-cred-v1")
    from core.keys import canonical
    import hashlib
    req["cred_hash"] = hashlib.sha256(canonical(body)).hexdigest()
    signed = {k: req[k] for k in ("agent_id", "credential_id", "action", "params", "nonce", "ts", "aud", "cred_hash")}
    req["signature"] = world.keys[scenario["agent"]].sign(signed, "T-req-v1")
    assert world.gateway("protected").handle(req)["allowed"]
    body["expires_at"] = 999.999
    req["credential"]["issuer_sig"] = world.issuer.keys.sign(body, "T-cred-v1")
    req["cred_hash"] = hashlib.sha256(canonical(body)).hexdigest()
    signed["cred_hash"] = req["cred_hash"]
    req["signature"] = world.keys[scenario["agent"]].sign(signed, "T-req-v1")
    assert world.gateway("protected").handle(req)["key"] == "expiry"


def test_revoked_after_first_success_and_backend_exception():
    world, gw, sc, req = setup_world()
    assert gw.handle(req)["allowed"]
    world.issuer.revoke(req["credential_id"])
    req2 = world.build_request(sc)
    assert gw.handle(req2)["key"] == "revoked"
    world2, gw2, _, req3 = setup_world()
    gw2.actions[req3["action"]] = lambda _params: (_ for _ in ()).throw(RuntimeError("backend boom"))
    out = gw2.handle(req3)
    assert out["allowed"] is False and out["reason"].startswith("backend error")
    assert gw2.ledger.blocks[-1]["data"]["event"] == "outcome"
    assert gw2.ledger.blocks[-1]["data"]["error"] == "RuntimeError"


def test_ledger_failure_has_ledger_key_and_generic_reason(monkeypatch):
    _, gw, _, req = setup_world()
    monkeypatch.setattr(gw.ledger, "append", lambda _entry: (_ for _ in ()).throw(OSError("private path")))
    out = gw.handle(req)
    assert out == {"allowed": False, "reason": "ledger error", "result": None, "key": "ledger"}


def test_cross_domain_credential_denied():
    bank = World(ALL["Bank"])
    hospital = World(ALL["Hospital"])
    hospital.issuer = bank.issuer
    req = bank.build_request(ALL["Bank"]["scenarios"][0])
    assert hospital.gateway("protected").handle(req)["key"] == "domain"


def test_unknown_constraint_kind_denied():
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    agent = scenario["agent"]
    cred = world.issuer.issue(agent, world.keys[agent].public_hex, "Bank", {"transfer": {"upper_amount": 50000}})
    req = world._sign(world.keys[agent], agent, cred, "transfer", scenario["params"])
    assert world.gateway("protected").handle(req)["key"] == "limits"


def test_trace_distinguishes_scope_from_missing_backend():
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    agent = scenario["agent"]
    gw = world.gateway("protected")
    cred = world.issuer.issue(agent, world.keys[agent].public_hex, "Bank",
                              {"missing_action": {}})
    missing_backend = world._sign(world.keys[agent], agent, cred, "missing_action", {})
    step = next(s for s in gw.trace(missing_backend) if s["key"] == "scope")
    assert "backend unavailable" in step["detail"]
    cred = world.issuer.issue(agent, world.keys[agent].public_hex, "Bank", {})
    out_of_scope = world._sign(world.keys[agent], agent, cred, "transfer", {"amount": 1, "to": "A"})
    step = next(s for s in gw.trace(out_of_scope) if s["key"] == "scope")
    assert "outside granted scope" in step["detail"]


def test_same_nonce_concurrent_copies_only_one_allowed():
    _, gw, _, req = setup_world()
    results = []
    threads = [threading.Thread(target=lambda: results.append(gw.handle(copy.deepcopy(req)))) for _ in range(2)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sum(r["allowed"] for r in results) == 1, ([r["reason"] for r in results],
        [b["data"].get("error") for b in gw.ledger.blocks if b["data"].get("event") == "outcome"])


def test_ledger_hash_signature_anchor_and_truncation():
    ledger = Ledger(KeyPair())
    for n in range(4):
        ledger.append({"agent": str(n), "action": "x", "allowed": True})
    anchor = ledger.head()
    assert ledger.verify(anchor) is None
    ledger.tamper_and_rehash(1, {"agent": "changed", "action": "x", "allowed": True})
    assert ledger.verify() == 1
    intact = Ledger(KeyPair())
    for n in range(4):
        intact.append({"agent": str(n), "action": "x", "allowed": True})
    intact_anchor = intact.head()
    del intact.blocks[2:]
    assert intact.verify(intact_anchor) == 2


def test_pinned_ledger_verification_and_signed_anchor():
    trusted = KeyPair()
    rogue = KeyPair()
    ledger = Ledger(trusted)
    ledger.append({"agent": "a", "action": "x", "allowed": True})
    anchor = ledger.export_head()
    assert verify_anchor(anchor, trusted.public_hex)
    assert ledger.verify(expected_head=anchor, trusted_public_key=trusted.public_hex) is None
    assert ledger.verify(trusted_public_key=rogue.public_hex) == 0
    forged = {**anchor, "hash": "f" * 64}
    assert not verify_anchor(forged, trusted.public_hex)
    assert ledger.verify(expected_head=forged, trusted_public_key=trusted.public_hex) == forged["index"]

    ledger.signing_key = rogue
    ledger.append({"agent": "b", "action": "x", "allowed": True})
    assert ledger.verify(expected_head=anchor, trusted_public_key=trusted.public_hex) == anchor["index"] + 1


def test_empty_and_genesis_ledger_verify():
    ledger = Ledger()
    assert ledger.verify() is None
    assert ledger.head()[0] == 0
    ledger.blocks.clear()
    assert ledger.verify() is None


def test_persistent_ledger_save_and_load(tmp_path):
    key = KeyPair()
    path = tmp_path / "audit.jsonl"
    saved = Ledger(signing_key=key, path=path)
    saved.append({"agent": "agent-1", "action": "approve", "allowed": True})
    saved_head = saved.head()
    loaded = Ledger(signing_key=key, path=path)
    assert loaded.blocks == saved.blocks
    assert loaded.verify(expected_head=saved_head, trusted_public_key=key.public_hex) is None
    loaded.append({"agent": "agent-2", "action": "read", "allowed": False})
    assert len(path.read_text(encoding="utf-8").splitlines()) == 3
    assert Ledger(signing_key=key, path=path).verify() is None


def test_anchors_detect_truncation_and_ledger_key_swap():
    world = World(ALL["Bank"])
    anchor = MemoryAnchor()
    gateway = world.gateway("protected", anchor=anchor, anchor_interval=2)
    scenario = next(sc for sc in ALL["Bank"]["scenarios"] if sc["kind"] == "legit")
    request = world.build_request(scenario)
    assert gateway.handle(request)["allowed"]
    gateway.publish_anchor()
    assert verify_against_anchor(gateway.ledger, anchor, gateway.ledger.public_key) is None

    attacker_ledger = Ledger(KeyPair())
    assert verify_against_anchor(attacker_ledger, anchor, gateway.ledger.public_key) is not None

    gateway.ledger.blocks.pop()
    assert verify_against_anchor(gateway.ledger, anchor, gateway.ledger.public_key) is not None


def test_file_anchor_rejects_forged_latest_line(tmp_path):
    world = World(ALL["Bank"])
    gateway = world.gateway("protected")
    anchor = FileAnchor(tmp_path / "heads.jsonl")
    anchor.publish(gateway.ledger.export_head())
    assert verify_against_anchor(gateway.ledger, anchor, gateway.ledger.public_key) is None

    forged = anchor.latest()
    forged["sig"] = "00" * 64
    anchor.publish(forged)
    assert verify_against_anchor(gateway.ledger, anchor, gateway.ledger.public_key) is not None


def test_gateway_publishes_anchor_after_configured_block_interval():
    world = World(ALL["Bank"])
    anchor = MemoryAnchor()
    gateway = world.gateway("protected", anchor=anchor, anchor_interval=2)
    request = world.build_request(next(sc for sc in ALL["Bank"]["scenarios"]
                                       if sc["kind"] == "legit"))
    assert gateway.handle(request)["allowed"]
    assert anchor.latest()["index"] == 1
    gateway.publish_anchor()
    assert anchor.latest()["index"] == gateway.ledger.head()[0]


def test_concurrent_ledger_appends_keep_chain_valid():
    ledger = Ledger()
    threads = [threading.Thread(target=lambda i=i: ledger.append(
        {"agent": str(i), "action": "x", "allowed": True})) for i in range(50)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert ledger.verify() is None


def test_canonical_rejects_non_json_nan():
    with pytest.raises(ValueError):
        canonical(float("nan"))
