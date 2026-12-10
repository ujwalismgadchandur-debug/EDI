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
