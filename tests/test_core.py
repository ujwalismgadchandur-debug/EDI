import pytest
from domains import ALL
from domains.base import run_all, ATTACKS, LIMITS
from incidents import INCIDENTS


@pytest.mark.parametrize("name", list(ALL))
def test_protected_blocks_all_attacks_and_allows_legit(name):
    res = run_all(ALL[name], "protected")
    for r in res["rows"]:
        assert r["expected_blocked"] == (r["scenario"]["kind"] in ATTACKS)
        if r["expected_blocked"]:
            assert r["allowed"] is False, r["scenario"]["id"]
        else:
            assert r["allowed"] is True, r["scenario"]["id"]
    assert res["lost"] == sum(r["scenario"]["impact"] for r in res["rows"]
                               if r["scenario"]["kind"] in LIMITS)


@pytest.mark.parametrize("name", list(ALL))
def test_naive_lets_attacks_through(name):
    res = run_all(ALL[name], "naive")
    assert all(r["allowed"] for r in res["rows"] if r["scenario"]["kind"] != "legit")
    assert all(r["allowed"] for r in res["rows"])
    assert res["lost"] == sum(r["scenario"]["impact"] for r in res["rows"] if r["attack"])


def test_scenario_and_incident_ids_are_stable_and_valid():
    for name, spec in ALL.items():
        ids = [scenario["id"] for scenario in spec["scenarios"]]
        assert len(ids) == len(set(ids)), name
    for incident in INCIDENTS:
        domain, scenario_id = incident["demo"]
        assert scenario_id in {scenario["id"] for scenario in ALL[domain]["scenarios"]}


def test_ledger_tamper_detected():
    res = run_all(ALL["Bank"], "protected")
    led = res["gateway"].ledger
    assert led.verify() is None
    led.tamper(1, {"x": 1})
    assert led.verify() == 1


def test_reasons_specific():
    res = run_all(ALL["Corporate Expenses"], "protected")
    keys = [r["key"] for r in res["rows"]]
    assert "sig" in keys
    assert "limits" in keys
    assert "replay" in keys
    assert "issuer" in keys


def test_insider_rewrite_of_all_hashes_is_caught():
    res = run_all(ALL["Bank"], "protected")
    led = res["gateway"].ledger
    led.rewrite(2, {"event": "edited by insider"})
    assert led.verify() == 2          # hashes now line up, but the signature no longer matches


def test_hashes_alone_would_not_catch_rewrite():
    from core.ledger import Ledger
    led = Ledger()
    for i in range(4):
        led.append({"event": i})
    led.rewrite(1, {"event": "x"})
    assert led.verify() == 1