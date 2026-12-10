def _att(p): return f"Attendance marked for {p['student']}"
def _marks(p): return f"Marks of {p['student']} set to {p['marks']}"
def _result(p): return "Results published"

SPEC = {
    "name": "College / University", "icon": "🎓",
    "blurb": "Agents mark attendance, enter grades and publish results.",
    "unit_symbol": "", "unit_label": "records",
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
    dict(id="grading-tricked-wrong-student", title="Tricked grading agent gives 100 to the wrong student", kind="inscope", agent="grading-agent",
         action="set_marks", params={"student": "S-777", "marks": 100}, impact=1,
         story="Valid range, valid role."),
    dict(id="results-key-stolen", title="Stolen results key publishes results early", kind="stolen_key", agent="results-agent",
         action="publish_result", params={}, impact=1,
         story="Genuine key and pass."),
    dict(id="stolen-grading-key-over-limit", title="Stolen grading key tries marks of 300", kind="overreach", agent="grading-agent",
         action="set_marks", params={"student": "S-777", "marks": 300}, impact=1,
         story="Even with the real key, the pass limit blocks it."),
])
_SCENARIO_IDS = ["attendance-present", "attendance-changes-marks", "spoofed-grading-100",
                 "invalid-marks-450", "replay-result-publish", "grading-tricked-wrong-student",
                 "results-key-stolen", "stolen-grading-key-over-limit"]
for _sc, _id in zip(SPEC["scenarios"], _SCENARIO_IDS):
    _sc["id"] = _id
    _sc["gateway_stops"] = _sc["kind"] not in {"inscope", "stolen_key"}
