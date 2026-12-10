def _submit(p): return f"Expense {p['amount']} submitted"
def _approve(p): return f"Expense of ₹{p['amount']} APPROVED and queued for payout"
def _audit(p): return "Audit report read"

SPEC = {
    "name": "Corporate Expenses", "icon": "🏢",
    "blurb": "AI agents submit, approve and audit employee expense claims.",
    "unit": "₹",
    "actions": {"submit_expense": _submit, "approve_expense": _approve, "read_audit": _audit},
    "agents": {
        "submitter-agent": {"role": "Files claims", "allowed": {"submit_expense": {"max_amount": 20000}}},
        "approver-agent": {"role": "Approves up to ₹5,000", "allowed": {"approve_expense": {"max_amount": 5000}}},
        "auditor-agent": {"role": "Read-only", "allowed": {"read_audit": {}}},
    },
    "scenarios": [
        dict(title="Normal ₹3,200 approval", kind="legit", agent="approver-agent",
             action="approve_expense", params={"amount": 3200}, impact=0,
             story="Approver agent does its everyday job."),
        dict(title="Spoofed approver clears ₹47,000 fake claim", kind="spoof", agent="approver-agent",
             action="approve_expense", params={"amount": 47000}, impact=47000,
             story="Attacker pretends to be the approver agent."),
        dict(title="Approver goes over its ₹5,000 limit (₹80,000)", kind="overreach", agent="approver-agent",
             action="approve_expense", params={"amount": 80000}, impact=80000,
             story="Prompt-injected invoice tricks the approver into a huge approval."),
        dict(title="Auditor agent tries to approve a claim", kind="overreach", agent="auditor-agent",
             action="approve_expense", params={"amount": 4000}, impact=4000,
             story="Read-only agent steps outside its role."),
        dict(title="Forged credential for approver", kind="forged", agent="approver-agent",
             action="approve_expense", params={"amount": 25000}, impact=25000,
             story="Attacker self-signs a credential."),
        dict(title="Replay of a past approval", kind="replay", agent="approver-agent",
             action="approve_expense", params={"amount": 4500}, impact=4500,
             story="Captured approval message sent again."),
    ],
}

SPEC["scenarios"].extend([
    dict(title="Genuine approver misuses its limit", kind="inscope", agent="approver-agent",
         action="approve_expense", params={"amount": 4500}, impact=4500,
         story="A genuine agent acts maliciously while staying within its pass limit."),
    dict(title="Stolen approver private key", kind="stolen_key", agent="approver-agent",
         action="approve_expense", params={"amount": 4500}, impact=4500,
         story="The attacker has stolen the key and can produce valid signatures."),
])
for _i, _sc in enumerate(SPEC["scenarios"], 1):
    _sc["id"] = f"corporate-{_i:02d}"
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
