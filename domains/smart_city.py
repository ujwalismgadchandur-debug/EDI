def _timing(p): return f"Signal {p['junction']} green time set to {p['green']}s"
def _override(p): return f"Emergency corridor opened at {p['junction']}"
def _all_green(p): return "ALL signals set to GREEN"

SPEC = {
    "name": "Smart-City Traffic", "icon": "🚦",
    "blurb": "Agents tune signal timings and open ambulance corridors.",
    "unit_symbol": "", "unit_label": "incidents",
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
    dict(id="signal-tricked-in-range", title="Tricked signal agent sets 90s green at rush hour", kind="inscope", agent="signal-agent",
         action="set_timing", params={"junction": "J-12", "green": 90}, impact=1,
         story="Inside the 20 to 90 s range."),
    dict(id="emergency-key-stolen", title="Stolen emergency key opens a corridor", kind="stolen_key", agent="emergency-agent",
         action="emergency_override", params={"junction": "J-3"}, impact=1,
         story="Genuine key and pass."),
    dict(id="stolen-signal-key-over-limit", title="Stolen signal key tries 300s green", kind="overreach", agent="signal-agent",
         action="set_timing", params={"junction": "J-12", "green": 300}, impact=1,
         story="Even with the real key, the pass limit blocks it."),
])
_SCENARIO_IDS = ["signal-45s-green", "signal-600s-green", "spoofed-all-green",
                 "revoked-emergency-corridor", "signal-tricked-in-range", "emergency-key-stolen",
                 "stolen-signal-key-over-limit"]
for _sc, _id in zip(SPEC["scenarios"], _SCENARIO_IDS):
    _sc["id"] = _id
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
