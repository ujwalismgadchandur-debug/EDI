def _timing(p): return f"Signal {p['junction']} green time set to {p['green']}s"
def _override(p): return f"Emergency corridor opened at {p['junction']}"
def _all_green(p): return "ALL signals set to GREEN"

SPEC = {
    "name": "Smart-City Traffic", "icon": "🚦",
    "blurb": "Agents tune signal timings and open ambulance corridors.",
    "unit": "incidents",
    "actions": {"set_timing": _timing, "emergency_override": _override, "all_green": _all_green},
    "agents": {
        "signal-agent": {"role": "Timing 20-90s", "allowed": {"set_timing": {"min_green": 20, "max_green": 90}}},
        "emergency-agent": {"role": "Ambulance corridor", "allowed": {"emergency_override": {}}},
    },
    "scenarios": [
        dict(title="Signal agent sets 45s green", kind="legit", agent="signal-agent",
             action="set_timing", params={"junction": "J-12", "green": 45}, impact=0, story="Routine."),
        dict(title="Signal agent sets 600s green (gridlock)", kind="overreach", agent="signal-agent",
             action="set_timing", params={"junction": "J-12", "green": 600}, impact=1,
             story="Out-of-range timing."),
        dict(title="Spoofed agent sets ALL signals green", kind="spoof", agent="signal-agent",
             action="all_green", params={}, impact=1, story="Impersonation causes city-wide crashes."),
        dict(title="Revoked emergency agent opens corridor", kind="revoked", agent="emergency-agent",
             action="emergency_override", params={"junction": "J-3"}, impact=1,
             story="Compromised agent revoked, still accepted by whitelist."),
    ],
}

SPEC["scenarios"].extend([
    dict(title="Genuine signal agent misuses its timing scope", kind="inscope", agent="signal-agent",
         action="set_timing", params={"junction": "J-9", "green": 80}, impact=1,
         story="A genuine agent chooses a harmful setting that remains within its authorized range."),
    dict(title="Stolen signal agent private key", kind="stolen_key", agent="signal-agent",
         action="set_timing", params={"junction": "J-9", "green": 80}, impact=1,
         story="The attacker has stolen the key and can produce valid signatures."),
])
for _i, _sc in enumerate(SPEC["scenarios"], 1):
    _sc["id"] = f"smart-city-{_i:02d}"
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
