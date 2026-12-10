def _read(p): return f"Record of patient {p['patient']} read"
def _dispense(p): return f"Dispensed {p['drug']}"
def _bill(p): return f"Bill raised for {p['patient']}"

SPEC = {
    "name": "Hospital", "icon": "🏥",
    "blurb": "Agents handle patient records, pharmacy dispensing and billing.",
    "unit_symbol": "₹", "unit_label": "estimated harm or fine",
    "actions": {"read_record": _read, "dispense_drug": _dispense, "raise_bill": _bill},
    "agents": {
        "records-agent": {"role": "Reads patient records", "allowed": {"read_record": {}}},
        "pharmacy-agent": {"role": "Dispenses approved drugs", "allowed": {"dispense_drug": {}}},
        "billing-agent": {"role": "Raises bills only", "allowed": {"raise_bill": {"max_amount": 100000}}},
    },
    "scenarios": [
        dict(title="Pharmacy dispenses paracetamol", kind="legit", agent="pharmacy-agent",
             action="dispense_drug", params={"drug": "paracetamol"}, impact=0, story="Routine."),
        dict(title="Billing agent reads a private record", kind="overreach", agent="billing-agent",
             action="read_record", params={"patient": "P-1042"}, impact=500000,
             story="Privacy breach (data-protection fine)."),
        dict(title="Spoofed pharmacy agent dispenses controlled drug", kind="spoof", agent="pharmacy-agent",
             action="dispense_drug", params={"drug": "fentanyl"}, impact=1000000,
             story="Impersonation leads to dangerous dispensing."),
        dict(title="Expired night-shift credential used", kind="expired", agent="pharmacy-agent",
             action="dispense_drug", params={"drug": "morphine"}, impact=300000,
             story="Old credential still being accepted."),
        dict(title="Revoked records agent still reading", kind="revoked", agent="records-agent",
             action="read_record", params={"patient": "P-2211"}, impact=500000,
             story="Compromised agent was revoked, but whitelist ignores that."),
    ],
}

SPEC["scenarios"].extend([
    dict(id="records-agent-tricked", title="Tricked records agent reads a VIP record", kind="inscope", agent="records-agent",
         action="read_record", params={"patient": "P-0007"}, impact=200000,
         story="Reading records is within its role, so the pass allows it."),
    dict(id="pharmacy-key-stolen", title="Stolen pharmacy key dispenses tramadol", kind="stolen_key", agent="pharmacy-agent",
         action="dispense_drug", params={"drug": "tramadol"}, impact=300000,
         story="The pass has no drug restriction, so a genuine key is enough."),
    dict(id="stolen-key-out-of-scope", title="Stolen records key tries to dispense a drug", kind="overreach", agent="records-agent",
         action="dispense_drug", params={"drug": "morphine"}, impact=300000,
         story="Even with the real key, the pass does not allow dispensing drugs."),
])
_SCENARIO_IDS = ["pharmacy-dispenses-paracetamol", "billing-reads-private-record",
                 "spoofed-pharmacy-controlled-drug", "expired-night-shift-credential",
                 "revoked-records-agent", "records-agent-tricked", "pharmacy-key-stolen",
                 "stolen-key-out-of-scope"]
for _sc, _id in zip(SPEC["scenarios"], _SCENARIO_IDS):
    _sc["id"] = _id
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
