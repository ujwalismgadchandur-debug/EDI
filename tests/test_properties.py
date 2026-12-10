import copy
import random
import time

from domains import ALL
from domains.base import World


def _mutate(req, kind, index, rng, world):
    if kind == "drop":
        key = rng.choice(("agent_id", "action", "params", "nonce", "signature",
                          "credential", "credential_id", "ts", "aud", "cred_hash"))
        req.pop(key, None)
    elif kind == "type":
        field, value = rng.choice((
            ("agent_id", 27), ("action", None), ("params", []), ("nonce", 12),
            ("signature", []), ("credential", "not-a-credential"),
            ("ts", "now"), ("aud", False), ("cred_hash", 64),
        ))
        req[field] = value
    elif kind == "value":
        field = rng.choice(("agent_id", "action", "params", "signature", "cred_hash"))
        if field == "agent_id":
            req[field] = "impostor-" + str(index)
        elif field == "action":
            req[field] = "unknown-action-" + str(index)
        elif field == "params":
            req[field] = {"amount": -index - 1}
        elif field == "signature":
            req[field] = "00" * 64
        else:
            req[field] = "ab" * 32
    elif kind == "timestamp":
        req["ts"] = int(time.time()) + rng.choice((-120, 120))
    elif kind == "nonce":
        req["nonce"] = f"mutated-{index}-{rng.getrandbits(64):016x}"
    elif kind == "credential":
        agent = rng.choice(tuple(world.spec["agents"]))
        req["credential"] = world.issuer.issue(
            agent, world.keys[agent].public_hex, world.spec["name"],
            world.spec["agents"][agent]["allowed"],
        )
    elif kind == "body":
        body = req["credential"]["body"]
        req["credential"]["body"] = {**body, "domain": "Wrong Domain"}


def test_randomized_request_consistency_and_ledger_integrity():
    rng = random.Random(20261210)
    world = World(ALL["Bank"])
    gateway = world.gateway("protected")
    calls = {action: 0 for action in gateway.actions}
    original_actions = dict(gateway.actions)
    for action, backend in original_actions.items():
        def counting_backend(params, action=action, backend=backend):
            calls[action] += 1
            return backend(params)
        gateway.actions[action] = counting_backend

    scenarios = [scenario for scenario in world.spec["scenarios"]
                 if scenario["kind"] == "legit"]
    mutation_kinds = ("drop", "type", "value", "timestamp", "nonce", "credential", "body")

    for index in range(500):
        scenario = copy.deepcopy(rng.choice(scenarios))
        request = world.build_request(scenario)
        _mutate(request, rng.choice(mutation_kinds), index, rng, world)

        before_calls = dict(calls)
        before_blocks = len(gateway.ledger.blocks)
        trace = gateway.trace(request)
        failed = next((step["key"] for step in trace if step["ok"] is False), None)
        outcome = gateway.handle(request)

        assert outcome["allowed"] is (failed is None), (index, mutation_kinds, trace, outcome)
        assert outcome["key"] == failed, (index, trace, outcome)
        if not outcome["allowed"]:
            assert calls == before_calls, (index, calls, before_calls)
        assert (len(gateway.ledger.blocks) > before_blocks
                or any(block["data"].get("event") == "denied-summary"
                       for block in gateway.ledger.blocks)), index
        assert gateway.ledger.verify() is None, index
