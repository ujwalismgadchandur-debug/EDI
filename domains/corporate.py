def _submit(p): return f"Expense {p['amount']} submitted"
def _approve(p): return f"Expense of ₹{p['amount']} APPROVED and queued for payout"
def _audit(p): return "Audit report read"

SPEC = {
    "name": "Corporate Expenses", "icon": "🏢",
    "blurb": "AI agents submit, approve and audit employee expense claims.",
    "unit_symbol": "₹", "unit_label": "money",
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
    dict(id="approver-tricked-in-limit", title="Tricked approver approves a fake ₹4,900 claim", kind="inscope", agent="approver-agent",
         action="approve_expense", params={"amount": 4900}, impact=4900,
         story="A hidden instruction in an invoice stays inside the ₹5,000 limit, so the pass allows it."),
    dict(id="approver-key-stolen", title="Attacker with the approver's stolen key approves ₹4,800", kind="stolen_key", agent="approver-agent",
         action="approve_expense", params={"amount": 4800}, impact=4800,
         story="Key and pass are both genuine. The gateway cannot tell, but the pass still caps the damage at ₹5,000."),
    dict(id="stolen-key-over-limit", title="Stolen approver key tries ₹60,000", kind="overreach", agent="approver-agent",
         action="approve_expense", params={"amount": 60000}, impact=60000,
         story="Even with the real key, the pass limit blocks it."),
])
_SCENARIO_IDS = ["normal-approval", "spoofed-approver-47k", "approver-over-limit-80k",
                 "auditor-approves-claim", "forged-approver-credential", "replay-past-approval",
                 "approver-tricked-in-limit", "approver-key-stolen", "stolen-key-over-limit"]
for _sc, _id in zip(SPEC["scenarios"], _SCENARIO_IDS):
    _sc["id"] = _id
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
