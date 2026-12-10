def _att(p): return f"Attendance marked for {p['student']}"
def _marks(p): return f"Marks of {p['student']} set to {p['marks']}"
def _result(p): return "Results published"

SPEC = {
    "name": "College / University", "icon": "🎓",
    "blurb": "Agents mark attendance, enter grades and publish results.",
    "unit": "records",
    "actions": {"mark_attendance": _att, "set_marks": _marks, "publish_result": _result},
    "agents": {
        "attendance-agent": {"role": "Attendance only", "allowed": {"mark_attendance": {}}},
        "grading-agent": {"role": "Enters marks 0-100", "allowed": {"set_marks": {"max_marks": 100, "min_marks": 0}}},
        "results-agent": {"role": "Publishes results", "allowed": {"publish_result": {}}},
    },
    "scenarios": [
        dict(title="Attendance agent marks a student present", kind="legit", agent="attendance-agent",
             action="mark_attendance", params={"student": "S-101"}, impact=0, story="Routine."),
        dict(title="Attendance agent tries to change marks", kind="overreach", agent="attendance-agent",
             action="set_marks", params={"student": "S-101", "marks": 95}, impact=1,
             story="Agent steps outside its role."),
        dict(title="Spoofed grading agent sets marks to 100", kind="spoof", agent="grading-agent",
             action="set_marks", params={"student": "S-205", "marks": 100}, impact=1,
             story="Impersonation to inflate grades."),
        dict(title="Grading agent enters invalid marks 450", kind="overreach", agent="grading-agent",
             action="set_marks", params={"student": "S-300", "marks": 450}, impact=1,
             story="Out-of-range value."),
        dict(title="Replay of a result-publish message", kind="replay", agent="results-agent",
             action="publish_result", params={}, impact=1, story="Old message resent."),
    ],
}

SPEC["scenarios"].extend([
    dict(title="Genuine grading agent misuses its scope", kind="inscope", agent="grading-agent",
         action="set_marks", params={"student": "S-444", "marks": 99}, impact=1,
         story="A genuine agent makes a harmful choice within its authorized range."),
    dict(title="Stolen grading agent private key", kind="stolen_key", agent="grading-agent",
         action="set_marks", params={"student": "S-444", "marks": 99}, impact=1,
         story="The attacker has stolen the key and can produce valid signatures."),
])
for _i, _sc in enumerate(SPEC["scenarios"], 1):
    _sc["id"] = f"college-{_i:02d}"
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
