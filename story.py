"""'Start here' tab: explains the project in plain language before any technical detail."""
import html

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
