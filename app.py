import streamlit as st
from pathlib import Path
from domains import ALL
from domains.base import run_all
import ui
import story
import keymatch
import layout
from domains.base import World, ATTACKS, LIMITS
from incidents import INCIDENTS
from core.anchor import verify_against_anchor

st.set_page_config(page_title="Trusted Agent Identity", page_icon="🔐", layout="wide")
st.html(ui.CSS + layout.CSS + story.RAW_CSS + story.EXPLORER_CSS + keymatch.CSS)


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
    st.html(layout.protection_note(protected))
    rerun = st.button("Run the attacks again")

spec = ALL[domain]
mode = "protected" if protected else "naive"
key = f"{domain}-{mode}"
if st.session_state.get("key") != key or rerun:
    st.session_state.key = key
    st.session_state.res = run_all(spec, mode, world=session_world(domain))
    st.session_state.ledger_trusted_public_key = st.session_state.res["gateway"].ledger.public_key
    st.session_state.ledger_anchor = st.session_state.res["anchor"]
    st.session_state.explorer = {}
    if rerun:
        st.toast("All attacks re-run from scratch with fresh keys, passes and ledger.", icon="🔁")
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


tab_start, tab_demo, tab_inc = st.tabs(["Start here", "Live demo", "Real incidents"])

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
               "Pick any attack in the request explorer and compare it with and without protection. Real incidents maps this to documented cases.")

with tab_demo:
    st.html(ui.hero(protected, spec, res))

    with st.container(key="sec-situation"):
        st.html(layout.section(1, f"{spec['icon']} {domain}", spec["blurb"]))
        st.html(ui.agents(spec))

    with st.container(key="sec-flow"):
        st.html(layout.section(2, "How a request travels",
                               "Every request must pass the gateway before it can reach the real system."))
        st.html(ui.strip(protected))

    with st.container(key="sec-explorer"):
        st.html(layout.section(3, "Request explorer",
                               "Pick a request on the left. Its checks, keys, signature and pass are all shown together on the right."))
        w = res["world"]
        rows = {r["scenario"]["id"]: r for r in res["rows"]}
        cache = st.session_state.setdefault("explorer", {})
        pick_col, view_col = st.columns([1, 2.3], gap="large")
        with pick_col:
            pick = st.radio("Request to inspect", list(rows), key=f"pick-{domain}-{mode}",
                            label_visibility="collapsed",
                            format_func=lambda sid: f"{story.verdict(rows[sid])[2]} {rows[sid]['scenario']['title']}")
            st.html(story.EXPLORER_LEGEND)
        row = rows[pick]
        sc = row["scenario"]
        ck = (domain, mode, pick)
        if ck not in cache:
            gw2 = w.gateway(mode)
            rq = w.build_request(sc)
            if sc["kind"] == "replay":
                gw2.handle(rq)
            cache[ck] = (rq, gw2.trace(rq))
        req, trace = cache[ck]
        with view_col:
            st.html(story.explorer_header(row, protected))
            _, both = replay(domain, pick)
            st.html(story.compare_chips(both["naive"][1]["allowed"], both["protected"][1]["allowed"], row["attack"]))
            if sc["kind"] in ui.ATTACK_STEPS:
                with st.expander(f"What the attacker does ({ui.KIND_NAME[sc['kind']]})"):
                    st.html(ui.attack_steps(sc["kind"]))
            t_keys, t_checks, t_req, t_raw = st.tabs(["Key match", "Checks", "Request and pass", "Raw data"])
            with t_keys:
                cap, btn = st.columns([4, 1.3], vertical_alignment="center")
                cap.caption("Watch the keys being tested on this request.")
                btn.button("Replay animation", key="km-replay", use_container_width=True,
                           on_click=lambda: st.session_state.update(km_run=st.session_state.get("km_run", 0) + 1))
                st.html(keymatch.render(req, trace, row, protected, w.issuer.public_hex,
                                        st.session_state.get("km_run", 0)))
                with st.expander("Try to break it: see the key reject a damaged request"):
                    st.caption("This runs the real check on a copy of this request that we damage on purpose.")
                    dmg = st.radio("What do you change?", keymatch.TRY, key=f"km-try-{domain}-{mode}-{pick}")
                    st.html(keymatch.demo_html(req, dmg))
            with t_checks:
                if protected:
                    st.html(story.caught_badge(trace, row["allowed"]))
                st.html(ui.pipeline(trace, protected))
            with t_req:
                sent, shown, full = story.parts(req, spec.get("unit", ""))
                q1, q2 = st.columns(2, gap="medium")
                q1.html('<div class="raw"><b>1. What the agent sent</b>'
                        '<div class="sub">Every request carries these five things.</div>' + sent + '</div>')
                q2.html('<div class="raw"><b>2. The pass it showed</b>'
                        '<div class="sub">Issued earlier by the trusted authority. The gateway compares the request against it.</div>'
                        + shown + '</div>')
            with t_raw:
                st.html(f'<div class="raw"><pre>{full}</pre></div>')

        with st.expander("All requests at a glance (animated overview)"):
            st.html(ui.lanes(res, protected))

    with st.container(key="sec-ledger"):
        st.html(layout.section(4, "Audit ledger",
                               "Every decision is written into a chain of signed blocks. Try to tamper with it and watch the chain detect it."))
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
            b1, b2, b3, b4 = st.columns(4, gap="small")
            if b1.button("Edit a past entry", use_container_width=True):
                led.tamper(min(2, len(led.blocks) - 1), {"event": "edited by insider"})
                st.rerun()
            if b2.button("Edit and rehash", use_container_width=True):
                led.tamper_and_rehash(min(2, len(led.blocks) - 1), {"event": "edited and rehashed"})
                st.rerun()
            if b3.button("Delete last blocks", use_container_width=True):
                del led.blocks[max(1, len(led.blocks) - 2):]
                st.rerun()
            if b4.button("Restore ledger", use_container_width=True):
                st.session_state.res = run_all(spec, mode, world=session_world(domain))
                st.session_state.ledger_trusted_public_key = st.session_state.res["gateway"].ledger.public_key
                st.session_state.ledger_anchor = st.session_state.res["anchor"]
                st.rerun()
        else:
            st.info("Without protection the log is a plain list anyone can edit without trace. Turn protection on to see the ledger.")


with tab_inc:
    st.html(ui.incidents_banner(INCIDENTS))
    st.html(story.BANNER_FIX)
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