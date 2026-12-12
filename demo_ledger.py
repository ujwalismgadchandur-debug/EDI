"""Shows the database and the tamper-evident hash chain on disk.
Run:  python demo_ledger.py          (makes fresh data, then prints it)
      python demo_ledger.py show     (only prints what is already saved)
"""
import json, os, sqlite3, sys
from core.ledger import Ledger
from core.keys import KeyPair
from core.store import Store
from domains import ALL
from domains.base import World

DB, LEDGER, PUB = "agent_identity.db", "audit_ledger.jsonl", "audit_ledger.pub"


def build():
    for f in (DB, DB + "-wal", DB + "-shm", LEDGER, PUB):
        if os.path.exists(f):
            os.remove(f)
    world = World(ALL["Corporate Expenses"], Store(DB))
    gw = world.gateway("protected")
    gw.ledger = Ledger(world.gateway_key, path=LEDGER)     # chain is saved to a file, block by block
    open(PUB, "w").write(gw.ledger.public_key)
    for sc in world.spec["scenarios"]:
        gw.handle(world.build_request(sc))


def show_db():
    print("\n=== DATABASE:", DB, "===")
    con = sqlite3.connect(DB)
    for t in ("credentials", "revocations", "nonces"):
        n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"\n[{t}]  {n} rows")
        cols = {"credentials": "credential_id, agent_id, domain", "revocations": "credential_id",
                "nonces": "agent_id, nonce"}[t]
        for r in con.execute(f"SELECT {cols} FROM {t} LIMIT 6"):
            print("  ", tuple(str(x)[:24] for x in r))


def show_chain():
    print("\n=== AUDIT LEDGER (hash chain):", LEDGER, "===")
    blocks = [json.loads(l) for l in open(LEDGER, encoding="utf-8")]
    for b in blocks:
        d = b["data"]
        ok = "" if d.get("allowed") is None else ("ALLOWED" if d["allowed"] else "DENIED ")
        print(f"#{b['index']:<2} {d.get('event',''):8} {str(d.get('agent','')):16} {str(d.get('action','')):18} {ok}")
        print(f"     prev={b['prev'][:12]}...  hash={b['hash'][:12]}...  sig={b['sig'][:12]}...")
    led = Ledger(KeyPair(), path=None)
    led.blocks = blocks
    pub = open(PUB).read().strip()
    bad = led.verify(trusted_public_key=pub)
    print("\nChain check with the gateway's public key:",
          "INTACT, no entry changed" if bad is None else f"BROKEN at block {bad}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] != "show":
        build()
    show_db()
    show_chain()
    print("\nTry it: open audit_ledger.jsonl, change any word in any line, then run: python demo_ledger.py show")