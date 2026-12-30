"""The demo page: an advert as a printer's proof, with the reviewer's marks beside it."""
from __future__ import annotations

import html
import json
from importlib.resources import files

from .cli import NOTE, day
from .core import FTC_CASE, precedents, review
from .read import sentences
from .rules import KINDS, check

CSS = """
:root{--paper:#fbfaf4;--desk:#cfd6cf;--ink:#22261f;--pencil:#c2261c;--blue:#1d4f91;--soft:#5c6358}
*{box-sizing:border-box}body{margin:0;background:var(--desk);color:var(--ink);font:17px/1.55 "Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",serif}
main{max-width:1080px;margin:0 auto;padding:44px 24px 72px}
h1{font-size:clamp(30px,5vw,46px);line-height:1.12;margin:0 0 12px;font-weight:600;max-width:17em;text-wrap:balance}
.lead{max-width:38em;margin:0 0 24px;font-size:18px}
.switch{display:inline-flex;border:1.5px solid var(--ink);border-radius:3px;overflow:hidden;margin:0 0 20px}
.switch button{font:inherit;font-size:16px;border:0;background:none;color:inherit;padding:9px 16px;cursor:pointer;min-height:44px}
.switch button[aria-pressed=true]{background:var(--ink);color:var(--paper)}
.switch button:focus-visible{outline:3px solid var(--blue);outline-offset:-4px}
.proof{background:var(--paper);padding:34px 36px 40px;box-shadow:0 1px 0 #fff inset,0 10px 26px #46524433;position:relative}
.row{display:grid;grid-template-columns:minmax(0,1fr) 400px;gap:0 36px}
.row+.row{margin-top:14px}
.row h2{font-size:25px;margin:14px 0 0;font-weight:600;line-height:1.25}.row:first-child h2{font-size:31px;margin-top:0}
.copy{font-size:19px;margin:0}
mark{background:none;color:inherit;text-decoration:underline wavy var(--pencil) 1.5px;text-underline-offset:5px}
.new{display:none;color:var(--blue)}
.safe .bad{display:none}.safe .new{display:inline}
.notes{border-left:2px solid var(--pencil);padding-left:14px;font-size:15px;line-height:1.45}
.notes p{margin:0 0 3px}.notes b{color:var(--pencil);font-weight:600}.notes q{font-style:italic}
.note+.note{margin-top:10px}
a{color:var(--blue)}a:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
section{margin-top:44px;max-width:44em}section h2{font-size:27px;margin:0 0 8px;font-weight:600}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:16px}th,td{text-align:left;padding:8px 14px 8px 0;border-bottom:1px solid #22261f40;vertical-align:top}td+td,th+th{text-align:right;font-variant-numeric:tabular-nums}
.small{font-size:15px;color:#3f463c}
@media(max-width:820px){main{padding:28px 14px 48px}.proof{padding:22px 18px 26px}.row{grid-template-columns:1fr;gap:10px}.row+.row{margin-top:18px}}
"""

JS = """
const p=document.querySelector('.proof'),b=[...document.querySelectorAll('.switch button')];
b.forEach((x,i)=>x.onclick=()=>{p.classList.toggle('safe',i==1);b.forEach((y,j)=>y.setAttribute('aria-pressed',j==i))});
"""


def note(sentence: str) -> str:
    out = []
    for f in review(sentence)[1]:
        p = f.precedent
        if p:
            ref = f'<a href="{html.escape(p.url)}">FDA letter, {day(p.date)}</a>'
            tail = f'{ref} quoted <q>{html.escape(p.quote.rstrip(" ."))}</q>' if p.quote else f"Newest match: {ref}"
            tail += f". Similar wording in {p.letters} letter{'s' * (p.letters != 1)}."
        else:
            tail = f'<a href="{html.escape(FTC_CASE if f.kind.key == "results" else f.kind.source)}">{"FTC case, 2025" if f.kind.key == "results" else "FDA page"}</a>.'
        out.append(f'<div class="note"><p><b>{html.escape(f.kind.name)}</b></p><p>{tail}</p></div>')
    return "".join(out)


def marked(sentence: str) -> str:
    hits = check(sentence)
    if not hits:
        return html.escape(sentence)
    return f'<span class="bad"><mark>{html.escape(sentence)}</mark></span><span class="new">{html.escape(KINDS[hits[0].kind].fix)}</span>'


def advert() -> str:
    import re
    source = (files("claimcheck") / "advert.html").read_text(encoding="utf-8")
    rows, used = [], set()
    for tag, body in re.findall(r"<(h1|h2|p)>(.*?)</\1>", source, re.S):
        for s in [body] if tag != "p" else sentences(html.unescape(body)):
            hits = check(s)
            copy = marked(s)
            if hits and hits[0].kind in used:
                copy = re.sub(r'<span class="new">.*?</span>', '<span class="new">(Taken out.)</span>', copy)
            used |= {h.kind for h in hits[:1]}
            inner = f"<h2>{html.escape(s)}</h2>" if tag != "p" else f'<p class="copy">{copy}</p>'
            rows.append(f'<div class="row"><div>{inner}</div>{"<div class=notes>" + note(s) + "</div>" if hits else ""}</div>')
    return "".join(rows)


def results() -> str:
    d = json.loads((files("claimcheck") / "results.json").read_text(encoding="utf-8"))
    rows = "".join(f"<tr><td>{html.escape(n)}</td><td>{m['claims flagged']} of {d['claims']}</td><td>{m['health sentences flagged']} of {d['health sentences']:,}</td><td>{m['FDA sentences flagged']} of {d['FDA sentences']}</td></tr>" for n, m in d["methods"].items())
    return f"""<section><h2>Tested on letters it had not seen</h2>
<p>The rules were written from letters sent before June 2026, then frozen. This is how they did on {d['claims']} claims FDA quoted in {d['letters']} later letters. A good checker flags the first column and leaves the other two alone.</p>
<div class="scroll"><table><tr><th>Checker</th><th>Quoted claims flagged</th><th>Health page sentences flagged</th><th>FDA&rsquo;s own sentences flagged</th></tr>{rows}</table></div></section>"""


def render() -> str:
    n = precedents()["read"]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>claimcheck</title><style>{CSS}</style></head><body><main>
<h1>Has FDA already objected to that line?</h1>
<p class="lead">This advert is for a made-up clinic. The red marks are sentences that match claims quoted in {n} real FDA warning letters.</p>
<div class="switch" role="group" aria-label="Which version to show"><button aria-pressed="true">As written</button><button aria-pressed="false">Safer wording</button></div>
<div class="proof">{advert()}</div>
{results()}
<section><p class="small">{html.escape(NOTE)} The safer wording is our suggestion, not FDA&rsquo;s. No model is used: the checker is a list of wording patterns.</p></section>
</main><script>{JS}</script></body></html>"""
