"""HTML/CSS for the dashboard — futuristic dark UI."""

import html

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
.tag{display:inline-block;border:1px solid var(--line);border-radius:12px;padding:2px 10px;font-size:.78rem;color:var(--muted);margin-right:6px;}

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

/* Landing banner */
.land{position:relative;overflow:hidden;border-radius:26px;background:#000;min-height:470px;margin:2px 0 22px;
  border:1px solid rgba(224,75,99,.18);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:56px 24px 64px;text-align:center;}
.land .arch{position:absolute;width:210px;height:270px;border-radius:210px 210px 0 0;background:linear-gradient(160deg,#7A1B2B,#2A070D 85%);}
.land .arch:after{content:"";position:absolute;inset:34px 34px 0 34px;border-radius:176px 176px 0 0;background:#000;}
.land .arch.l{left:-70px;bottom:-50px;}
.land .arch.r{right:-70px;top:-60px;transform:rotate(180deg);}
.land .arch.l2{left:-30px;bottom:-50px;width:130px;height:170px;border-radius:130px 130px 0 0;opacity:.7;}
.land .arch.l2:after{inset:26px 26px 0 26px;border-radius:104px 104px 0 0;}
.land .tag{position:absolute;left:34px;top:30px;display:flex;align-items:center;gap:12px;font-family:'Barlow Semi Condensed',sans-serif;font-weight:600;letter-spacing:.08em;color:#fff;font-size:.95rem;z-index:3;}
.land .tag i{width:22px;height:22px;border-radius:50%;background:radial-gradient(circle,#2A070D 30%,#9B1C31 100%);box-shadow:0 0 14px rgba(224,75,99,.6);}
.land h1{position:relative;z-index:2;margin:0;color:#fff;font-size:clamp(3.4rem,10vw,8.2rem)!important;line-height:.95;}
.land .sub{position:relative;z-index:2;margin-top:18px;font-family:'Bebas Neue','Oswald',Impact,sans-serif;letter-spacing:.45em;color:#fff;font-size:clamp(.9rem,1.8vw,1.35rem);padding-left:.45em;}
.land .foot{position:relative;margin-top:58px;z-index:4;max-width:560px;text-align:center;font-size:.82rem;color:#C9BBC0;line-height:1.5;z-index:3;}
.land .foot b{display:block;color:#fff;font-family:'Barlow Semi Condensed',sans-serif;margin-bottom:3px;}
.ringbox{position:absolute;left:50%;top:50%;width:min(78%,760px);aspect-ratio:2.5/1;transform:translate(-50%,-50%) rotate(-21deg);z-index:3;pointer-events:none;}
.ring{position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 210deg,#2A070D,#B3263E 45%,#2A070D 75%,#7A1B2B);
  -webkit-mask:radial-gradient(farthest-side,transparent calc(100% - 8px),#000 calc(100% - 7px));mask:radial-gradient(farthest-side,transparent calc(100% - 8px),#000 calc(100% - 7px));
  filter:drop-shadow(0 0 10px rgba(224,75,99,.35));}
.lk{position:absolute;width:64px;height:64px;border-radius:50%;background:#000;border:6px solid #A82339;display:flex;align-items:center;justify-content:center;font-size:1.5rem;
  transform:translate(-50%,-50%) rotate(21deg);box-shadow:0 0 20px rgba(224,75,99,.4);}
.lk.a{left:67%;top:3%;} .lk.b{left:33%;top:97%;}
.pkt{position:absolute;left:50%;top:50%;width:14px;height:14px;margin:-7px;border-radius:50%;background:#fff;box-shadow:0 0 18px 6px rgba(224,75,99,.8);
  animation:ox 3.2s ease-in-out infinite alternate,oy 3.2s ease-in-out infinite alternate -.8s;}
@keyframes ox{from{translate:calc(var(--w,300px)*-1) 0}to{translate:var(--w,300px) 0}}
@keyframes oy{from{margin-top:calc(var(--h,120px)*-1 - 7px)}to{margin-top:calc(var(--h,120px) - 7px)}}
[data-testid="stImage"] img{border-radius:22px;border:1px solid rgba(224,75,99,.18);}
@media(max-width:820px){.land .arch{display:none}.land{min-height:320px}.lk{width:44px;height:44px;border-width:4px;font-size:1rem}}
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
            f'<div class="pill {motion}" style="--d:{i * 0.18:.2f}s">{label}</div></div></div>'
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


import json
import time as _t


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
        out.append(f'<div class="st {cls}" style="--d:{i * 0.4:.1f}s"><div class="dot">{mark}</div>'
                   f'<div><div class="q">{e(s["q"])}</div><div class="d">{e(s["detail"])}</div></div></div>')
    d = len(trace) * 0.4
    if rejected:
        out.append(f'<div class="fin no" style="--d:{d:.1f}s">Rejected. The real system never sees this request.</div>')
    elif not protected:
        out.append(f'<div class="fin warn" style="--d:{d:.1f}s">Name matched, so the request goes straight through. Nothing else is checked.</div>')
    else:
        out.append(f'<div class="fin ok" style="--d:{d:.1f}s">Allowed. The request is passed to the real system.</div>')
    return "".join(out) + "</div>"


def raw(req):
    cred = req["credential"]["body"]
    left = round((cred["expires_at"] - _t.time()) / 60)
    life = f"{left} min left" if left > 0 else "already expired"
    r = {"agent_id": req["agent_id"], "action": req["action"], "params": req["params"],
         "nonce": req["nonce"][:10] + "...", "signature": req["signature"][:28] + "..."}
    c = {"credential_id": cred["credential_id"], "agent_id": cred["agent_id"],
         "allowed_actions": cred["allowed_actions"], "valid": life,
         "issuer_signature": req["credential"]["issuer_sig"][:28] + "..."}
    j = lambda o: e(json.dumps(o, indent=1, ensure_ascii=False))
    return (f'<div class="raw"><b>What the agent sent</b><pre>{j(r)}</pre></div>'
            f'<div class="raw"><b>The pass it showed</b><pre>{j(c)}</pre></div>')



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
            f'<div style="margin-top:10px"><span class="tag">{e(inc["kind"])}</span>'
            f'<a href="{e(inc["url"])}" target="_blank" rel="noopener">Source: {e(inc["source"])}</a></div>'
            f'<div class="gw"><b style="color:#FFFFFF">With our gateway:</b> {e(inc["why"])}'
            f'<i>Limit: {e(inc["limit"])}</i></div></div>')



def landing():
    return ('<div class="land"><div class="arch l"></div><div class="arch l2"></div><div class="arch r"></div>'
            '<div class="tag"><i></i>VIT PUNE · EDI PROJECT</div>'
            '<div class="ringbox"><div class="ring"></div><div class="lk a">🔒</div><div class="lk b">🔒</div><div class="pkt"></div></div>'
            '<h1>AGENT IDENTITY</h1>'
            '<div class="sub">VERIFY · AUTHORISE · RECORD</div>'
            '<div class="foot"><b>Trusted Identity Verification for Autonomous AI Agents with a tamper-evident, signed, hash-chained ledger</b>'
            'Checks who an AI agent is, and what it may do, before it acts.</div></div>')


import base64
from functools import lru_cache

ORBIT_KF = "0.00%{left:56.119%;top:84.181%}0.83%{left:54.404%;top:85.297%}1.67%{left:52.682%;top:86.344%}2.50%{left:50.956%;top:87.314%}3.33%{left:49.232%;top:88.201%}4.17%{left:47.515%;top:89.003%}5.00%{left:45.810%;top:89.719%}5.83%{left:44.120%;top:90.349%}6.67%{left:42.452%;top:90.893%}7.50%{left:40.807%;top:91.350%}8.33%{left:39.191%;top:91.723%}9.17%{left:37.605%;top:92.010%}10.00%{left:36.054%;top:92.210%}10.83%{left:34.546%;top:92.315%}11.67%{left:33.087%;top:92.320%}12.50%{left:31.680%;top:92.230%}13.33%{left:30.323%;top:92.052%}14.17%{left:29.021%;top:91.786%}15.00%{left:27.763%;top:91.453%}15.83%{left:26.495%;top:91.122%}16.67%{left:25.165%;top:90.849%}17.50%{left:23.768%;top:90.617%}18.33%{left:22.394%;top:90.308%}19.17%{left:21.231%;top:89.728%}20.00%{left:20.471%;top:88.719%}20.83%{left:20.111%;top:87.345%}21.67%{left:19.941%;top:85.842%}22.50%{left:19.723%;top:84.425%}23.33%{left:19.380%;top:83.134%}24.17%{left:19.021%;top:81.861%}25.00%{left:18.752%;top:80.527%}25.83%{left:18.577%;top:79.130%}26.67%{left:18.501%;top:77.674%}27.50%{left:18.525%;top:76.163%}28.33%{left:18.640%;top:74.607%}29.17%{left:18.833%;top:73.016%}30.00%{left:19.095%;top:71.397%}30.83%{left:19.432%;top:69.748%}31.67%{left:19.854%;top:68.070%}32.50%{left:20.362%;top:66.364%}33.33%{left:20.955%;top:64.637%}34.17%{left:21.632%;top:62.892%}35.00%{left:22.390%;top:61.135%}35.83%{left:23.228%;top:59.370%}36.67%{left:24.144%;top:57.602%}37.50%{left:25.134%;top:55.836%}38.33%{left:26.197%;top:54.077%}39.17%{left:27.329%;top:52.329%}40.00%{left:28.527%;top:50.598%}40.83%{left:29.788%;top:48.888%}41.67%{left:31.109%;top:47.204%}42.50%{left:32.485%;top:45.551%}43.33%{left:33.914%;top:43.932%}44.17%{left:35.391%;top:42.353%}45.00%{left:36.912%;top:40.818%}45.83%{left:38.473%;top:39.330%}46.67%{left:40.069%;top:37.895%}47.50%{left:41.697%;top:36.516%}48.33%{left:43.352%;top:35.197%}49.17%{left:45.030%;top:33.941%}50.00%{left:46.725%;top:32.752%}50.83%{left:48.433%;top:31.633%}51.67%{left:50.150%;top:30.587%}52.50%{left:51.870%;top:29.618%}53.33%{left:53.589%;top:28.734%}54.17%{left:55.301%;top:27.933%}55.00%{left:57.004%;top:27.206%}55.83%{left:58.696%;top:26.548%}56.67%{left:60.374%;top:25.961%}57.50%{left:62.034%;top:25.453%}58.33%{left:63.681%;top:25.004%}59.17%{left:65.340%;top:24.551%}60.00%{left:67.016%;top:24.102%}60.83%{left:68.653%;top:23.785%}61.67%{left:70.164%;top:23.743%}62.50%{left:71.509%;top:23.998%}63.33%{left:72.744%;top:24.412%}64.17%{left:73.948%;top:24.849%}65.00%{left:75.139%;top:25.291%}65.83%{left:76.284%;top:25.789%}66.67%{left:77.345%;top:26.390%}67.50%{left:78.310%;top:27.103%}68.33%{left:79.175%;top:27.922%}69.17%{left:79.935%;top:28.843%}70.00%{left:80.590%;top:29.858%}70.83%{left:81.142%;top:30.956%}71.67%{left:81.595%;top:32.129%}72.50%{left:81.951%;top:33.368%}73.33%{left:82.210%;top:34.668%}74.17%{left:82.368%;top:36.026%}75.00%{left:82.427%;top:37.436%}75.83%{left:82.400%;top:38.884%}76.67%{left:82.316%;top:40.349%}77.50%{left:82.219%;top:41.807%}78.33%{left:82.128%;top:43.256%}79.17%{left:82.030%;top:44.710%}80.00%{left:81.884%;top:46.191%}80.83%{left:81.661%;top:47.712%}81.67%{left:81.353%;top:49.272%}82.50%{left:80.960%;top:50.867%}83.33%{left:80.483%;top:52.493%}84.17%{left:79.923%;top:54.146%}85.00%{left:79.280%;top:55.820%}85.83%{left:78.556%;top:57.512%}86.67%{left:77.752%;top:59.217%}87.50%{left:76.870%;top:60.930%}88.33%{left:75.913%;top:62.646%}89.17%{left:74.882%;top:64.361%}90.00%{left:73.780%;top:66.071%}90.83%{left:72.610%;top:67.769%}91.67%{left:71.373%;top:69.452%}92.50%{left:70.074%;top:71.114%}93.33%{left:68.716%;top:72.751%}94.17%{left:67.302%;top:74.358%}95.00%{left:65.835%;top:75.931%}95.83%{left:64.320%;top:77.464%}96.67%{left:62.758%;top:78.951%}97.50%{left:61.151%;top:80.377%}98.33%{left:59.502%;top:81.727%}99.17%{left:57.821%;top:82.994%}100.00%{left:56.119%;top:84.181%}"


@lru_cache(maxsize=1)
def _banner_b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def banner(path):
    return (
        '<style>'
        '.bn{position:relative;width:100%;border-radius:22px;overflow:hidden;border:1px solid rgba(224,75,99,.18);line-height:0;background:#000;}'
        '.bn img{width:100%;height:auto;display:block;}'
        '.bn .orb{position:absolute;left:0;top:0;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:#fff;'
        'box-shadow:0 0 6px 2px #ff2d55,0 0 18px 7px rgba(255,45,85,.75);animation:orbit 9s linear infinite;}'
        '@keyframes orbit{' + ORBIT_KF + '}'
        '@media(prefers-reduced-motion:reduce){.bn .orb{animation:none;left:57%;top:83%;}}'
        '</style>'
        f'<div class="bn"><img alt="Agent Identity banner" src="data:image/png;base64,{_banner_b64(path)}">'
        '<div class="orb"></div></div>'
    )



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
@media(max-width:820px){.tb{grid-template-columns:1fr;padding:24px}.tl b{font-size:.7rem}.tl span{display:none}}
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
        '<div class="tb"><div><div class="kick">WHAT HAS ALREADY GONE WRONG</div><h2>REAL INCIDENTS</h2>'
        '<p>Six documented cases from the last two years, each with a source and an honest note on what our gateway would have done.</p></div>'
        '<div><div class="tl">' + "".join(pts) + '</div></div></div>')
