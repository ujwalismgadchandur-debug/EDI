"""'Start here' tab: explains the project in plain language before any technical detail."""
import html
import json
import time

import ui

e = html.escape

CSS = """
<style>
.sh{margin:6px 0 4px;font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;font-size:.78rem;letter-spacing:.2em;
    text-transform:uppercase;color:var(--neon,#E04B63);font-weight:700}
.big{font-family:'Bebas Neue','Segoe UI',Arial,sans-serif;font-size:2.3rem;line-height:1.05;margin:0 0 6px;color:#fff}
.lead{color:var(--muted,#b9aab0);font-size:1.02rem;max-width:70ch;line-height:1.55;margin:0 0 14px}
.cards{display:flex;gap:14px;flex-wrap:wrap;margin:8px 0 18px}
.card{flex:1 1 220px;background:var(--panel,#120A0D);border:1px solid var(--line,#3a1f2b);border-radius:16px;padding:16px 18px}
.card .n{font-size:.75rem;letter-spacing:.14em;color:var(--neon,#E04B63);font-weight:700}
.card h4{margin:4px 0 6px;color:#fff;font-size:1.08rem}
.card p{margin:0;color:var(--muted,#b9aab0);font-size:.92rem;line-height:1.5}
.card.hl{border-color:var(--neon,#E04B63);box-shadow:0 0 22px rgba(224,75,99,.2)}
.two{display:flex;gap:14px;flex-wrap:wrap;margin:8px 0 6px}
.chk{flex:1 1 320px;border-radius:16px;padding:16px 20px;border:1px solid var(--line,#3a1f2b);background:var(--panel,#120A0D)}
.chk .story-tag{display:inline-block;font-size:.74rem;font-weight:700;letter-spacing:.12em;padding:3px 10px;border-radius:99px;
          background:var(--neon,#E04B63);color:#fff;margin-bottom:8px}
.chk h4{margin:0 0 6px;color:#fff;font-size:1.15rem}
.chk p{margin:0 0 8px;color:var(--muted,#b9aab0);font-size:.92rem;line-height:1.5}
.chk ul{margin:0;padding-left:18px;color:#e9dde1;font-size:.88rem;line-height:1.7}
.who{border-left:3px solid var(--neon,#E04B63);padding:8px 14px;margin:6px 0 14px;color:#e9dde1;background:rgba(224,75,99,.07);
     border-radius:0 12px 12px 0;font-size:.95rem;line-height:1.5}
.caught{display:inline-block;margin:4px 0 10px;padding:6px 14px;border-radius:99px;font-weight:700;font-size:.9rem}
.caught.c1{background:#E04B63;color:#fff}.caught.c2{background:#FBBF24;color:#1b1203}
.caught.none{background:#34D399;color:#04121A}.caught.na{background:#64748b;color:#fff}
.lim{background:var(--panel,#120A0D);border:1px dashed var(--line,#3a1f2b);border-radius:14px;padding:12px 18px;color:var(--muted,#b9aab0);
     font-size:.9rem;line-height:1.6}
.lim b{color:#fff}
</style>
"""


def problem():
    return CSS + """
<div class="sh">The problem</div>
<div class="big">AI agents now act on real systems. Who checks they are who they say they are?</div>
<p class="lead">Companies are letting AI agents approve payments, update patient records and change bank limits on their own.
Most systems today only check the agent's <b>name</b>. A name is just text. Anyone can type it.</p>
<div class="cards">
 <div class="card"><div class="n">RISK 1</div><h4>Pretending</h4><p>An attacker says "I am the approver agent" and the system believes it.</p></div>
 <div class="card"><div class="n">RISK 2</div><h4>Going too far</h4><p>A real agent is tricked into doing more than it should, like approving ₹80,000 instead of ₹5,000.</p></div>
 <div class="card"><div class="n">RISK 3</div><h4>No trustworthy record</h4><p>If something goes wrong, the logs can be edited afterwards, so nobody can prove what happened.</p></div>
</div>"""


def idea():
    return """
<div class="sh">Our solution</div>
<div class="big">A gateway that asks for proof, not just a name</div>
<p class="lead">We put one checkpoint between every AI agent and the real system. Nothing reaches the system unless it passes.
Each agent carries two things:</p>
<div class="cards">
 <div class="card"><div class="n">THING 1</div><h4>A signed pass</h4>
   <p>Issued by a trusted authority. It says what this agent may do and the limits, for example "approve expenses up to ₹5,000". Like an employee ID badge.</p></div>
 <div class="card"><div class="n">THING 2</div><h4>A private key</h4>
   <p>A secret only that agent holds. It signs every request, like a personal signature on a cheque. It cannot be copied from the pass.</p></div>
 <div class="card hl"><div class="n">THE GATEWAY</div><h4>The guard</h4>
   <p>Checks the pass and the signature on every request, then writes the decision into a tamper-evident log.</p></div>
</div>
<div class="two">
 <div class="chk"><span class="story-tag">CHECK 1</span><h4>Are you really who you say you are?</h4>
  <p>This is identity. Stops impersonation.</p>
  <ul><li>Was the pass signed by the trusted issuer?</li><li>Does the pass belong to this agent?</li>
  <li>Did this agent's own key sign the request?</li></ul></div>
 <div class="chk"><span class="story-tag">CHECK 2</span><h4>Are you allowed to do this?</h4>
  <p>This is permission. Stops going beyond your role.</p>
  <ul><li>Is this action on the pass?</li><li>Is the amount within the limit?</li>
  <li>Is the pass still valid, not expired or cancelled, and is this request new?</li></ul></div>
</div>"""


def try_intro():
    return """
<div class="sh">Try it yourself</div>
<div class="big">Pick who is knocking on the door</div>
<p class="lead">This runs the real gateway. The left side is how most systems work today. The right side is our system. Same request on both sides.</p>"""


# friendly description of who is calling, per scenario kind
WHO = {
    "legit": "The real approver agent, doing its everyday job: approve a ₹3,200 claim.",
    "spoof": "An attacker types the approver agent's name and asks to approve a ₹47,000 fake claim. They have a copy of the pass but not the agent's private key.",
    "overreach": "The real approver agent, with its genuine pass and key, has been tricked by a hidden instruction in an invoice into approving ₹80,000. Its pass only allows ₹5,000.",
    "forged": "An attacker makes up their own pass that allows everything, signs it themselves, and sends it under the approver agent's name.",
    "replay": "An attacker records a genuine approval and sends the exact same message again.",
    "inscope": "A genuine agent follows a harmful instruction while staying within the exact limits on its signed pass.",
    "stolen_key": "An attacker has stolen the agent's private key and can create valid signatures until the pass is revoked.",
}

CHECK1 = {"issuer", "owner", "sig"}
CHECK2 = {"scope", "limits", "expiry", "revoked", "replay", "domain"}


def caught_badge(trace, protected_allowed):
    """Which of the two checks stopped it (protected side)."""
    failed = next((s for s in trace if s["ok"] is False), None)
    if failed is None:
        return '<span class="caught none">Passed both checks</span>'
    if failed["key"] in CHECK1:
        return '<span class="caught c1">Stopped by Check 1: identity</span>'
    return '<span class="caught c2">Stopped by Check 2: permission</span>'


def who(kind):
    return f'<div class="who"><b>Who is calling:</b> {e(WHO[kind])}</div>'


def limits():
    return """
<div class="sh">Honest limits</div>
<div class="lim"><b>What it does not do:</b> it cannot read an agent's mind. If a genuine agent is tricked, the gateway cannot tell the instruction was
malicious. It only makes sure the damage stays inside what that agent's pass allows. It also cannot help if an attacker steals the agent's private key,
and it protects <b>actions</b>, not data (it is not encryption).</div>"""


def _limit(k, v, unit):
    kind, _, param = k.partition("_")
    v = f"{unit}{ui.inr(v)}" if isinstance(v, (int, float)) and unit else v
    return {"max": f"{param} up to {v}", "min": f"{param} at least {v}"}.get(kind, f"{k} = {v}")


def ui_short(h):
    h = str(h)
    return h if len(h) <= 17 else f"{h[:10]}...{h[-6:]}"


def _row(label, value, hint):
    return (f'<div class="kv"><div class="k">{e(label)}</div><div class="v">{value}</div>'
            f'<div class="h">{e(hint)}</div></div>')


def parts(req, unit=""):
    """Return (sent_rows, pass_rows, raw_json) as html strings."""
    unit = "\u20b9" if str(unit).startswith("\u20b9") else ""
    cred = req["credential"]["body"]
    left = round((cred["expires_at"] - time.time()) / 60)
    life = f"{left} more minutes" if left > 0 else "already expired"
    params = ", ".join(f"{k}: {unit + ui.inr(v) if isinstance(v, (int, float)) and unit and k == 'amount' else v}"
                       for k, v in req["params"].items()) or "none"
    allowed = "".join(f"<div>{e(a)}" + (f" ({e('; '.join(_limit(k, v, unit) for k, v in c.items()))})" if c else " (no limits)") + "</div>"
                      for a, c in cred["allowed_actions"].items())
    sent = (_row("Who it says it is", f"<code>{e(req['agent_id'])}</code>", "Just a name. Anyone can type this, so it proves nothing on its own.")
            + _row("What it wants to do", f"<code>{e(req['action'])}</code>", "The action it is asking the real system to carry out.")
            + _row("Details", e(params), "The values for this action, such as the amount.")
            + _row("One-time number", f"<code>{e(req['nonce'][:10])}...</code>", "Unique for every request, so a copied request cannot be sent again.")
            + _row("Signature", f"<code>{e(req['signature'][:20])}...</code>", "Made with the agent's private key. Proves the agent itself sent this request."))
    shown = (_row("Pass number", f"<code>{e(cred['credential_id'])}</code>", "Identifies this pass, so it can be cancelled if needed.")
             + _row("Belongs to", f"<code>{e(cred['agent_id'])}</code>", "The agent this pass was issued to.")
             + _row("Allowed to do", allowed, "What this agent may do and its limits. Anything else is refused.")
             + _row("Agent's public key", f"<code>{e(ui_short(req['credential']['body']['public_key']))}</code>", "Written in the pass. The gateway uses it to check the request's signature. It is not secret.")
             + _row("Valid for", e(life), "Passes expire. An old pass stops working.")
             + _row("Issuer's signature", f"<code>{e(req['credential']['issuer_sig'][:20])}...</code>", "Proves the trusted issuer made this pass. A pass made by anyone else fails."))
    j = lambda o: e(json.dumps(o, indent=1, ensure_ascii=False, default=str))
    full = {"request": {k: v for k, v in req.items() if k != "credential"}, "pass": req["credential"]}
    return sent, shown, j(full)


def panels(req, unit=""):
    sent, shown, full = parts(req, unit)
    return (RAW_CSS
            + '<div class="raw"><b>1. What the agent sent</b><div class="sub">Every request carries these five things.</div>' + sent + '</div>'
            + '<div class="raw"><b>2. The pass it showed</b><div class="sub">Issued earlier by the trusted authority. The gateway compares the request against it.</div>' + shown + '</div>'
            + f'<details class="raw"><summary>Show the raw data (for the technical reviewer)</summary><pre>{full}</pre></details>')


RAW_CSS = """<style>
.raw .sub{color:var(--muted,#b9aab0);font-size:.84rem;margin:-2px 0 10px;font-weight:400}
.kv{padding:8px 0;border-top:1px solid var(--line,#3a1f2b)}
.kv .k{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--neon,#E04B63);font-weight:700}
.kv .v{color:#fff;font-size:.95rem;margin:2px 0}.kv .v code{color:#F3B7C0;background:transparent;font-size:.88rem}
.kv .h{color:var(--muted,#b9aab0);font-size:.82rem;line-height:1.4}
details.raw summary{cursor:pointer;color:var(--muted,#b9aab0);font-size:.86rem}
</style>"""


# Makes the Real incidents banner timeline full width so the names never overlap
BANNER_FIX = """<style>
.tb:has(.tl){grid-template-columns:1fr!important;gap:22px}
.tb:has(.tl) p{max-width:70ch}
.tl .pt{padding:0 4px}.tl b{white-space:normal!important;line-height:1.25}
@media(max-width:820px){.tl{flex-wrap:wrap;row-gap:18px}.tl .pt{flex:1 1 30%}.tl:before{display:none}}
</style>"""


# Request explorer: one list on the left, everything about the picked request on the right
EXPLORER_CSS = """<style>
.xh{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:2px 0 4px}
.xh .tt{font-size:1.2rem;font-weight:700;color:#fff}
.chip{font-size:.74rem;letter-spacing:.1em;text-transform:uppercase;font-weight:800;padding:4px 10px;border-radius:999px;border:1px solid}
.chip.good{color:#34D399;border-color:#34D399;background:rgba(52,211,153,.10)}
.chip.bad{color:#FB7185;border-color:#FB7185;background:rgba(251,113,133,.10)}
.chip.neutral{color:#D5DBE3;border-color:#64748B;background:rgba(100,116,139,.12)}
.chip.warn{color:#FBBF24;border-color:#FBBF24;background:rgba(251,191,36,.10)}
.xs{color:var(--muted,#b9aab0);font-size:.9rem;margin:2px 0}
.xw{font-size:.88rem;margin:6px 0 10px;font-weight:600}
.xw.good{color:#34D399}.xw.bad{color:#FB7185}.xw.neutral{color:#D5DBE3}.xw.warn{color:#FBBF24}
.xrow{display:flex;gap:18px;flex-wrap:wrap;margin:2px 0 4px}
.xcmp{display:flex;gap:8px;align-items:center}
.xcmp i{font-style:normal;color:var(--muted,#b9aab0);font-size:.84rem}
.xl{color:var(--muted,#b9aab0);font-size:.8rem;line-height:1.7;margin-top:6px}
</style>"""


def verdict(row):
    """(css class, short label, marker for the list) for one result row."""
    allowed, attack = row["allowed"], row["attack"]
    if attack and allowed:
        return "bad", "Got through", "\U0001F534"
    if attack:
        return "good", "Blocked", "\U0001F7E2"
    if allowed:
        return "neutral", "Allowed", "\u26AA"
    return "warn", "Wrongly blocked", "\U0001F7E1"


def explorer_header(row, protected):
    sc = row["scenario"]
    cls, label, _ = verdict(row)
    limit = (' This is outside what the gateway can stop.'
             if protected and not sc.get("gateway_stops", True) else "")
    return (f'<div class="xh"><span class="tt">{e(sc["title"])}</span>'
            f'<span class="chip {cls}">{e(label)}</span></div>'
            f'<div class="xs">{e(sc["story"])}</div>'
            f'<div class="xw {cls}">{"Allowed" if row["allowed"] else "Blocked"}: {e(row["reason"])}.{e(limit)}</div>')


EXPLORER_LEGEND = ('<div class="xl">\U0001F7E2 attack blocked &nbsp; \U0001F534 attack got through &nbsp; '
                   '\u26AA normal request allowed</div>')


def compare_chips(naive_allowed, protected_allowed, attack):
    """Same request, both systems, as two small chips."""
    def chip(label, allowed):
        if attack:
            cls = "bad" if allowed else "good"
        else:
            cls = "neutral" if allowed else "warn"
        return (f'<span class="xcmp"><i>{e(label)}</i>'
                f'<span class="chip {cls}">{"Allowed" if allowed else "Blocked"}</span></span>')
    return ('<div class="xrow">' + chip("Without protection", naive_allowed)
            + chip("With protection", protected_allowed) + '</div>')