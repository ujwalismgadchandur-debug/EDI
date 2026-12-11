from pathlib import Path

from streamlit.testing.v1 import AppTest

from domains import ALL


def _assert_app_ok(app):
    assert not app.exception, [item.message for item in app.exception]


def _button(app, label):
    return next(widget for widget in app.button if widget.label == label)


def test_dashboard_domains_toggles_and_controls():
    app = AppTest.from_file(Path(__file__).parents[1] / "app.py").run()
    _assert_app_ok(app)

    for enabled in (True, False):
        next(widget for widget in app.toggle if widget.label == "Protection").set_value(enabled).run()
        _assert_app_ok(app)

    for name in ALL:
        next(widget for widget in app.selectbox
             if widget.label == "Where are the agents working?").set_value(name).run()
        _assert_app_ok(app)

    next(widget for widget in app.toggle if widget.label == "Protection").set_value(True).run()
    _assert_app_ok(app)
    _button(app, "Run the attacks again").click().run()
    _assert_app_ok(app)

    for tamper_button in ("Edit a past entry", "Edit and rehash", "Delete last blocks"):
        _button(app, tamper_button).click().run()
        _assert_app_ok(app)
        assert any("Tampering found at block" in item.value for item in app.error)

        _button(app, "Restore ledger").click().run()
        _assert_app_ok(app)
        assert any(item.value == "Chain verified. No entry has been changed."
                   for item in app.success)


def test_request_explorer_every_request_both_modes():
    app = AppTest.from_file(Path(__file__).parents[1] / "app.py").run()
    _assert_app_ok(app)
    for enabled in (False, True):
        next(w for w in app.toggle if w.label == "Protection").set_value(enabled).run()
        _assert_app_ok(app)
        picker = next(w for w in app.radio if w.label == "Request to inspect")
        for option in list(picker.options):
            picker.set_value(option).run()
            _assert_app_ok(app)
            picker = next(w for w in app.radio if w.label == "Request to inspect")


def test_key_match_view_for_every_attack_both_modes():
    from domains.base import World
    import keymatch
    for name, spec in ALL.items():
        w = World(spec)
        for mode in ("naive", "protected"):
            gw = w.gateway(mode)
            for sc in spec["scenarios"]:
                req = w.build_request(sc)
                if sc["kind"] == "replay":
                    gw.handle(dict(req))
                trace = gw.trace(req)
                row = {"scenario": sc, "allowed": gw.handle(dict(req))["allowed"], "reason": "x",
                       "attack": True}
                out = keymatch.render(req, trace, row, mode == "protected", w.issuer.public_hex)
                assert "kmfin" in out
                f = keymatch.facts(req, w.issuer.public_hex)
                if sc["kind"] in ("legit", "overreach", "expired", "revoked", "replay", "inscope", "stolen_key"):
                    assert f["pass_ok"] and f["req_ok"], (name, sc["id"])
                if sc["kind"] == "spoof":
                    assert f["pass_ok"] and not f["req_ok"], (name, sc["id"])
                if sc["kind"] == "forged":
                    assert not f["pass_ok"], (name, sc["id"])


def test_try_to_break_demo():
    from domains.base import World
    import keymatch
    w = World(ALL["Corporate Expenses"])
    req = w.build_request(next(s for s in ALL["Corporate Expenses"]["scenarios"] if s["kind"] == "legit"))
    assert keymatch.try_to_break(req, keymatch.TRY[0])[0] is True
    for choice in keymatch.TRY[1:]:
        assert keymatch.try_to_break(req, choice)[0] is False