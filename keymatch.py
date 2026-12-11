"""Animated 'key match' view: which public key is used to check which signature.

The picture is driven by real cryptography (the same verify() the gateway uses) and the
final banner is driven by the gateway's own trace, so the animation can never disagree
with the actual decision.
"""
import hashlib
import html

from core.credentials import credential_signature_valid
from core.keys import canonical, verify

e = html.escape
STEP = 1.7  # seconds each row takes

CSS = """<style>
.km{margin:6px 0 4px}
.kmnote{background:rgba(251,191,36,.10);border:1px solid rgba(251,191,36,.45);color:#FBBF24;border-radius:14px;
  padding:11px 16px;font-weight:600;margin-bottom:12px}
.kmrow{background:var(--panel,#120A0D);border:1px solid var(--line,#3a1f2b);border-radius:16px;padding:14px 16px;
  margin-bottom:12px;opacity:0;animation:kmin .45s var(--d) both}
.kmq{font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;font-weight:700;color:#fff;font-size:1rem}
.kmw{color:var(--muted,#A99DA2);font-size:.84rem;margin:2px 0 10px}
.kmgrid{display:grid;grid-template-columns:1fr 90px 1fr 118px;gap:10px;align-items:center}
.kmt{border:1px solid var(--line,#3a1f2b);border-radius:12px;padding:9px 12px;background:rgba(255,255,255,.02);min-width:0}
.kmt span{display:block;font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:var(--neon,#E04B63);font-weight:700}
.kmt code{display:block;color:#F3B7C0;background:transparent;font-size:.8rem;margin:2px 0;white-space:nowrap}
.kmt small{color:var(--muted,#A99DA2);font-size:.76rem;line-height:1.3;display:block}
.kmt.key{border-color:#64748B}
.kmt.key.ok{animation:kmok .6s calc(var(--d) + .95s) both}
.kmt.key.no{animation:kmno .7s calc(var(--d) + .95s) both}
.kmtrack{position:relative;height:6px;border-radius:3px;background:rgba(255,255,255,.10)}
.kmtrack i{position:absolute;top:-6px;left:0;width:18px;height:18px;border-radius:50%;background:var(--neon,#E04B63);
  box-shadow:0 0 14px var(--neon,#E04B63);opacity:0}
.kmtrack.ok i{animation:kmgo .9s calc(var(--d) + .45s) both}
.kmtrack.no i{animation:kmbounce 1.1s calc(var(--d) + .45s) both}
.kmres{font-weight:800;border-radius:10px;padding:8px 6px;text-align:center;font-size:.88rem;opacity:0;
  animation:kmin .4s calc(var(--d) + 1.25s) both}
.kmres.ok{color:#34D399;background:rgba(52,211,153,.12);border:1px solid #34D399}
.kmres.no{color:#FB7185;background:rgba(251,113,133,.12);border:1px solid #FB7185}
.kmres.skip{color:var(--muted,#A99DA2);border:1px dashed #64748B;animation:none;opacity:1}
.kmpairs{display:flex;flex-direction:column;gap:8px}
.kmpair{display:grid;grid-template-columns:1fr 38px 1fr;gap:10px;align-items:center}
.kmeq{text-align:center;font-weight:800;font-size:1.2rem;opacity:0;animation:kmin .4s calc(var(--d) + .7s) both}
.kmeq.ok{color:#34D399}.kmeq.no{color:#FB7185}.kmeq.skip{color:#64748B;opacity:1;animation:none}
.kmfin{border-radius:14px;padding:14px 18px;font-weight:700;color:#04121A;opacity:0;animation:kmin .5s var(--d) both}
.kmfin.ok{background:#34D399;box-shadow:0 0 24px rgba(52,211,153,.35)}
.kmfin.no{background:#FB7185;box-shadow:0 0 24px rgba(251,113,133,.35)}
.kmfin.warn{background:#FBBF24;box-shadow:0 0 24px rgba(251,191,36,.3)}
.kmfin small{display:block;font-weight:500;margin-top:4px;opacity:.85}
.kmintro{background:rgba(224,75,99,.07);border:1px solid var(--line,#3a1f2b);border-radius:14px;padding:12px 16px;margin-bottom:12px;color:var(--muted,#A99DA2);font-size:.9rem;line-height:1.55}
.kmintro b{color:#fff}
.kmtest{margin-top:10px;color:var(--muted,#A99DA2);font-size:.82rem}
.kmtest b{color:#fff}
.kmdemo{border-radius:14px;padding:13px 16px;margin-top:8px;font-weight:600}
.kmdemo.ok{background:rgba(52,211,153,.12);border:1px solid #34D399;color:#34D399}
.kmdemo.no{background:rgba(251,113,133,.12);border:1px solid #FB7185;color:#FB7185}
.kmdemo small{display:block;font-weight:400;color:var(--muted,#A99DA2);margin-top:4px;font-size:.84rem}
.kx{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:10px}
.kxc{background:var(--panel,#120A0D);border:1px solid var(--line,#3a1f2b);border-radius:16px;padding:14px 16px;opacity:0;animation:kmin .5s var(--d) both}
.kxh{font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;font-weight:700;color:#fff;font-size:1.02rem;display:flex;gap:9px;align-items:center}
.kxh i{font-style:normal;width:24px;height:24px;border-radius:50%;background:var(--neon,#E04B63);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:.8rem}
.kxs{color:var(--muted,#A99DA2);font-size:.82rem;margin:3px 0 12px}
.kxs b{color:#E04B63}.kxs b.pub{color:#60A5FA}
.kxflow{display:flex;align-items:center;justify-content:center;gap:8px;flex-wrap:wrap}
.kxit{display:flex;flex-direction:column;align-items:center;gap:5px;opacity:0;animation:kmin .45s var(--d) both}
.kxit span{font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;font-weight:700;color:var(--muted,#A99DA2);text-align:center}
.kxit span.sec{color:#E04B63}.kxit span.pub{color:#60A5FA}
.kxit code{font-size:.72rem;color:#F3B7C0;background:transparent}
.kxop{color:#64748B;font-size:1.3rem;font-weight:800;opacity:0;animation:kmin .4s var(--d) both}
.kxkey{animation:kxslide .7s var(--d) both}
.kxseal{animation:kxpop .6s var(--d) both}
.kxlock .lb{fill:#60A5FA}.kxlock .ls{stroke:#60A5FA}
.kxlock.ok .lb{animation:kxfillok .5s var(--d2) both}.kxlock.ok .ls{animation:kxstrokeok .5s var(--d2) both}
.kxlock.no .lb{animation:kxfillno .5s var(--d2) both}.kxlock.no .ls{animation:kxstrokeno .5s var(--d2) both}
.kxlock.ok .shk{animation:kxopen .6s var(--d2) both;transform-box:fill-box;transform-origin:right bottom}
.kxlock.no{animation:kmin .45s var(--d) both,kxshake .6s var(--d2) both}
.kxpill{margin-top:12px;text-align:center;font-weight:800;border-radius:10px;padding:8px 10px;font-size:.9rem;opacity:0;animation:kmin .4s var(--d3) both}
.kxpill.ok{color:#34D399;background:rgba(52,211,153,.12);border:1px solid #34D399}
.kxpill.no{color:#FB7185;background:rgba(251,113,133,.12);border:1px solid #FB7185}
.kxtip{color:var(--muted,#A99DA2);font-size:.84rem;text-align:center;margin:2px 0 12px}
.kxtip b{color:#fff}
@keyframes kxslide{0%{opacity:0;transform:translateX(34px) rotate(8deg)}60%{opacity:1;transform:translateX(-4px)}100%{opacity:1;transform:none}}
@keyframes kxpop{0%{opacity:0;transform:scale(.2)}65%{opacity:1;transform:scale(1.25)}100%{opacity:1;transform:scale(1)}}
@keyframes kxopen{0%{transform:none}100%{transform:translateY(-9px) rotate(-28deg)}}
@keyframes kxfillok{to{fill:#34D399}}@keyframes kxstrokeok{to{stroke:#34D399}}
@keyframes kxfillno{to{fill:#FB7185}}@keyframes kxstrokeno{to{stroke:#FB7185}}
@keyframes kxshake{0%,100%{transform:none}20%{transform:translateX(-7px)}40%{transform:translateX(7px)}60%{transform:translateX(-4px)}80%{transform:translateX(3px)}}
@media(max-width:820px){.kx{grid-template-columns:1fr}}
@keyframes kmin{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@keyframes kmgo{0%{opacity:1;left:0}100%{opacity:1;left:calc(100% - 18px)}}
@keyframes kmbounce{0%{opacity:1;left:0}45%{opacity:1;left:calc(100% - 18px)}60%{opacity:1;left:calc(100% - 26px)}
  100%{opacity:1;left:0;background:#FB7185;box-shadow:0 0 14px #FB7185}}
@keyframes kmok{0%{border-color:#64748B}100%{border-color:#34D399;box-shadow:0 0 18px rgba(52,211,153,.45)}}
@keyframes kmno{0%{border-color:#64748B}15%{transform:translateX(-6px)}30%{transform:translateX(6px)}45%{transform:translateX(-4px)}
  60%{transform:translateX(3px)}100%{border-color:#FB7185;box-shadow:0 0 18px rgba(251,113,133,.45);transform:none}}
@media(max-width:820px){.kmgrid{grid-template-columns:1fr}.kmtrack{height:18px;background:none}.kmtrack i{display:none}.kmpair{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.km *{animation:none!important;opacity:1!important;transform:none!important}.kmtrack i{display:none}}
</style>"""



INTRO = (
    '<div class="kmintro"><b>Why the two codes never look alike, and why that is correct.</b><br>'
    'A public key works like a <b>lock</b>. A signature works like a <b>stamp</b> that only one private key can make. '
    'A lock and a stamp do not look similar either; what matters is whether the lock accepts the stamp. '
    'So the gateway does not compare the two codes letter by letter. It runs a mathematical test: '
    '<b>public key + the message + the signature</b>. The answer is only ever <b>verified</b> or <b>not verified</b>. '
    'Even a one-letter change anywhere makes it fail. Open &ldquo;Try to break it&rdquo; at the bottom to see that happen.</div>')


def _svg_doc(action, param):
    a, p = e(str(action)[:16]), e(str(param)[:17])
    return ('<svg viewBox="0 0 120 150" width="84" aria-hidden="true"><rect x="6" y="4" width="108" height="142" rx="10" fill="#1b1217" stroke="#5b2b3a" stroke-width="2"/>'
            '<rect x="20" y="18" width="44" height="7" rx="3" fill="#6b5560"/>'
            f'<text x="18" y="52" font-size="10" fill="#F3B7C0" font-family="monospace">{a}</text>'
            f'<text x="18" y="70" font-size="10" fill="#fff" font-family="monospace">{p}</text>'
            '<rect x="18" y="88" width="84" height="5" rx="2" fill="#3a2a31"/><rect x="18" y="102" width="70" height="5" rx="2" fill="#3a2a31"/>'
            '<rect x="18" y="116" width="76" height="5" rx="2" fill="#3a2a31"/></svg>')


SVG_KEY = ('<svg viewBox="0 0 120 50" width="96" aria-hidden="true"><circle cx="22" cy="25" r="16" fill="none" stroke="#E04B63" stroke-width="7"/>'
           '<circle cx="22" cy="25" r="4" fill="#E04B63"/><rect x="36" y="22" width="72" height="7" rx="3" fill="#E04B63"/>'
           '<rect x="82" y="29" width="7" height="12" rx="2" fill="#E04B63"/><rect x="97" y="29" width="7" height="9" rx="2" fill="#E04B63"/></svg>')
SVG_SEAL = ('<svg viewBox="0 0 80 80" width="64" aria-hidden="true"><circle cx="40" cy="40" r="35" fill="rgba(224,75,99,.14)" stroke="#E04B63" stroke-width="3" stroke-dasharray="5 3"/>'
            '<circle cx="40" cy="40" r="24" fill="#E04B63"/><text x="40" y="45" text-anchor="middle" font-size="14" font-weight="800" fill="#fff" font-family="sans-serif">SIG</text></svg>')
SVG_LOCK = ('<svg viewBox="0 0 80 92" width="62" aria-hidden="true"><path class="shk ls" d="M24 42 V30 a16 16 0 0 1 32 0 V42" fill="none" stroke-width="8" stroke-linecap="round"/>'
            '<rect class="lb" x="10" y="40" width="60" height="46" rx="9"/><circle cx="40" cy="60" r="6" fill="#0B1220"/><rect x="37" y="62" width="6" height="12" rx="2" fill="#0B1220"/></svg>')


def explainer(req, ok):
    """Picture of the idea: private key stamps the request, public key lock accepts or rejects it."""
    params = req.get("params") or {}
    first = next(iter(params.items()), None)
    param = f"{first[0]}: {first[1]}" if first else ""
    doc = _svg_doc(req.get("action", ""), param)
    sig = short(req.get("signature", ""), 6, 4)
    pub = short(req["credential"]["body"]["public_key"], 6, 4)
    c = "ok" if ok else "no"
    pill = ("\u2713 VERIFIED: the lock opens" if ok else "\u2715 NOT VERIFIED: the lock stays shut")
    item = lambda d, cls, inner, label, extra="": (f'<div class="kxit {cls}" style="--d:{d}">{inner}<span class="{extra}">{label}</span></div>')
    op = lambda d, t: f'<div class="kxop" style="--d:{d}">{t}</div>'
    c1 = ('<div class="kxc" style="--d:0s"><div class="kxh"><i>1</i>The agent signs</div>'
          '<div class="kxs"><b>Private key</b>: secret, never leaves the agent</div><div class="kxflow">'
          + item("0.3s", "", doc, "Request")
          + op("0.6s", "+")
          + f'<div class="kxit kxkey" style="--d:0.8s">{SVG_KEY}<span class="sec">Private key</span></div>'
          + op("1.6s", "\u2192")
          + f'<div class="kxit kxseal" style="--d:1.8s">{SVG_SEAL}<span>Signature</span><code>{e(sig)}</code></div>'
          + '</div></div>')
    c2 = ('<div class="kxc" style="--d:2.6s"><div class="kxh"><i>2</i>The gateway checks</div>'
          '<div class="kxs"><b class="pub">Public key</b>: shared with everyone, like a lock anyone can see</div><div class="kxflow">'
          + item("3s", "", doc, "Request") + op("3.1s", "+")
          + item("3.2s", "", SVG_SEAL, "Signature") + op("3.4s", "\u2192")
          + f'<div class="kxit kxlock {c}" style="--d:3.6s;--d2:4.4s">{SVG_LOCK}<span class="pub">Public key</span><code>{e(pub)}</code></div>'
          + '</div>'
          + f'<div class="kxpill {c}" style="--d3:5s">{pill}</div></div>')
    tip = ('<div class="kxtip">Only the <b>matching</b> private key can make a stamp that this lock accepts. '
           'Change anything and the lock stays shut. Try it in <b>&ldquo;Try to break it&rdquo;</b> at the bottom.</div>')
    return f'<div class="kx">{c1}{c2}</div>{tip}'


def short(h, a=8, b=4):
    h = str(h)
    return h if len(h) <= a + b + 1 else f"{h[:a]}\u2026{h[-b:]}"


def facts(req, issuer_pub):
    """Run the real signature checks, independently of the early-stop trace."""
    try:
        cred, body = req["credential"], req["credential"]["body"]
        signed = {k: req.get(k) for k in ("agent_id", "credential_id", "action", "params",
                                          "nonce", "ts", "aud", "cred_hash")}
        pass_ok = credential_signature_valid(cred, issuer_pub)
        req_ok = (verify(body["public_key"], signed, req["signature"], "T-req-v1")
                  and req["cred_hash"] == hashlib.sha256(canonical(body)).hexdigest())
        name_ok = body["agent_id"] == req["agent_id"]
        id_ok = body["credential_id"] == req["credential_id"]
        return {"pass_ok": bool(pass_ok), "req_ok": bool(req_ok), "name_ok": name_ok, "id_ok": id_ok,
                "issuer_sig": cred["issuer_sig"], "agent_pub": body["public_key"],
                "agent_name": req["agent_id"], "owner_name": body["agent_id"],
                "req_pass_id": req["credential_id"], "pass_id": body["credential_id"]}
    except Exception:
        return None


def _cls(ok, protected):
    return "skip" if not protected else ("ok" if ok else "no")


def _row(i, question, why, sig_label, sig_val, sig_note, key_label, key_val, key_note, ok, protected, test=""):
    d = f"{i * STEP:.2f}s"
    c = _cls(ok, protected)
    res = {"ok": "\u2713 Key fits", "no": "\u2715 Does not fit", "skip": "Not checked"}[c]
    keybox_cls = "" if c == "skip" else c
    return (f'<div class="kmrow" style="--d:{d}"><div class="kmq">{e(question)}</div><div class="kmw">{e(why)}</div>'
            f'<div class="kmgrid">'
            f'<div class="kmt"><span>{e(sig_label)}</span><code>{e(short(sig_val))}</code><small>{e(sig_note)}</small></div>'
            f'<div class="kmtrack {keybox_cls}"><i></i></div>'
            f'<div class="kmt key {keybox_cls}"><span>{e(key_label)}</span><code>{e(short(key_val))}</code><small>{e(key_note)}</small></div>'
            f'<div class="kmres {c}">{res}</div></div>'
            f'<div class="kmtest"><b>The test:</b> {e(test)}</div></div>')


def _pair(label_l, val_l, label_r, val_r, ok, protected, d):
    c = _cls(ok, protected)
    mark = {"ok": "=", "no": "\u2260", "skip": "?"}[c]
    return (f'<div class="kmpair" style="--d:{d}">'
            f'<div class="kmt"><span>{e(label_l)}</span><code>{e(short(val_l, 16, 6))}</code></div>'
            f'<div class="kmeq {c}">{mark}</div>'
            f'<div class="kmt"><span>{e(label_r)}</span><code>{e(short(val_r, 16, 6))}</code></div></div>')


def render(req, trace, row, protected, issuer_pub, run=0):
    f = facts(req, issuer_pub)
    if f is None:
        return CSS + '<div class="km"><div class="kmnote">This request is malformed, so there are no keys to compare.</div></div>'

    out = [CSS, f'<div class="km" data-run="{run}">', explainer(req, f["req_ok"])]
    if not protected:
        out.append('<div class="kmnote">Protection is off. No key is used anywhere: the system only checks that the '
                   'agent\'s name is on a list. Turn protection on in the sidebar to watch the keys being matched.</div>')

    out.append(_row(0, "1. Is the pass genuine?",
                    "The issuer signed the pass. The gateway already holds the issuer's public key and tries it on that signature.",
                    "Pass signature", f["issuer_sig"], "From the pass",
                    "Issuer's public key", issuer_pub, "Held by the gateway since setup",
                    f["pass_ok"], protected,
                    "the issuer's public key is given the pass contents and this signature. It answers verified only if the issuer's private key made it."))
    out.append(_row(1, "2. Did this agent send the request?",
                    "The agent signed the request with its private key. The matching public key is written inside the pass.",
                    "Request signature", req["signature"], "From the request",
                    "Agent's public key", f["agent_pub"], "Written inside the pass",
                    f["req_ok"], protected,
                    "the agent's public key is given the request contents and this signature. It answers verified only if the agent's private key made it, and nothing was changed afterwards."))

    d2 = f"{2 * STEP:.2f}s"
    tie_ok = f["name_ok"] and f["id_ok"]
    out.append(f'<div class="kmrow" style="--d:{d2}"><div class="kmq">3. Does the request belong to this pass?</div>'
               '<div class="kmw">What the request says must be the same as what the pass says.</div><div class="kmpairs">'
               + _pair("Request says agent", f["agent_name"], "Pass belongs to", f["owner_name"], f["name_ok"], protected, d2)
               + _pair("Request names pass", f["req_pass_id"], "Pass number", f["pass_id"], f["id_ok"], protected, d2)
               + '</div></div>')

    failed = next((s for s in trace if s["ok"] is False), None)
    allowed = row["allowed"]
    fin_d = f"{3 * STEP + 0.2:.2f}s"
    keys_fit = f["pass_ok"] and f["req_ok"] and tie_ok
    sc = row["scenario"]
    if not protected:
        cls = "warn"
        head = "Allowed. The name matched, so the request goes straight through." if allowed else "Blocked. The name is not on the list."
        sub = "No signature or key was looked at."
    elif allowed:
        cls = "ok"
        head = "Allowed. Every key fits and every other check passed, so the request goes to the real system."
        sub = ("" if sc.get("gateway_stops", True) else
               "The keys are genuine, so the gateway cannot tell this is misuse. This is outside what it can stop.")
    elif keys_fit:
        cls = "no"
        head = "Blocked, even though every key fits."
        sub = f"The gateway knows who this is, but it still refuses: {failed['detail'] if failed else row['reason']}."
    else:
        cls = "no"
        head = "Blocked. A key did not fit, so the gateway does not trust this request."
        sub = f"{failed['detail'] if failed else row['reason']}."
    small = f"<small>{e(sub)}</small>" if sub else ""
    out.append(f'<div class="kmfin {cls}" style="--d:{fin_d}">{e(head)}{small}</div></div>')
    return "".join(out)


TRY = ["Nothing changed (the real request)", "Change one letter of the signature",
       "Change the amount after it was signed", "Check with a different agent's key"]


def try_to_break(req, choice):
    """Run the real request-signature check on a deliberately damaged copy. Returns (ok, headline, detail)."""
    import copy
    from core.keys import KeyPair
    r = copy.deepcopy(req)
    pub = r["credential"]["body"]["public_key"]
    if choice == TRY[1]:
        sig = r["signature"]
        r["signature"] = sig[:-1] + ("0" if sig[-1] != "0" else "1")
        what = "One character of the signature was changed."
    elif choice == TRY[2]:
        k = next((k for k, v in r["params"].items() if isinstance(v, (int, float)) and not isinstance(v, bool)), None)
        if k:
            r["params"][k] = r["params"][k] + 1
            what = f"The {k} in the request was changed by 1 after the agent signed it."
        else:
            r["params"]["tampered"] = 1
            what = "An extra detail was added to the request after the agent signed it."
    elif choice == TRY[3]:
        pub = KeyPair().public_hex
        what = "The signature was tested with a different public key."
    else:
        what = "Nothing was changed."
    signed = {k: r.get(k) for k in ("agent_id", "credential_id", "action", "params", "nonce", "ts", "aud", "cred_hash")}
    ok = verify(pub, signed, r["signature"], "T-req-v1")
    if ok:
        return True, "\u2713 Verified", what + " The signature was made by this agent's private key, so the key accepts it."
    return False, "\u2715 Not verified", what + " The key rejects it, so the gateway would block this request."


def demo_html(req, choice):
    ok, head, detail = try_to_break(req, choice)
    return f'<div class="kmdemo {"ok" if ok else "no"}">{e(head)}<small>{e(detail)}</small></div>'