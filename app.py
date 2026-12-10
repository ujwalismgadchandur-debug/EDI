import streamlit as st
from pathlib import Path
from domains import ALL
from domains.base import run_all
import ui
import story
from domains.base import World, ATTACKS, LIMITS
from incidents import INCIDENTS
from core.anchor import verify_against_anchor

st.set_page_config(page_title="Trusted Agent Identity", page_icon="🔐", layout="wide")
st.html(ui.CSS)


def session_world(domain_name):
    worlds = st.session_state.setdefault("worlds", {})
    if domain_name not in worlds:
        worlds[domain_name] = World(ALL[domain_name])
    return worlds[domain_name]

with st.sidebar:
    st.html(ui.BRAND)
    domain = st.selectbox("Where are the agents working?", list(ALL),
                          format_func=lambda n: f"{ALL[n]['icon']} {n}")
    protected = st.toggle("Protection", value=False)
    st.caption("Off: the system trusts the agent's name only, like today's pipelines. "
               "On: signed credentials, limits, replay checks and a tamper-evident ledger.")
    rerun = st.button("Run the attacks again")

spec = ALL[domain]
mode = "protected" if protected else "naive"
key = f"{domain}-{mode}"
if st.session_state.get("key") != key or rerun:
    st.session_state.key = key
    st.session_state.res = run_all(spec, mode, world=session_world(domain))
    st.session_state.ledger_trusted_public_key = st.session_state.res["gateway"].ledger.public_key
    st.session_state.ledger_anchor = st.session_state.res["anchor"]
res = st.session_state.res


def replay(domain_name, scenario_id):
    """Run one scenario through both gateways with the same request."""
    replay_cache = st.session_state.setdefault("replay_cache", {})
    cache_key = (domain_name, scenario_id)
    if cache_key in replay_cache:
        return replay_cache[cache_key]
    spec = ALL[domain_name]
    sc = next(s for s in spec["scenarios"] if s["id"] == scenario_id)
    w = session_world(domain_name)
    req = w.build_request(sc)
    out = {}
    for m in ("naive", "protected"):
        gw = w.gateway(m)
        if sc["kind"] == "replay":
            gw.handle(req)
        trace = gw.trace(req)
        if sc["kind"] == "replay":
            gw.handle(dict(req))
            trace = gw.trace(req)
        out[m] = (trace, gw.handle(dict(req)))
    replay_cache[cache_key] = (req, out)
    return replay_cache[cache_key]


tab_start, tab_demo, tab_lab, tab_inc = st.tabs(["Start here", "Live demo", "Attack lab", "Real incidents"])

with tab_start:
    st.html(story.problem())
    st.html(story.idea())
    st.html(story.try_intro())
    corp = ALL["Corporate Expenses"]
    choices = {
        "The real approver agent, normal job": "normal-approval",
        "An attacker pretending to be the approver": "spoofed-approver-47k",
        "The real approver, tricked into \u20b980,000": "approver-over-limit-80k",
        "An attacker with a self-made pass": "forged-approver-credential",
    }
    who_pick = st.radio("Who is calling?", list(choices), horizontal=True, key="start-who")
    ssc = next(s for s in corp["scenarios"] if s["id"] == choices[who_pick])
    st.html(story.who(ssc["kind"]))
    _, sout = replay("Corporate Expenses", ssc["id"])
    l, r = st.columns(2)
    l.html(ui.side("Without protection: name check only", False))
    l.html(ui.pipeline(sout["naive"][0], False))
    l.html(ui.outcome(sout["naive"][1]["allowed"], ssc["kind"] in ATTACKS | LIMITS))
    r.html(ui.side("With protection: our gateway", True))
    r.html(story.caught_badge(sout["protected"][0], sout["protected"][1]["allowed"]))
    r.html(ui.pipeline(sout["protected"][0], True))
    r.html(ui.outcome(sout["protected"][1]["allowed"], ssc["kind"] in ATTACKS | LIMITS))
    st.html(story.limits())
    st.caption("Want the detail? Live demo shows five real-world domains and the tamper-evident ledger. "
               "Attack lab lets you pick any attack. Real incidents maps this to documented cases.")

with tab_demo:
    st.html(ui.hero(protected, spec, res))
    st.markdown(f"### {spec['icon']} {domain}")
    st.write(spec["blurb"])
    st.html(ui.agents(spec))

    st.markdown("### What happened to each request")
    st.html(ui.lanes(res, protected))

    st.markdown("### Inside the gateway")
    st.write("Pick a request and see the checks the gateway runs on it, in order, and the data behind them.")
    st.html(ui.strip(protected))
    scenario_ids = [r["scenario"]["id"] for r in res["rows"]]
    pick = st.selectbox("Request to inspect", scenario_ids,
                        format_func=lambda sid: next(r["scenario"]["title"] for r in res["rows"] if r["scenario"]["id"] == sid),
                        key=f"pick-{domain}")
    sc = next(r["scenario"] for r in res["rows"] if r["scenario"]["id"] == pick)
    w = res["world"]
    gw2 = w.gateway(mode)
    req = w.build_request(sc)
    if sc["kind"] == "replay":
        gw2.handle(req)
    left_c, right_c = st.columns([1.25, 1])
    left_c.html(ui.pipeline(gw2.trace(req), protected))
    right_c.html(ui.raw(req))

    st.markdown("### Audit ledger")
    if protected:
        led = res["gateway"].ledger
        anchor = st.session_state.ledger_anchor
        trusted_key = st.session_state.ledger_trusted_public_key
        bad = verify_against_anchor(led, anchor, trusted_key)
        if bad is None:
            st.success("Chain verified. No entry has been changed.")
        else:
            st.error(f"Tampering found at block {bad}. Every block after it is no longer trusted.")
        st.html(ui.chain(led, bad))
        b1, b2, b3, b4, _ = st.columns([1.15, 1.15, 1.25, 1, 2])
        if b1.button("Edit a past entry"):
            led.tamper(min(2, len(led.blocks) - 1), {"event": "edited by insider"})
            st.rerun()
        if b2.button("Edit and rehash"):
            led.tamper_and_rehash(min(2, len(led.blocks) - 1), {"event": "edited and rehashed"})
            st.rerun()
        if b3.button("Delete last blocks"):
            del led.blocks[max(1, len(led.blocks) - 2):]
            st.rerun()
        if b4.button("Restore ledger"):
            st.session_state.res = run_all(spec, mode, world=session_world(domain))
            st.session_state.ledger_trusted_public_key = st.session_state.res["gateway"].ledger.public_key
            st.session_state.ledger_anchor = st.session_state.res["anchor"]
            st.rerun()
    else:
        st.info("Without protection the log is a plain list anyone can edit without trace. Turn protection on to see the ledger.")


with tab_lab:
    st.html(ui.lab_banner())
    c1, c2 = st.columns(2)
    lab_domain = c1.selectbox("Domain", list(ALL), key="lab-domain", format_func=lambda n: f"{ALL[n]['icon']} {n}")
    lspec = ALL[lab_domain]
    attacks = [s for s in lspec["scenarios"] if s["kind"] in (ATTACKS | LIMITS)]
    lab_id = c2.selectbox("Attack", [s["id"] for s in attacks],
                          format_func=lambda sid: next(s["title"] for s in attacks if s["id"] == sid),
                          key=f"lab-sc-{lab_domain}")
    lsc = next(s for s in attacks if s["id"] == lab_id)
    st.html(ui.attack_steps(lsc["kind"]))
    st.caption(f"Attack type: {ui.KIND_NAME[lsc['kind']]}. {lsc['story']}")
    lreq, lout = replay(lab_domain, lsc["id"])
    a, b = st.columns(2)
    a.html(ui.side("Without protection: name check only", False))
    a.html(ui.pipeline(lout["naive"][0], False))
    a.html(ui.outcome(lout["naive"][1]["allowed"], True))
    b.html(ui.side("With protection: full verification", True))
    b.html(ui.pipeline(lout["protected"][0], True))
    b.html(ui.outcome(lout["protected"][1]["allowed"], True))
    st.button("Replay the animation", key="lab-replay")

with tab_inc:
    st.html(ui.incidents_banner(INCIDENTS))
    st.html(ui.tally(INCIDENTS))
    for inc in INCIDENTS:
        st.html(ui.incident_card(inc))
        with st.expander("Replay a similar attack in our gateway"):
            dname, scenario_id = inc["demo"]
            dsp = ALL[dname]
            dsc = next(s for s in dsp["scenarios"] if s["id"] == scenario_id)
            st.caption(f"Closest demo scenario: {dname} - {dsc['title']}")
            _, o = replay(dname, dsc["id"])
            x, y = st.columns(2)
            x.html(ui.side("Without protection", False))
            x.html(ui.outcome(o["naive"][1]["allowed"], True))
            y.html(ui.side("With protection", True))
            y.html(ui.pipeline(o["protected"][0], True))
            y.html(ui.outcome(o["protected"][1]["allowed"], True))
    st.caption("Our gateway verifies identity and limits what an agent may do. It cannot detect a malicious instruction, "
               "and it cannot help if an attacker also steals an agent's private key.")
