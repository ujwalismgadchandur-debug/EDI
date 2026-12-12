from core.store import Store
from core.credentials import Issuer
from core.gateway import Gateway
from domains import ALL
from domains.base import World


def _legit(world):
    sc = next(s for s in world.spec["scenarios"] if s["kind"] == "legit")
    return sc, world.build_request(sc)


def test_store_basics(tmp_path):
    s = Store(str(tmp_path / "t.db"))
    assert s.use_nonce("a", "n1") is True
    assert s.use_nonce("a", "n1") is False
    assert s.nonce_seen("a", "n1") and not s.nonce_seen("a", "n2")
    s.revoke("c1"); s.revoke("c1")
    assert s.is_revoked("c1") and not s.is_revoked("c2")
    s.close()


def test_revocation_and_credentials_survive_restart(tmp_path):
    db = str(tmp_path / "t.db")
    s1 = Store(db); iss = Issuer(s1)
    cred = iss.issue("a", "ab" * 32, "d", {"x": {}})
    cid = cred["body"]["credential_id"]
    iss.revoke(cid); s1.close()
    s2 = Store(db); iss2 = Issuer(s2)
    assert cid in iss2.revoked
    assert s2.get_credential(cid) == cred
    assert [r[0] for r in s2.list_credentials("a")] == [cid]


def test_replay_blocked_even_after_gateway_restart(tmp_path):
    db = str(tmp_path / "t.db")
    world = World(ALL["Corporate Expenses"], Store(db))
    _, req = _legit(world)
    ok1 = world.gateway("protected").handle(req)
    assert ok1["allowed"] is True
    # "restart": a brand-new gateway object with empty memory, same database
    fresh = world.gateway("protected")
    assert fresh.seen_nonces == {}
    out = fresh.handle(req)
    assert out["allowed"] is False and out["key"] == "replay"
