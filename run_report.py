"""Run:  python test_report.py   -> prints the unit and integration test table with real results."""
import json, sys
sys.path.insert(0, ".")
from core.keys import KeyPair, verify
from core.credentials import Issuer, credential_signature_valid
from core.ledger import Ledger
from domains import ALL
from domains.base import World, run_all

R = []
def rec(i, desc, actual, ok): R.append((i, desc, actual, ok))

a, b = KeyPair(), KeyPair()
rec("UT-01", "Generate key pair", f"32-byte public key, second agent differs: {a.public_hex != b.public_hex}", len(bytes.fromhex(a.public_hex)) == 32 and a.public_hex != b.public_hex)
req = {"agent_id": "a", "action": "read", "params": {}, "nonce": "n1"}; sig = a.sign(req)
rec("UT-02", "Sign and verify", f"verify={verify(a.public_hex, req, sig)}", verify(a.public_hex, req, sig))
t = dict(req, action="approve")
rec("UT-03", "Altered request", f"verify={verify(a.public_hex, t, sig)}", not verify(a.public_hex, t, sig))
iss = Issuer(); cred = iss.issue("agent-a", a.public_hex, "demo", {"read": {}})
rec("UT-04", "Valid credential", f"valid={credential_signature_valid(cred, iss.public_hex)}", credential_signature_valid(cred, iss.public_hex))
fake = Issuer().issue("agent-a", a.public_hex, "demo", {"read": {}})
ed = json.loads(json.dumps(cred)); ed["body"]["allowed_actions"] = {"approve": {}}
bad = credential_signature_valid(fake, iss.public_hex) or credential_signature_valid(ed, iss.public_hex)
rec("UT-05", "Forged credential", f"forged/edited rejected={not bad}", not bad)
spec = ALL["Corporate Expenses"]; w = World(spec); ap = "approver-agent"; au = "auditor-agent"
cr = w.issuer.issue(ap, w.keys[ap].public_hex, spec["name"], spec["agents"][ap]["allowed"], ttl=-60)
o = w.gateway("protected").handle(w._sign(w.keys[ap], ap, cr, "approve_expense", {"amount": 100}))
rec("UT-06", "Expired credential", o["reason"], not o["allowed"] and "expired" in o["reason"])
o = w.gateway("protected").handle(w._sign(w.keys[au], au, w.creds[au], "approve_expense", {"amount": 4000}))
rec("UT-07", "Out-of-scope action", o["reason"], not o["allowed"] and "scope" in o["reason"])
L = Ledger()
for i in range(4): L.append({"event": i})
v0 = L.verify(); L.tamper(2, {"x": 1}); v1 = L.verify()
rec("UT-08", "Ledger tamper", f"intact={v0}, after edit flags block {v1}", v0 is None and v1 == 2)
g = w.gateway("protected")
def run(ag, act, par): return g.handle(w._sign(w.keys[ag], ag, w.creds[ag], act, par))
o = run(au, "read_audit", {}); rec("IT-01", "Agent A in-scope read", f"allowed={o['allowed']}: {o['result']}", o["allowed"])
o = run(ap, "approve_expense", {"amount": 3200}); rec("IT-02", "Agent B approves", f"allowed={o['allowed']}: {o['result']}", o["allowed"])
o = run(au, "approve_expense", {"amount": 4000}); rec("IT-03", "Agent A overreach", o["reason"], not o["allowed"])
kp = KeyPair(); outs = [
    g.handle(w._sign(kp, "agent-c", Issuer().issue("agent-c", kp.public_hex, spec["name"], {"approve_expense": {}}), "approve_expense", {"amount": 25000})),
    g.handle(w._sign(kp, "agent-c", w.issuer.issue("agent-c", kp.public_hex, spec["name"], {"read_audit": {}}, ttl=-60), "read_audit", {})),
    g.handle(w._sign(kp, "agent-c", w.issuer.issue("agent-c", kp.public_hex, spec["name"], {"read_audit": {}}), "approve_expense", {"amount": 500}))]
rec("IT-04", "Agent C bad credentials", " | ".join(x["reason"] for x in outs), not any(x["allowed"] for x in outs))
res = run_all(spec, "protected"); led = res["gateway"].ledger
n = len(res["rows"]); okc = sum(r["allowed"] for r in res["rows"])
rec("IT-05", "All scenarios + ledger", f"{okc} allowed, {n - okc} blocked, {len(led.blocks)} blocks, verify={led.verify()}", led.verify() is None and okc == 1)
led.rewrite(2, {"event": "insider"})
rec("EXTRA", "Insider recomputes all hashes", f"signature check flags block {led.verify()}", led.verify() == 2)
print(f"{'ID':7}{'Result':7}Actual")
for i, d, act, ok in R: print(f"{i:7}{'PASS' if ok else 'FAIL':7}{act}")
print(f"\n{sum(r[3] for r in R)}/{len(R)} passed"); sys.exit(0 if all(r[3] for r in R) else 1)
