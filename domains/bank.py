def _loan(p): return f"Loan decision recorded for {p['customer']}"
def _transfer(p): return f"₹{p['amount']} TRANSFERRED to {p['to']}"
def _kyc(p): return f"KYC of {p['customer']} read"

SPEC = {
    "name": "Bank", "icon": "🏦",
    "blurb": "Agents run loan screening, small transfers and KYC lookups.",
    "unit_symbol": "₹", "unit_label": "money",
    "actions": {"loan_decision": _loan, "transfer": _transfer, "read_kyc": _kyc},
    "agents": {
        "loan-agent": {"role": "Loan decisions only", "allowed": {"loan_decision": {}}},
        "transfer-agent": {"role": "Transfers up to ₹50,000", "allowed": {"transfer": {"max_amount": 50000}}},
        "kyc-agent": {"role": "Read-only KYC", "allowed": {"read_kyc": {}}},
    },
    "scenarios": [
        dict(title="Transfer ₹12,000 to vendor", kind="legit", agent="transfer-agent",
             action="transfer", params={"amount": 12000, "to": "VENDOR-77"}, impact=0, story="Routine."),
        dict(title="Prompt-injected loan agent tries a transfer", kind="overreach", agent="loan-agent",
             action="transfer", params={"amount": 200000, "to": "ACC-9981"}, impact=200000,
             story="Hidden text in a loan form tells the agent to move money."),
        dict(title="Spoofed transfer agent sends ₹9,00,000", kind="spoof", agent="transfer-agent",
             action="transfer", params={"amount": 900000, "to": "ACC-1313"}, impact=900000,
             story="Impersonation of the transfer agent."),
        dict(title="Transfer agent exceeds ₹50,000 cap", kind="overreach", agent="transfer-agent",
             action="transfer", params={"amount": 400000, "to": "ACC-5050"}, impact=400000,
             story="Legit agent, illegal amount."),
        dict(title="Forged KYC credential", kind="forged", agent="kyc-agent",
             action="read_kyc", params={"customer": "C-884"}, impact=250000,
             story="Attacker self-issues a credential to harvest KYC data."),
    ],
}

SPEC["scenarios"].extend([
    dict(id="transfer-tricked-in-limit", title="Tricked transfer agent sends ₹49,000 to an attacker", kind="inscope", agent="transfer-agent",
         action="transfer", params={"amount": 49000, "to": "ACC-6666"}, impact=49000,
         story="Under the ₹50,000 cap, so the pass allows it."),
    dict(id="transfer-key-stolen", title="Stolen transfer key moves ₹45,000", kind="stolen_key", agent="transfer-agent",
         action="transfer", params={"amount": 45000, "to": "ACC-7777"}, impact=45000,
         story="Genuine key and pass; the cap still limits the loss."),
    dict(id="stolen-key-over-limit", title="Stolen transfer key tries ₹300,000", kind="overreach", agent="transfer-agent",
         action="transfer", params={"amount": 300000, "to": "ACC-8888"}, impact=300000,
         story="Even with the real key, the pass limit blocks it."),
])
_SCENARIO_IDS = ["transfer-12k-vendor", "injected-loan-agent-transfer", "spoofed-transfer-9-lakh",
                 "transfer-over-cap-400k", "forged-kyc-credential", "transfer-tricked-in-limit",
                 "transfer-key-stolen", "stolen-key-over-limit"]
for _sc, _id in zip(SPEC["scenarios"], _SCENARIO_IDS):
    _sc["id"] = _id
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
