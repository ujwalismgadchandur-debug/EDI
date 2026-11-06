import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from domains import ALL
from domains.base import run_all


@pytest.mark.parametrize("name", list(ALL))
def test_protected_blocks_all_attacks_and_allows_legit(name):
    res = run_all(ALL[name], "protected")
    for r in res["rows"]:
        assert r["allowed"] == (not r["attack"]), r["scenario"]["title"]
    assert res["lost"] == 0


@pytest.mark.parametrize("name", list(ALL))
def test_naive_lets_attacks_through(name):
    res = run_all(ALL[name], "naive")
    assert all(r["allowed"] for r in res["rows"])
    assert res["lost"] == sum(s["impact"] for s in ALL[name]["scenarios"])


def test_ledger_tamper_detected():
    res = run_all(ALL["Bank"], "protected")
    led = res["gateway"].ledger
    assert led.verify() is None
    led.tamper(1, {"x": 1})
    assert led.verify() == 1


def test_reasons_specific():
    res = run_all(ALL["Corporate Expenses"], "protected")
    reasons = [r["reason"] for r in res["rows"]]
    assert any("impersonation" in x for x in reasons)
    assert any("exceeds limit" in x for x in reasons)
    assert any("replayed" in x for x in reasons)
    assert any("not signed by trusted issuer" in x for x in reasons)
