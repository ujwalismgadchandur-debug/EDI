from core.store import Store
from domains import ALL
from domains.base import World

db = "agent_identity.db"
world = World(ALL["Corporate Expenses"], Store(db))
sc = next(s for s in world.spec["scenarios"] if s["kind"] == "legit")
req = world.build_request(sc)

print("First send:", world.gateway("protected").handle(req)["reason"])

# Simulate a restart: a brand-new gateway with empty memory, same database file
fresh = world.gateway("protected")
out = fresh.handle(req)
print("After restart:", out["allowed"], "-", out["reason"])