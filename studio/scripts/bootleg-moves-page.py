"""The review page for a redrawn fighter's moves: one block per move, with King (or Ryu), today's Dalva and Bootleg Dalva under each other,
each with its animation and all its sprites, at one scale, on one ground line, frame by frame in step.

Usage: python -X utf8 studio/scripts/bootleg-moves-page.py C:/Games/Pulp-Fight/chars <out.html under studio/outputs/last-fare> [move ...]
The sheets shown are PICKS in bootleg-moves.py. Click a sprite to see that frame of all of them side by side.
"""
import json
import re
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "studio/scripts"), str(ROOT.parent / "jaime/research/ikemen")]
import ikemen_sff  # noqa: E402

moves = import_module("bootleg-moves")
LAST = moves.LAST
BG = (200, 200, 200)
Z = 3.7  # King's pixels are this much bigger than Dalva's drawings (her files say scale 0.27027)
S = .62  # the page shows her drawings at this size
RYU = {0: 0, 1: 1, 2: 2, 5: 5, 6: 6, 8: 8, 10: 10, 12: 12}
# move: title, what the original is, its frames (group, item, ticks, height), how many of them to show
MOVES = {
    "1-stance": ("Fighting stance", "King", [(0, i, t, 0) for i, t in enumerate((6, 8, 6, 5, 3, 4, 4))], ""),
    "2-kick": ("High kick", "King", [(240, 0, 2, 0), (240, 1, 2, 0), (240, 2, 2, 0), (240, 3, 4, 0), (240, 4, 4, 0), (240, 5, 5, 0), (240, 6, 4, 0), (10, 0, 4, 0)], ""),
    "3-knockdown": ("Knocked down", "King", [(5030, 0, 6, 0), (5030, 20, 8, 0), (5030, 40, 8, 0), (5040, 0, 5, 0), (5040, 1, 8, -20), (5040, 2, 4, 0), (5040, 4, 4, 0), (5040, 10, 20, 0)], ""),
    "4-hadouken": ("Hadouken", "Ryu", [(1600, 0, 3, 0), (1600, 1, 3, 0), (1600, 2, 4, 0), (1600, 5, 5, 0), (1600, 6, 8, 0), (1600, 8, 12, 0), (1600, 10, 5, 0), (1600, 12, 8, 0)],
                   "8 of the 11 drawings. The game draws the ball. Version 1: new, frames 2 and 3 share one drawing, and so do 5 and 6. Version 2: the 4.3 you rejected, to compare."),
    "5-entrance": ("Entrance", "King", [(190, 0, 24, 0), (190, 3, 8, 0), (190, 5, 6, 0), (190, 5, 6, 0), (190, 6, 6, 0), (190, 6, 6, 0), (190, 6, 24, 0)],
                   "4 of the 7 drawings, played backwards: King puts the hat on, Bootleg throws her cape off. The cape is its own drawing, so she repeats while it flies."),
}
CAPE = {"5-entrance": [None, None, 1, 3, 5, 7, None]}
CELL = {"5-entrance": [0, 1, 2, 2, 3, 3, 3]}


def cut(im):
    """A cell of a sheet without its grey background"""
    a = np.array(im).astype(int)
    grey = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), 0)
    mask = Image.fromarray(((np.abs(a - grey).max(-1) > 14) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    im = im.copy()
    im.putalpha(mask)
    return im


def pixels(sprite, z):
    im = sprite.resize((sprite.width * 4, sprite.height * 4), Image.NEAREST)
    return im.resize((max(1, round(sprite.width * z * S)), max(1, round(sprite.height * z * S))), Image.LANCZOS)


def main():
    chars, out = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    keys = {(g, i) for _, _, f, _ in MOVES.values() for g, i, _, _ in f}
    king = ikemen_sff.read(chars / "King/Sprite.sff", keys, None)
    dalva = ikemen_sff.read(chars / "Dalva/Sprite.sff", keys, None)
    rfile = max((chars / "ryu").glob("*.sff"), key=lambda p: p.stat().st_size)
    first_pal = re.search(r"(?im)^\s*pal1\s*=\s*([^;\r\n]+)", (chars / "ryu/normalryu.def").read_text("latin-1"))  # his usual colours
    ract = [chars / "ryu" / first_pal[1].strip()] if first_pal else []
    ryu = ikemen_sff.read(rfile, {(1000, i) for i in RYU}, ract[0].read_bytes() if ract else None)
    rz = dalva[1600, 6][0].height / ryu[1000, 6][0].height
    guide = {f.name.split(".")[0]: json.loads(f.read_text("utf-8")) for r in ("2", "2b", "2c") for f in sorted((LAST / f"bootleg-{r}-guides").glob("*.anim.json"))}
    folder = out.with_suffix("")
    folder.mkdir(parents=True, exist_ok=True)
    data = []
    for move, (title, origin, frames, note) in MOVES.items():
        if sys.argv[3:] and move not in sys.argv[3:]:
            continue
        rows = []  # name, [(picture, x, y)] around the axis, in page pixels
        first = []
        for g, i, _, up in frames:
            im, (ax, ay) = ryu[1000, RYU[i]] if origin == "Ryu" else king[g, i]
            z = rz if origin == "Ryu" else Z
            first.append([(pixels(im, z), -ax * z * S, (up / 1 - ay * z) * S)])
        rows.append((origin, "ref", first))
        second = []
        for g, i, _, up in frames:
            im, (ax, ay) = dalva[g, i]
            second.append([(im.resize((round(im.width * S), round(im.height * S)), Image.LANCZOS), -ax * S, (up - ay) * S)])
        rows.append(("Dalva", "ref", second))
        for v, parts in enumerate(moves.PICKS[move], 1):
            cells = []
            for p in parts:
                name = "entrance" if p[1].startswith("entrance") else p[1].rsplit("-", 1)[0]
                cells += list(moves.frames(moves.nth(*p), guide[name]))
            new = []
            for n in range(len(frames)):
                cell, x, y, s, _ = cells[CELL.get(move, range(9))[n]]
                k = S / s
                layer = [(cut(cell).resize((round(cell.width * k), round(cell.height * k)), Image.LANCZOS), x * S, y * S)]
                t = CAPE.get(move, [None] * 9)[n]
                if t is not None:
                    c = moves.cape()
                    c = c.resize((round(c.width * S / moves.SIZE), round(c.height * S / moves.SIZE)), Image.LANCZOS).rotate(-7 * t, expand=True, resample=Image.BICUBIC)
                    layer.append((c, (75 + 38 * t) * S, (-385 + 2.6 * t * t) * S))
                new.append(layer)
            rows.append((f"Bootleg, version {v}", "new", new))
        boxes = [(x + b[0], y + b[1], x + b[2], y + b[3]) for _, _, fs in rows for f in fs for im, x, y in f for b in [im.getbbox()] if b]
        left, top, right, low = (f(b[i] for b in boxes) for i, f in enumerate((min, min, max, max)))
        w, h = round(right - left) + 12, round(low - top) + 12
        out_rows = []
        for r, (name, kind, fs) in enumerate(rows):
            strip = Image.new("RGB", (w * len(fs), h), BG)
            for n, f in enumerate(fs):
                tile = Image.new("RGB", (w, h), BG)
                for im, x, y in f:
                    tile.paste(im, (round(x - left) + 6, round(y - top) + 6), im)
                strip.paste(tile, (n * w, 0))
            f = folder / f"{move}-{r}.png"
            strip.save(f)
            out_rows.append({"name": name, "kind": kind, "src": f"{folder.name}/{f.name}"})
        data.append({"id": move[0], "title": title, "note": note, "w": w, "h": h, "ticks": [t for _, _, t, _ in frames],
                     "names": [f"{g},{i}" for g, i, _, _ in frames], "rows": out_rows})
    out.write_text(HTML.replace("__DATA__", json.dumps(data)).replace("__TITLE__", out.stem), encoding="utf-8")
    print([(m["title"], len(m["rows"]), m["w"], m["h"]) for m in data], "->", out)


HTML = """<!doctype html><html lang="en"><meta charset="utf-8"><title>__TITLE__</title><style>
body{background:#1e1e24;color:#eee;font:15px system-ui,sans-serif;margin:0 20px 80px}
#bar{position:sticky;top:0;background:#1e1e24;padding:12px 0;border-bottom:1px solid #555;z-index:2;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
button{background:#33333d;color:#eee;border:1px solid #666;border-radius:5px;padding:6px 12px;font:inherit;cursor:pointer}
#copy,#speed .on{background:#f2b705;color:#000}#copy{font-weight:700}h2{margin:44px 0 4px}.n{color:#bbb;margin:0 0 8px}
.row{display:flex;gap:14px;align-items:flex-start;border:3px solid #3a3a44;border-radius:8px;background:#28282f;padding:8px;margin:8px 0}
.row.yes{border-color:#3fbf5f}.row.no{border-color:#d05050}.yes .y{background:#2c8a45}.no .x{background:#a83a3a}
.l{flex:0 0 auto}.l b{display:block;margin-bottom:6px;font-size:17px}canvas{display:block;max-width:100%;height:auto;background:#c8c8c8;border-radius:4px}
.f{display:flex;flex:1;min-width:0;gap:6px;padding-top:28px}.s{flex:0 1 auto;min-width:0;position:relative;cursor:zoom-in}.s i{position:absolute;left:4px;top:4px;font:700 13px system-ui;background:#000b;color:#fff;padding:1px 6px;border-radius:4px}
.s button{position:absolute;right:3px;top:3px;padding:0 7px;font-size:13px}.s.bad{outline:4px solid #d05050}.s.bad button{background:#d05050}
.b{display:flex;gap:6px;margin:8px 0}.b button{flex:1}input,textarea{background:#1a1a20;color:#eee;border:1px solid #666;border-radius:5px;padding:6px;font:inherit;width:100%;box-sizing:border-box}
#out{height:160px;display:none;margin-top:10px}#big{position:fixed;inset:0;background:#000e;display:none;z-index:5;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;align-content:center}#big.on{display:flex}#big div{text-align:center}</style>
<div id="bar"><button id="copy">Copy all</button><b id="count"></b><span id="speed">Speed: <button data-v="1">Game</button> <button data-v="0.5">Half</button> <button data-v="0.2">Slow</button> <button data-v="0">Pause</button></span>
<span>Click a sprite to compare that frame. The X on a sprite marks it as wrong.</span></div><textarea id="out" aria-label="Results"></textarea>
<h1>__TITLE__</h1><main></main><h2>Anything else</h2><input id="page" placeholder="General feedback" aria-label="General feedback"><div id="big"></div><script>
const D=__DATA__,K='moves:'+location.pathname,M=JSON.parse(localStorage.getItem(K)||'{}'),main=document.querySelector('main'),P=[],R=[];
const m=c=>M[c]=M[c]||{},el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e},big=document.getElementById('big');let speed=.5,clock=0,last=0;
function paint(){localStorage.setItem(K,JSON.stringify(M));let y=0,n=0;for(const r of R){const v=M[r.code]||{};r.e.classList.toggle('yes',v.v==='yes');r.e.classList.toggle('no',v.v==='no');y+=v.v==='yes';n+=v.v==='no';
r.s.forEach((s,i)=>s.classList.toggle('bad',(v.bad||[]).includes(i+1)))}document.getElementById('count').textContent=y+' accepted, '+n+' rejected, '+(R.length-y-n)+' left'}
function pic(im,mv,i,k){const c=el('canvas',{width:mv.w*k,height:mv.h*k});c.getContext('2d').drawImage(im,i*mv.w,0,mv.w,mv.h,0,0,mv.w*k,mv.h*k);return c}
function compare(mv,i){big.replaceChildren(...mv.rows.map(r=>el('div',{},el('b',{textContent:r.name+', '+(i+1)}),pic(r.im,mv,i,Math.min(1.6,(innerWidth/mv.rows.length-30)/mv.w)))));big.classList.add('on')}
big.onclick=()=>big.classList.remove('on');onkeydown=e=>{if(e.key==='Escape')big.classList.remove('on')};
function note(code,t){const q=el('input',{placeholder:t,value:(M[code]||{}).note||''});q.setAttribute('aria-label',t+' '+code);q.oninput=()=>{m(code).note=q.value;paint()};return q}
for(const mv of D){main.append(el('h2',{textContent:mv.id+'. '+mv.title}),el('p',{className:'n',textContent:mv.note}));let v=0;
for(const r of mv.rows){const im=r.im=new Image(),c=el('canvas',{width:mv.w,height:mv.h}),l=el('div',{className:'l'},el('b',{textContent:r.name}),c),f=el('div',{className:'f'}),e=el('div',{className:'row'},l,f),ss=[];
l.style.width=Math.max(170,mv.w)+'px';const code=r.kind==='new'?mv.id+'.'+(++v):'';if(code){l.firstChild.textContent=code+'  '+r.name;const y=el('button',{className:'y',textContent:'Accept'}),x=el('button',{className:'x',textContent:'Reject'});
y.onclick=()=>{m(code).v=m(code).v==='yes'?'':'yes';paint()};x.onclick=()=>{m(code).v=m(code).v==='no'?'':'no';paint()};l.append(el('div',{className:'b'},y,x),note(code,'Feedback'))}
im.onload=()=>{mv.names.forEach((q,i)=>{const s=el('div',{className:'s'},pic(im,mv,i,Math.min(.8,175/mv.w)),el('i',{textContent:i+1}));s.onclick=()=>compare(mv,i);
if(code){const b=el('button',{textContent:'X',title:'Wrong'});b.setAttribute('aria-label','Frame '+(i+1)+' is wrong');b.onclick=z=>{z.stopPropagation();const a=m(code).bad||[];m(code).bad=a.includes(i+1)?a.filter(o=>o!==i+1):[...a,i+1];paint()};s.append(b)}
ss.push(s);f.append(s)});P.push({c,im,mv,i:-1,sum:mv.ticks.reduce((a,b)=>a+b)});paint()};im.src=r.src;if(code)R.push({code,name:mv.title+', '+r.name.toLowerCase(),e,s:ss});main.append(e)}
main.append(note(mv.id,'Feedback on the whole move'))}
function tick(now){clock+=Math.min(100,now-last)*.06*speed;last=now;for(const p of P){let t=clock%p.sum,i=0;while(t>=p.mv.ticks[i])t-=p.mv.ticks[i++];if(i!==p.i){p.i=i;p.c.getContext('2d').drawImage(p.im,i*p.mv.w,0,p.mv.w,p.mv.h,0,0,p.mv.w,p.mv.h)}}requestAnimationFrame(tick)}
function setSpeed(v){speed=v;document.querySelectorAll('#speed button').forEach(b=>b.classList.toggle('on',+b.dataset.v===v))}document.querySelectorAll('#speed button').forEach(b=>b.onclick=()=>setSpeed(+b.dataset.v));
const g=document.getElementById('page');g.value=(M.page||{}).note||'';g.oninput=()=>{m('page').note=g.value;paint()};
document.getElementById('copy').onclick=async z=>{const o=[];for(const r of R){const v=M[r.code]||{},b=(v.bad||[]).slice().sort((a,b)=>a-b).join(', ');if(v.v||b||v.note)o.push(r.code+' ('+r.name+'): '+({yes:'ACCEPT',no:'REJECT'}[v.v]||'unmarked')+(b?' | wrong frames '+b:'')+(v.note?' | '+v.note:''))}
for(const mv of D){const n=(M[mv.id]||{}).note;if(n)o.push(mv.id+' ('+mv.title+') whole move | '+n)}if((M.page||{}).note)o.push('General | '+M.page.note);
const t=document.getElementById('out');t.value='__TITLE__\\n'+o.join('\\n')+'\\n'+R.filter(r=>!(M[r.code]||{}).v).length+' versions not marked';t.style.display='block';t.select();try{await navigator.clipboard.writeText(t.value)}catch(x){document.execCommand('copy')}z.target.textContent='Copied';setTimeout(()=>z.target.textContent='Copy all',1500)};
setSpeed(.5);requestAnimationFrame(tick);paint();</script></html>"""


if __name__ == "__main__":
    main()
