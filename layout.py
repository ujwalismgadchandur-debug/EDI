"""Page layout for the Live demo: numbered section cards with one even rhythm and no stray gaps."""
import html

e = html.escape

CSS = """<style>
/* one steady vertical rhythm */
.block-container [data-testid="stVerticalBlock"]{gap:.85rem}

/* style-only blocks (they only carry CSS) must not leave a blank row */
[data-testid="stElementContainer"]:has(> [data-testid="stHtml"] > style:only-child),
[data-testid="stElementContainer"]:has(> .stHtml > style:only-child){display:none}

/* numbered section cards */
[class*="st-key-sec-"]{background:var(--panel);border:1px solid var(--line);border-radius:18px;
  padding:1.15rem 1.35rem 1.3rem;margin:.35rem 0 .55rem;backdrop-filter:blur(12px)}
[class*="st-key-sec-"] [data-testid="stVerticalBlock"]{gap:.75rem}
.sec{display:flex;gap:14px;align-items:center;margin:0}
.sec .n{flex:0 0 34px;height:34px;border-radius:50%;background:rgba(224,75,99,.16);border:1px solid var(--neon);
  color:#fff;font-weight:800;display:flex;align-items:center;justify-content:center;font-size:.95rem}
.sec .t{font-family:'Barlow Semi Condensed','Segoe UI',Arial,sans-serif;font-weight:700;font-size:1.3rem;color:#fff;line-height:1.15}
.sec .s{color:var(--muted);font-size:.9rem;line-height:1.45;margin-top:2px;max-width:80ch}

/* html blocks lose their own outer margins inside a card; the card controls spacing */
[class*="st-key-sec-"] .agents{margin:2px 0 0}
[class*="st-key-sec-"] .strip{margin:2px 0 0}
[class*="st-key-sec-"] .chain{padding:4px 2px 10px}
[class*="st-key-sec-"] .raw{margin-bottom:0}
[class*="st-key-sec-"] .kx{margin-bottom:6px}

/* explorer: request list reads as a tidy menu */
.st-key-sec-explorer [data-testid="stRadio"] [role="radiogroup"]{gap:.3rem}
.st-key-sec-explorer [data-testid="stRadio"] label[data-baseweb="radio"]{
  padding:.55rem .7rem;border-radius:12px;border:1px solid transparent;width:100%;margin:0;transition:background .2s,border-color .2s}
.st-key-sec-explorer [data-testid="stRadio"] label[data-baseweb="radio"]:hover{background:rgba(224,75,99,.07)}
.st-key-sec-explorer [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked){
  background:rgba(224,75,99,.13);border-color:rgba(224,75,99,.55)}
.st-key-sec-explorer [data-testid="stTabs"] [role="tabpanel"]{padding-top:.8rem}
.exh{margin:0 0 .1rem}

/* protection note in the sidebar */
.pnote{border-radius:12px;padding:10px 13px;font-size:.88rem;line-height:1.5;color:#E7DADF;margin:2px 0 6px;border:1px solid}
.pnote b{display:block;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;margin-bottom:3px}
.pnote.on{background:rgba(52,211,153,.09);border-color:rgba(52,211,153,.4)}.pnote.on b{color:#34D399}
.pnote.off{background:rgba(251,113,133,.09);border-color:rgba(251,113,133,.4)}.pnote.off b{color:#FB7185}

/* expanders and buttons match the cards */
[data-testid="stExpander"]{border:1px solid var(--line)!important;border-radius:14px!important;background:rgba(255,255,255,.015)}
[data-testid="stExpander"] summary{padding:.6rem 1rem}
.main .stButton button,[data-testid="stMain"] .stButton button{border-radius:12px}
</style>"""


def section(num, title, sub=""):
    s = f'<div class="s">{e(sub)}</div>' if sub else ""
    return f'<div class="sec"><div class="n">{num}</div><div><div class="t">{title}</div>{s}</div></div>'


def protection_note(protected):
    if protected:
        return ('<div class="pnote on"><b>Protection on</b>Every request is checked: signed pass, limits, '
                'replay check, and every decision goes into a tamper-evident ledger.</div>')
    return ('<div class="pnote off"><b>Protection off</b>The system trusts the agent\'s name only, like today\'s '
            'pipelines. Anyone who uses that name gets in.</div>')