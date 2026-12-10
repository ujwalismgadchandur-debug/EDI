"""HTML/CSS for the dashboard — futuristic dark UI."""

import html
import json
import time as _t

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow:wght@400;500;600&family=Barlow+Semi+Condensed:wght@500;600;700&display=swap');

:root{
  --bg:#050505;
  --panel:rgba(22,14,17,.80);
  --panel-solid:#0B1220;
  --line:rgba(224,75,99,.20);
  --neon:#E04B63;
  --mint:#34D399;
  --violet:#9B1C31;
  --amber:#FBBF24;
  --red:#FB7185;
  --text:#F4EEF0;
  --muted:#A99DA2;
}

html,body,.stApp,p,label,li,input,button,textarea{
  font-family:'Barlow','Segoe UI',Arial,sans-serif;
  color:var(--text);
}

.stApp{
  background:
    radial-gradient(900px 500px at 8% -5%, rgba(224,75,99,.13), transparent 60%),
    radial-gradient(800px 500px at 100% 0%, rgba(155,28,49,.12), transparent 55%),
    radial-gradient(700px 500px at 50% 110%, rgba(52,211,153,.10), transparent 60%),
    var(--bg)!important;
}

.block-container{max-width:1220px;padding-top:4.2rem;}
header[data-testid="stHeader"]{background:transparent;}
h1,h2,h3,h4,.disp{
  font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;
  letter-spacing:-.03em;color:var(--text);
}

/* Sidebar */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"]>div{
  background:linear-gradient(180deg,rgba(8,6,7,.99),rgba(30,8,13,.99))!important;
  border-right:1px solid var(--line)!important;
  backdrop-filter:blur(18px);
}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"]{color:#CDBFC4!important;}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"]{color:#8E8084!important;}

section[data-testid="stSidebar"] .stButton button{
  background:rgba(224,75,99,.08);
  color:#F6E3E7;
  border:1px solid rgba(224,75,99,.28);
  border-radius:12px;
  transition:.25s ease;
}
section[data-testid="stSidebar"] .stButton button:hover{
  background:rgba(224,75,99,.16);
  border-color:var(--neon);
  color:#fff;
  box-shadow:0 0 22px rgba(224,75,99,.28);
  transform:translateY(-2px);
}

section[data-testid="stSidebar"] [data-baseweb="select"]>div{
  background:rgba(20,12,15,.92);
  border-color:rgba(224,75,99,.25);
  color:#fff;
  border-radius:12px;
}
section[data-testid="stSidebar"] [data-baseweb="select"] *{color:#F6E3E7;}

/* Global Streamlit controls */
.stButton>button{
  background:linear-gradient(135deg,rgba(224,75,99,.14),rgba(155,28,49,.14));
  color:#FFFFFF;
  border:1px solid rgba(224,75,99,.30);
  border-radius:12px;
  transition:.25s cubic-bezier(.2,.8,.2,1);
}
.stButton>button:hover{
  border-color:var(--neon);
  box-shadow:0 0 24px rgba(224,75,99,.30);
  transform:translateY(-2px);
}
.stButton>button:active{transform:translateY(0) scale(.98);}

div[data-testid="stMetric"]{
  background:var(--panel);
  border:1px solid var(--line);
  border-radius:18px;
  padding:18px;
  backdrop-filter:blur(14px);
  transition:.3s ease;
}
div[data-testid="stMetric"]:hover{
  border-color:rgba(224,75,99,.45);
  box-shadow:0 0 28px rgba(224,75,99,.15);

}

/* Hero */
.hero{
  position:relative;
  overflow:hidden;
  border-radius:24px;
  padding:38px 40px;
  color:#fff;
  display:grid;
  grid-template-columns:1.5fr 1fr;
  gap:28px;
  align-items:end;
  border:1px solid rgba(255,255,255,.10);
  backdrop-filter:blur(18px);
  transition:.45s ease;
}

.hero.off{
  background:linear-gradient(135deg,rgba(127,29,29,.82),rgba(190,18,60,.55));
  box-shadow:0 20px 60px rgba(244,63,94,.18);
}
.hero.on{
  background:linear-gradient(135deg,rgba(4,46,34,.92),rgba(16,185,129,.38));
  box-shadow:0 20px 60px rgba(45,212,191,.18);
}
.hero:before{
  content:"";
  position:absolute;
  inset:-40%;
  background:conic-gradient(from 0deg,transparent,rgba(255,255,255,.10),transparent 30%);
  animation:spin 9s linear infinite;
  opacity:.45;
}
.hero h1{
  color:#fff;font-weight:700;font-size:2.5rem;line-height:1.05;margin:0 0 10px;
  text-shadow:0 0 28px rgba(255,255,255,.22);
}
.hero p{margin:0;opacity:.86;max-width:48ch;line-height:1.55;}
.hero .num{
  font-family:'Barlow Semi Condensed',Arial,sans-serif;
  font-weight:700;font-size:3.8rem;line-height:1;
  animation:pop .6s cubic-bezier(.2,1.4,.4,1);
  text-shadow:0 0 32px rgba(255,255,255,.25);
}
.hero .lbl{opacity:.85;font-size:.95rem;margin-top:8px;}
.hero .sub{
  margin-top:16px;font-size:.92rem;opacity:.9;
  padding:8px 12px;border-radius:10px;
  background:rgba(255,255,255,.10);
  display:inline-block;
}
.hero .shield{
  position:absolute;right:-25px;top:-35px;
  font-size:12rem;opacity:.10;
  filter:drop-shadow(0 0 30px rgba(255,255,255,.25));
}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pop{from{transform:scale(.82);opacity:0}to{transform:none;opacity:1}}

/* Agent cards */
.agents{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0 8px;}
/* Agent cards — subtle hover */
.agent{
  background:var(--panel);
  border:1px solid var(--line);
  border-radius:16px;
  padding:12px 16px;
  font-size:.88rem;
  backdrop-filter:blur(12px);
  transition:border-color .25s ease, box-shadow .25s ease;
}
.agent:hover{
  border-color:rgba(224,75,99,.40);
  box-shadow:0 0 16px rgba(224,75,99,.10);
}
.agent b{
  font-family:'Barlow Semi Condensed',Arial,sans-serif;
  display:block;font-size:.98rem;color:#FFFFFF;
}
.agent span{color:var(--muted);}

/* Request lanes */
/* Request lanes — subtle hover */
.lane{
  display:grid;
  grid-template-columns:minmax(0,1fr) minmax(0,1.35fr);
  gap:18px;
  align-items:center;
  background:var(--panel);
  border:1px solid var(--line);
  border-left:5px solid var(--c);
  border-radius:18px;
  padding:16px 20px;
  margin:12px 0;
  backdrop-filter:blur(14px);
  transition:border-color .25s ease, box-shadow .25s ease;
}
.lane:hover{
  border-color:rgba(224,75,99,.28);
  box-shadow:0 0 18px rgba(224,75,99,.08);
}
.lane .t{
  font-family:'Barlow Semi Condensed',Arial,sans-serif;
  font-weight:700;font-size:1.05rem;color:#FFFFFF;
}
.lane .a{color:var(--muted);font-size:.86rem;margin-top:4px;}
.lane .why{font-size:.85rem;margin-top:8px;color:var(--c);font-weight:600;}

.track{position:relative;height:48px;}
.track:before{
  content:"";position:absolute;left:0;right:0;top:50%;
  border-top:2px dashed rgba(148,163,184,.30);
}
.gate{
  position:absolute;left:58%;top:2px;bottom:2px;width:14px;
  border-radius:8px;background:var(--gc);
  display:flex;align-items:center;justify-content:center;
  box-shadow:0 0 18px var(--gc);
}
.gate.shut{animation:gateflash .55s .9s both;}
.gate.open{opacity:.38;}
.end{
  position:absolute;right:0;top:3px;height:42px;min-width:80px;
  padding:0 12px;border-radius:12px;
  border:1.5px solid rgba(148,163,184,.30);
  background:rgba(20,12,15,.85);
  display:flex;align-items:center;justify-content:center;
  font-size:.78rem;color:var(--muted);
}
.end.hit{
  border-color:var(--red);background:rgba(251,113,133,.14);
  color:var(--red);font-weight:700;
  animation:hit .5s 1.15s both;
}
.end.fine{border-color:var(--mint);color:var(--mint);}
.pill{
  position:absolute;top:10px;left:0;height:30px;
  padding:0 14px;border-radius:16px;
  background:linear-gradient(90deg,var(--c),rgba(255,255,255,.22));
  color:#04121A;font-size:.78rem;font-weight:700;
  display:flex;align-items:center;white-space:nowrap;z-index:2;
  box-shadow:0 0 18px rgba(224,75,99,.20);
}
.pill.go{animation:go 1.2s var(--d,0s) cubic-bezier(.5,0,.3,1) both;}
.pill.stop{animation:stop 1s var(--d,0s) cubic-bezier(.5,0,.3,1) both;}
@keyframes go{from{left:0}to{left:calc(100% - 210px)}}
@keyframes stop{
  0%{left:0}
  70%{left:calc(58% - 100px);opacity:1}
  100%{left:calc(58% - 104px);opacity:.85}
}
@keyframes gateflash{
  0%{transform:scaleY(1)}
  50%{transform:scaleY(1.25);box-shadow:0 0 0 8px rgba(52,211,153,.22)}
  100%{transform:scaleY(1)}
}
@keyframes hit{
  0%{transform:scale(1)}
  40%{transform:scale(1.13)}
  100%{transform:scale(1)}
}

/* tamper-evident, signed, hash-chained ledger chain */
.chain{display:flex;gap:0;overflow-x:auto;padding:12px 2px 20px;}
.chain::-webkit-scrollbar{height:8px;}
.chain::-webkit-scrollbar-thumb{background:rgba(224,75,99,.28);border-radius:8px;}
/* tamper-evident, signed, hash-chained ledger blocks — subtle hover */
.blk{
  flex:0 0 158px;
  background:linear-gradient(145deg,rgba(15,23,42,.92),rgba(9,14,28,.92));
  border:1.5px solid var(--line);
  border-radius:16px;
  padding:12px 14px;
  font-size:.78rem;
  position:relative;
  transition:border-color .25s ease, box-shadow .25s ease;
}
.blk:hover{
  border-color:rgba(224,75,99,.40);
  box-shadow:0 0 16px rgba(224,75,99,.10);
}
.blk.bad:hover{
  border-color:rgba(251,113,133,.45);
  box-shadow:0 0 16px rgba(251,113,133,.10);
}
.blk b{
  font-family:'Barlow Semi Condensed',Arial,sans-serif;
  font-size:.92rem;display:block;margin-bottom:4px;color:#FFFFFF;
}
.blk code{font-size:.72rem;color:var(--muted);}
.blk.bad{border-color:var(--red);background:rgba(251,113,133,.10);}
.blk.bad:hover{border-color:var(--red);box-shadow:0 0 26px rgba(251,113,133,.22);}
.link{flex:0 0 24px;align-self:center;height:2px;background:var(--mint);box-shadow:0 0 10px var(--mint);}
.link.bad{background:var(--red);box-shadow:0 0 10px var(--red);}

/* Brand */
.brand{
  padding:6px 0 18px;
  border-bottom:1px solid var(--line);
  margin-bottom:20px;
}
.brand .mk{
  font-size:1.6rem;
  filter:drop-shadow(0 0 14px rgba(224,75,99,.55));
}
.brand .nm{
  font-family:'Barlow Semi Condensed',Arial,sans-serif;
  font-weight:700;font-size:1.32rem;line-height:1.18;
  letter-spacing:-.02em;color:#fff;margin-top:6px;
}
.brand .tg{
  font-size:.84rem;color:#8CA3B8;margin-top:8px;line-height:1.45;
}


/* Fixes + extras */
[data-testid="stSidebarHeader"],[data-testid="stSidebarCollapseButton"],[data-testid="stSidebarCollapsedControl"]{display:none!important;}
.hero>div{position:relative;z-index:1;}
.pill{color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.45);}
section[data-testid="stSidebar"] [data-baseweb="checkbox"]>div:first-child{background:#334155!important;}
section[data-testid="stSidebar"] label:has(input:checked) [data-baseweb="checkbox"]>div:first-child{background:var(--mint)!important;box-shadow:0 0 14px rgba(52,211,153,.5);}
[data-baseweb="select"]>div{background:rgba(20,12,15,.92);border-color:rgba(224,75,99,.25);border-radius:12px;}
[data-testid="stAlert"]{border-radius:14px;}

/* Inside the gateway */
.strip{display:flex;align-items:stretch;gap:0;flex-wrap:nowrap;margin:8px 0 20px;}
.sn{flex:1 1 0;min-width:0;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 14px;font-size:.82rem;color:var(--muted);backdrop-filter:blur(12px);}
.sn b{display:block;font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;color:#FFFFFF;font-size:.96rem;margin-bottom:3px;}
.sn.gw{border-color:var(--neon);box-shadow:0 0 22px rgba(224,75,99,.22);}
.sn.dim{opacity:.4;}
.ar{flex:0 0 22px;align-self:center;text-align:center;color:var(--neon);}
.pipe{position:relative;margin:8px 0;}
.st{display:grid;grid-template-columns:34px 1fr;gap:12px;padding:0 0 16px;position:relative;opacity:0;animation:stepin .45s var(--d) both;}
.st:not(:last-child):before{content:"";position:absolute;left:16px;top:34px;bottom:-2px;width:2px;background:var(--line);}
.dot{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;color:#04121A;background:#475569;z-index:1;}
.st.ok .dot{background:var(--mint);box-shadow:0 0 16px rgba(52,211,153,.55);}
.st.no .dot{background:var(--red);box-shadow:0 0 16px rgba(251,113,133,.6);animation:pulse 1.2s var(--d) 2;}
.st.skip{opacity:.4!important;}
.st .q{font-weight:600;color:#FFFFFF;padding-top:5px;}
.st.no .q{color:var(--red);}
.st .d{font-size:.84rem;color:var(--muted);margin-top:2px;}
.fin{margin-top:4px;border-radius:14px;padding:13px 18px;font-weight:700;color:#04121A;opacity:0;animation:stepin .5s var(--d) both;}
.fin.ok{background:var(--mint);box-shadow:0 0 24px rgba(52,211,153,.35);}
.fin.warn{background:var(--amber);box-shadow:0 0 24px rgba(251,191,36,.3);}
.fin.no{background:var(--red);box-shadow:0 0 24px rgba(251,113,133,.35);}
.raw{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px 16px;margin-bottom:12px;backdrop-filter:blur(12px);}
.raw b{font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;font-size:.95rem;display:block;margin-bottom:6px;color:#FFFFFF;}
.raw pre{margin:0;white-space:pre-wrap;word-break:break-all;color:#F3B7C0;font-size:.76rem;background:transparent;}
@keyframes stepin{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(251,113,133,.55)}100%{box-shadow:0 0 0 14px rgba(251,113,133,0)}}


/* Attack lab + incidents */
.atk{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px 18px;margin-bottom:14px;backdrop-filter:blur(12px);}
.atk b{font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;color:#FFFFFF;display:block;margin-bottom:6px;}
.atk ol{margin:0;padding-left:20px;color:var(--muted);font-size:.9rem;line-height:1.7;}
.side{border-radius:14px;padding:10px 16px;font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;font-weight:700;margin-bottom:10px;}
.side.off{background:rgba(251,113,133,.14);color:var(--red);border:1px solid rgba(251,113,133,.35);}
.side.on{background:rgba(52,211,153,.12);color:var(--mint);border:1px solid rgba(52,211,153,.35);}
.res{border-radius:14px;padding:13px 18px;font-weight:700;margin-top:6px;}
.res.bad{background:rgba(251,113,133,.16);color:var(--red);border:1px solid var(--red);}
.res.good{background:rgba(52,211,153,.14);color:var(--mint);border:1px solid var(--mint);}
.tally{display:flex;gap:12px;flex-wrap:wrap;margin:6px 0 18px;}
.tally div{flex:1 1 160px;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px 18px;}
.tally b{display:block;font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;font-size:2rem;line-height:1;color:#FFFFFF;}
.tally span{color:var(--muted);font-size:.85rem;}
.inc{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--vc);border-radius:18px;padding:18px 22px;margin:14px 0 6px;backdrop-filter:blur(14px);transition:border-color .25s,box-shadow .25s;}
.inc:hover{border-color:rgba(224,75,99,.3);box-shadow:0 0 18px rgba(224,75,99,.08);}
.inc .top{display:flex;justify-content:space-between;gap:14px;align-items:flex-start;flex-wrap:wrap;}
.inc h4{margin:0;font-size:1.15rem;line-height:1.25;max-width:60ch;}
.inc .meta{color:var(--muted);font-size:.82rem;margin-top:4px;}
.badge{border-radius:20px;padding:5px 14px;font-weight:700;font-size:.82rem;color:#04121A;background:var(--vc);white-space:nowrap;box-shadow:0 0 16px var(--vc);}
.inc p{margin:12px 0 0;line-height:1.6;color:#DDD0D5;max-width:90ch;}
.inc .gw{margin-top:12px;border-radius:12px;padding:11px 15px;background:rgba(224,75,99,.07);border:1px solid rgba(224,75,99,.2);font-size:.9rem;line-height:1.55;}
.inc .gw i{color:var(--muted);font-style:normal;display:block;margin-top:5px;font-size:.84rem;}
.inc a{color:var(--neon);text-decoration:none;}
.incident-tag{display:inline-block;border:1px solid var(--line);border-radius:12px;padding:2px 10px;font-size:.78rem;color:var(--muted);margin-right:6px;}

/* ---- Crimson / black rebrand ---- */
.stApp{background:
  radial-gradient(900px 520px at 0% 105%, rgba(155,28,49,.28), transparent 60%),
  radial-gradient(800px 500px at 100% -10%, rgba(155,28,49,.24), transparent 55%), #050505!important;}
h1,h2,h3,.disp,.hero h1,.hero .num,.tally b{font-family:'Bebas Neue','Oswald',Impact,sans-serif!important;font-weight:400!important;letter-spacing:.035em!important;}
h3{font-size:2.1rem!important;margin-top:.8rem;}
.hero h1{font-size:3.2rem;}
.hero .num{font-size:4.6rem;}
.inc h4{font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif!important;letter-spacing:0!important;font-size:1.3rem!important;font-weight:700!important;}
[data-baseweb="tab-highlight"]{background:#E04B63!important;}
[data-baseweb="tab-list"] button[aria-selected="true"]{color:#fff!important;}
.brand .nm{font-family:'Bebas Neue','Oswald',Impact,sans-serif!important;font-weight:400!important;letter-spacing:.04em;font-size:1.7rem;line-height:1.05;}

[data-testid="stImage"] img{border-radius:22px;border:1px solid rgba(224,75,99,.18);}
@media(max-width:820px){
  .hero{grid-template-columns:1fr;padding:28px}
  .lane{grid-template-columns:1fr}
}
@media(prefers-reduced-motion:reduce){
  *{animation:none!important;transition:none!important}
}
</style>
"""


def inr(n):
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


e = html.escape


def hero(protected, spec, res):
    cls = "on" if protected else "off"
    n_att = sum(1 for r in res["rows"] if r["attack"])

    if protected:
        any_allowed_attack = any(r["attack"] and r["allowed"] for r in res["rows"])
        n_stopped = sum(1 for r in res["rows"] if r["attack"] and not r["allowed"])
        head = "Some attacks got through." if any_allowed_attack else "Every stoppable attack was stopped."
        body = ("Some harmful actions stayed within a valid pass or used a stolen key. Those are outside what this gateway can stop."
                if any_allowed_attack else "Requests were checked against signed credentials, scope, and limits. Legitimate work still passed through.")
        num = res["lost"]
        lbl = f"Illustrative assumed {e(spec['unit_label'])} impact across {n_att} scenarios"
        sub = f"Illustrative assumed impact blocked: {e(spec['unit_symbol'])}{inr(res['saved'])} {e(spec['unit_label'])}."
    else:
        head = "The agents were fooled."
        body = "The system checks only the agent’s name. Anyone using that identity gets access, regardless of what they request."
        num = res["lost"]
        lbl = f"Illustrative assumed {e(spec['unit_label'])} impact across {n_att} scenarios"
        sub = "Enable protection in the sidebar to watch the same attacks fail."

    unit = e(spec["unit_symbol"])
    return (
        f'<div class="hero {cls}"><div class="shield">🛡</div>'
        f'<div><h1>{head}</h1><p>{body}</p><div class="sub">{sub}</div></div>'
        f'<div><div class="num">{unit}{inr(num)}</div><div class="lbl">{lbl}</div></div></div>'
    )


def agents(spec):
    return '<div class="agents">' + "".join(
        f'<div class="agent"><b>{e(a)}</b><span>{e(d["role"])}</span></div>'
        for a, d in spec["agents"].items()
    ) + "</div>"


def lanes(res, protected):
    out = []
    for i, r in enumerate(res["rows"]):
        sc = r["scenario"]
        allowed, attack = r["allowed"], r["attack"]

        if allowed and attack:
            c, end, cls = "#FB7185", "DAMAGE", "hit"
        elif allowed:
            c, end, cls = "#D5DBE3", "done ✓", "fine"
        else:
            c, end, cls = "#34D399", "untouched", ""

        gate = (
            '<div class="gate shut" style="--gc:#34D399"></div>'
            if protected
            else '<div class="gate open" style="--gc:#64748B"></div>'
        )
        motion = "go" if allowed else "stop"

        label = {
            "legit": "request",
            "spoof": "fake identity",
            "forged": "forged pass",
            "overreach": "overreach",
            "expired": "expired pass",
            "revoked": "revoked pass",
            "replay": "replayed",
            "inscope": "within valid scope",
            "stolen_key": "stolen key",
        }[sc["kind"]]
        limitation = ('<div class="why">Outside what this gateway can stop.</div>'
                      if protected and not sc.get("gateway_stops", True) else "")

        out.append(
            f'<div class="lane" style="--c:{c}">'
            f'<div><div class="t">{e(sc["title"])}</div>'
            f'<div class="a">{e(sc["story"])}</div>'
            f'<div class="why">{"Allowed" if allowed else "Blocked"}: {e(r["reason"])}</div>{limitation}</div>'
            f'<div class="track">{gate}<div class="end {cls}">{end}</div>'
            f'<div class="pill {motion}" style="--d:{i * 0.075:.3f}s">{label}</div></div></div>'
        )
    return "".join(out)


def chain(led, bad):
    parts = []
    for b in led.blocks:
        isbad = bad is not None and b["index"] >= bad
        d = b["data"]
        name = d.get("agent", "genesis")
        act = d.get("action", "start")
        event = d.get("event", "")
        mark = "" if d.get("allowed") is None else ("✓ " if d["allowed"] else "✕ ")
        parts.append(
            f'<div class="blk {"bad" if isbad else ""}">'
            f'<b>#{b["index"]} {e(str(name))} &middot; {e(str(event))}</b><br>{mark}{e(str(act))}<br>'
            f'<code>{b["hash"][:10]}…</code></div>'
        )
        parts.append(f'<div class="link {"bad" if isbad else ""}"></div>')
    return '<div class="chain">' + "".join(parts[:-1]) + "</div>"


BRAND = (
    '<div class="brand"><div class="mk">🔐</div>'
    '<div class="nm">Trusted Identity Verification for Autonomous AI Agents · Tamper-evident signed ledger</div>'
    '<div class="tg">Verifies who an AI agent is and what it is authorised to do before it acts.</div></div>'
)


def strip(protected):
    d = "" if protected else "dim"
    node = lambda t, s, c="": f'<div class="sn {c}"><b>{t}</b>{s}</div>'
    ar = '<div class="ar">→</div>'
    return ('<div class="strip">' + node("Issuer", "Signs each agent's pass: what it may do and how much", d)
            + ar + node("Agent", "Holds a private key and signs every request it sends")
            + ar + node("Gateway", "Runs the checks on every request", "gw")
            + ar + node("Real system", "Runs only what the gateway lets through")
            + ar + node("Ledger", "Records every decision in a hash chain", d) + '</div>')


def pipeline(trace, protected):
    out, rejected = ['<div class="pipe">'], False
    for i, s in enumerate(trace):
        cls = "skip" if s["ok"] is None else ("ok" if s["ok"] else "no")
        mark = "–" if s["ok"] is None else ("✓" if s["ok"] else "✕")
        if s["ok"] is False:
            rejected = True
        out.append(f'<div class="st {cls}" style="--d:{i * 0.15:.2f}s"><div class="dot">{mark}</div>'
                   f'<div><div class="q">{e(s["q"])}</div><div class="d">{e(s["detail"])}</div></div></div>')
    d = len(trace) * 0.15
    if rejected:
        out.append(f'<div class="fin no" style="--d:{d:.1f}s">Rejected. The real system never sees this request.</div>')
    elif not protected:
        out.append(f'<div class="fin warn" style="--d:{d:.1f}s">Name matched, so the request goes straight through. Nothing else is checked.</div>')
    else:
        out.append(f'<div class="fin ok" style="--d:{d:.1f}s">Allowed. The request is passed to the real system.</div>')
    return "".join(out) + "</div>"


def _limit(k, v, unit):
    kind, _, param = k.partition("_")
    v = f"{unit}{inr(v)}" if isinstance(v, (int, float)) and unit else v
    return {"max": f"{param} up to {v}", "min": f"{param} at least {v}"}.get(kind, f"{k} = {v}")


def _row(label, value, hint):
    return (f'<div class="kv"><div class="k">{e(label)}</div><div class="v">{value}</div>'
            f'<div class="h">{e(hint)}</div></div>')


def raw(req, unit=""):
    unit = "\u20b9" if str(unit).startswith("\u20b9") else ""
    cred = req["credential"]["body"]
    left = round((cred["expires_at"] - _t.time()) / 60)
    life = f"{left} more minutes" if left > 0 else "already expired"
    params = ", ".join(f"{k}: {unit + inr(v) if isinstance(v, (int, float)) and unit and k == 'amount' else v}"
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
             + _row("Valid for", e(life), "Passes expire. An old pass stops working.")
             + _row("Issuer's signature", f"<code>{e(req['credential']['issuer_sig'][:20])}...</code>", "Proves the trusted issuer made this pass. A pass made by anyone else fails."))
    j = lambda o: e(json.dumps(o, indent=1, ensure_ascii=False, default=str))
    full = {"request": {k: v for k, v in req.items() if k != "credential"}, "pass": req["credential"]}
    return (RAW_CSS
            + '<div class="raw"><b>1. What the agent sent</b><div class="sub">Every request carries these five things.</div>' + sent + '</div>'
            + '<div class="raw"><b>2. The pass it showed</b><div class="sub">Issued earlier by the trusted authority. The gateway compares the request against it.</div>' + shown + '</div>'
            + f'<details class="raw"><summary>Show the raw data (for the technical reviewer)</summary><pre>{j(full)}</pre></details>')


RAW_CSS = """<style>
.raw .sub{color:var(--muted,#b9aab0);font-size:.84rem;margin:-2px 0 10px;font-weight:400}
.kv{padding:8px 0;border-top:1px solid var(--line,#3a1f2b)}
.kv .k{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--neon,#E04B63);font-weight:700}
.kv .v{color:#fff;font-size:.95rem;margin:2px 0}.kv .v code{color:#F3B7C0;background:transparent;font-size:.88rem}
.kv .h{color:var(--muted,#b9aab0);font-size:.82rem;line-height:1.4}
details.raw summary{cursor:pointer;color:var(--muted,#b9aab0);font-size:.86rem}
</style>"""


ATTACK_STEPS = {
    "spoof": ["Learns the agent's name and gets a copy of its pass", "Does not have the agent's private key",
              "Signs the request with their own key instead", "Sends it, claiming to be the agent"],
    "forged": ["Makes up their own pass with every permission", "Signs it with their own issuer key",
               "Sends it under the agent's name"],
    "overreach": ["Takes control of a real agent, for example with a hidden instruction in a document",
                  "Uses the agent's genuine pass and key", "Asks for something the pass does not allow"],
    "expired": ["Finds an old pass that has run out", "Uses it with the agent's real key"],
    "revoked": ["Uses a pass that was cancelled after a compromise", "Hopes the system never checks the cancel list"],
    "replay": ["Captures a real, correctly signed request", "Sends the exact same message again later"],
    "inscope": ["Uses a genuine agent and valid pass", "Keeps the request inside every signed limit", "Misuses an action the pass permits"],
    "stolen_key": ["Steals the agent's private key", "Signs an otherwise valid request", "Acts as the genuine agent until the key is revoked"],
}
KIND_NAME = {"spoof": "Impersonation", "forged": "Forged pass", "overreach": "Overreach / injected instruction",
             "expired": "Expired pass", "revoked": "Revoked pass", "replay": "Replay",
             "inscope": "Misuse within scope", "stolen_key": "Stolen private key"}


def attack_steps(kind):
    li = "".join(f"<li>{e(s)}</li>" for s in ATTACK_STEPS[kind])
    return f'<div class="atk"><b>What the attacker does</b><ol>{li}</ol></div>'


def side(title, on):
    return f'<div class="side {"on" if on else "off"}">{e(title)}</div>'


def outcome(allowed, attack):
    if allowed and attack:
        return '<div class="res bad">The attack worked. The real system carried it out.</div>'
    if not allowed:
        return '<div class="res good">Stopped. Nothing reached the real system.</div>'
    return '<div class="res good">Normal request went through.</div>'


VERDICT = {"Yes": ("#34D399", "Would be blocked"), "Partly": ("#FBBF24", "Damage limited"), "No": ("#FB7185", "Not covered")}


def tally(incidents):
    n = len(incidents)
    y = sum(1 for i in incidents if i["verdict"] == "Yes")
    p = sum(1 for i in incidents if i["verdict"] == "Partly")
    return ('<div class="tally">'
            f'<div><b>{n}</b><span>real incidents, each linked to its source</span></div>'
            f'<div><b style="color:#34D399">{y}</b><span>our gateway would have blocked</span></div>'
            f'<div><b style="color:#FBBF24">{p}</b><span>it would only limit the damage</span></div>'
            '</div>')


def incident_card(inc):
    c, label = VERDICT[inc["verdict"]]
    return (f'<div class="inc" style="--vc:{c}"><div class="top"><div><h4>{e(inc["title"])}</h4>'
            f'<div class="meta">{e(inc["date"])} · {e(inc["where"])}</div></div>'
            f'<div class="badge">{label}</div></div>'
            f'<p>{e(inc["what"])}</p>'
            f'<div style="margin-top:10px"><span class="incident-tag">{e(inc["kind"])}</span>'
            f'<a href="{e(inc["url"])}" target="_blank" rel="noopener">Source: {e(inc["source"])}</a></div>'
            f'<div class="gw"><b style="color:#FFFFFF">With our gateway:</b> {e(inc["why"])}'
            f'<i>Limit: {e(inc["limit"])}</i></div></div>')



_TB_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Poppins:wght@400;500&display=swap');
.tb{position:relative;overflow:hidden;border-radius:22px;background:#000;border:1px solid rgba(224,75,99,.18);padding:30px 34px;margin:4px 0 20px;
  display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.3fr);gap:26px;align-items:center;min-height:190px;}
.tb:before{content:"";position:absolute;inset:0;background:radial-gradient(520px 260px at 100% 0%,rgba(155,28,49,.45),transparent 70%),radial-gradient(380px 200px at 0% 100%,rgba(155,28,49,.25),transparent 70%);}
.tb:after{content:"";position:absolute;right:-110px;top:-150px;width:320px;height:320px;border-radius:50%;border:40px solid rgba(122,27,43,.55);}
.tb.grid:before{background:radial-gradient(520px 260px at 100% 0%,rgba(155,28,49,.45),transparent 70%),
  repeating-linear-gradient(0deg,rgba(224,75,99,.07) 0 1px,transparent 1px 26px),repeating-linear-gradient(90deg,rgba(224,75,99,.07) 0 1px,transparent 1px 26px);}
.tb>div{position:relative;z-index:1;}
.tb h2{margin:0;color:#fff;font-family:'Anton','Bebas Neue',Impact,sans-serif!important;font-weight:400!important;letter-spacing:.03em!important;font-size:clamp(2rem,4.2vw,3.3rem)!important;line-height:1;text-transform:uppercase;}
.tb p{margin:14px 0 0;color:#CDBFC4;max-width:46ch;line-height:1.6;font-size:.92rem;font-family:'Poppins','Barlow',sans-serif;font-weight:400;}
.tb .kick{font-family:'Poppins','Barlow',sans-serif;font-weight:400;letter-spacing:.38em;font-size:.72rem;color:#fff;margin-bottom:12px;}
/* attack path */
.ap{position:relative;height:96px;}
.ap .nd{position:absolute;top:50%;transform:translateY(-50%);border-radius:14px;padding:10px 14px;font-family:'Poppins','Barlow',sans-serif;font-weight:500;letter-spacing:.16em;font-size:.68rem;color:#fff;background:rgba(22,14,17,.9);border:1px solid rgba(224,75,99,.4);text-align:center;line-height:1.2;}
.ap .a{left:0;} .ap .s{right:0;border-color:rgba(255,255,255,.18);color:#A99DA2;}
.ap .ln{position:absolute;left:78px;right:84px;top:50%;border-top:2px dashed rgba(224,75,99,.35);}
.ap .gt{position:absolute;left:62%;top:6px;bottom:6px;width:14px;border-radius:7px;background:#34D399;box-shadow:0 0 18px #34D399;animation:gtf 3.6s ease-in-out infinite;}
.ap .pk{position:absolute;top:50%;left:84px;width:22px;height:22px;margin-top:-11px;border-radius:50%;background:#FF4D5E;box-shadow:0 0 16px 4px rgba(255,77,94,.7);animation:pkt 3.6s cubic-bezier(.5,0,.3,1) infinite;}
.ap .x{position:absolute;left:62%;top:50%;margin:-26px 0 0 -9px;font-weight:700;font-size:1.5rem;color:#FF4D5E;opacity:0;animation:xx 3.6s ease-out infinite;}
@keyframes pkt{0%{left:84px;opacity:1;transform:scale(1)}48%{left:calc(62% - 30px);opacity:1;transform:scale(1)}58%{left:calc(62% - 36px);transform:scale(1.5);opacity:.9}72%{left:calc(62% - 36px);transform:scale(.2);opacity:0}100%{left:84px;opacity:0}}
@keyframes gtf{0%,46%{transform:scaleY(1)}54%{transform:scaleY(1.22);box-shadow:0 0 0 9px rgba(52,211,153,.22),0 0 18px #34D399}66%,100%{transform:scaleY(1)}}
@keyframes xx{0%,50%{opacity:0;transform:translateY(0)}58%{opacity:1}80%{opacity:0;transform:translateY(-12px)}100%{opacity:0}}
/* timeline */
.tl{position:relative;display:flex;justify-content:space-between;padding:6px 6px 0;}
.tl:before{content:"";position:absolute;left:10px;right:10px;top:15px;height:2px;background:linear-gradient(90deg,rgba(224,75,99,.15),rgba(224,75,99,.7),rgba(224,75,99,.15));background-size:200%% 100%%;}
.tl .pt{position:relative;flex:1 1 0;text-align:center;min-width:0;}
.tl .dt{width:18px;height:18px;border-radius:50%%;margin:6px auto 0;background:var(--c);box-shadow:0 0 14px var(--c);animation:tpulse 3.6s ease-in-out infinite;animation-delay:var(--d);}
.tl b{display:block;white-space:nowrap;margin-top:10px;font-family:'Poppins','Barlow',sans-serif;font-weight:500;letter-spacing:.04em;color:#fff;font-size:.82rem;}
.tl span{display:block;color:#A99DA2;font-size:.74rem;margin-top:1px;}
@keyframes tpulse{0%%,100%%{transform:scale(1);box-shadow:0 0 12px var(--c)}12%%{transform:scale(1.5);box-shadow:0 0 0 7px rgba(255,255,255,.08),0 0 22px var(--c)}28%%{transform:scale(1)}}
.tb.wide{grid-template-columns:1fr;gap:22px}.tb.wide p{max-width:70ch}
.tl .pt{padding:0 4px}.tl b{white-space:normal;line-height:1.25}
@media(max-width:820px){.tl{flex-wrap:wrap;row-gap:18px}.tl .pt{flex:1 1 30%}.tl:before{display:none}.tb{grid-template-columns:1fr;padding:24px}.tl b{font-size:.7rem}.tl span{display:none}}
@media(prefers-reduced-motion:reduce){.tb *{animation:none!important}}
</style>
""".replace("%%", "%")


def lab_banner():
    return (_TB_CSS +
        '<div class="tb grid"><div><div class="kick">TRY AN ATTACK YOURSELF</div><h2>ATTACK LAB</h2>'
        '<p>Pick an attack and run the same request against a system with no protection and one with ours.</p></div>'
        '<div><div class="ap"><div class="nd a">ATTACKER</div><div class="ln"></div><div class="gt"></div>'
        '<div class="x">✕</div><div class="pk"></div><div class="nd s">REAL<br>SYSTEM</div></div></div></div>')


_SHORT = {"arup": ("Arup", "Early 2024"), "github": ("GitHub MCP", "May 2025"), "echoleak": ("EchoLeak", "Jun 2025"),
          "amazonq": ("Amazon Q", "Jul 2025"), "replit": ("Replit", "Jul 2025"), "salesloft": ("Salesloft", "Aug 2025")}


def incidents_banner(incidents):
    by = {i["id"]: i for i in incidents}
    pts = []
    for n, key in enumerate(["arup", "github", "echoleak", "amazonq", "replit", "salesloft"]):
        if key not in by:
            continue
        c = VERDICT[by[key]["verdict"]][0]
        name, when = _SHORT[key]
        pts.append(f'<div class="pt"><div class="dt" style="--c:{c};--d:{n * 0.45:.2f}s"></div><b>{e(name)}</b><span>{e(when)}</span></div>')
    return (_TB_CSS +
        '<div class="tb wide"><div><div class="kick">WHAT HAS ALREADY GONE WRONG</div><h2>REAL INCIDENTS</h2>'
        '<p>Six documented cases from the last two years, each with a source and an honest note on what our gateway would have done.</p></div>'
        '<div><div class="tl">' + "".join(pts) + '</div></div></div>')
