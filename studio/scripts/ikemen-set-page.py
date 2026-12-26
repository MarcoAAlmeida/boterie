"""Page for picking one try per four-frame sheet of Dalva's fighter set, next to King's frames.

Click a try to pick it (again to clear), or "None is good"; notes are optional. "Copy results" gives
one line per marked sheet. Marks stay in the browser (localStorage) when the page is rebuilt.

Usage: python -X utf8 studio/scripts/ikemen-set-page.py   (after ikemen-guides.py --all and the batch
       last-fare-ikemen-set-1; writes studio/outputs/last-fare/ikemen-set-page/index.html)
"""
import importlib.util
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "studio/outputs/last-fare"
SRC = LF / "last-fare-ikemen-set-1/half"
OUT = LF / "ikemen-set-page"


def cells(path, turned):
    im = Image.open(path).convert("RGB").resize((1024, 1024))
    four = [im.crop((x, y, x + 512, y + 512)) for y in (0, 512) for x in (0, 512)]
    return [c.rotate(180) for c in four] if turned else four


def save(four, stem):
    sheet = Image.new("RGB", (1024, 1024))
    for i, c in enumerate(four):
        sheet.paste(c, (i % 2 * 512, i // 2 * 512))
    sheet.save(f"{stem}.jpg", quality=90)
    small = [c.resize((320, 320), Image.LANCZOS) for c in four]
    small[0].save(f"{stem}.webp", save_all=True, append_images=small[1:], duration=140, loop=0, quality=85)


def build(s):
    tries = sorted((SRC / s["sheet"]).glob("*_.png"))
    if len(tries) < 4:
        return None
    d = OUT / s["sheet"]
    d.mkdir(parents=True, exist_ok=True)
    if not (d / "King.webp").exists():
        spec = importlib.util.spec_from_file_location("guides", ROOT / "studio/scripts/ikemen-guides.py")
        g = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(g)
        save([g.cell(Image.open(g.KING / f"{c}.png").convert("RGBA"), g.FULL, 512).convert("RGB") for c in s["cells"]], d / "King")
    for i, f in enumerate(tries, 1):
        if not (d / f"{i}.webp").exists():
            save(cells(f, s["turned"]), d / str(i))
    return {"n": s["sheet"], "t": len(tries), "f": len(s["new"])}


HTML = """<!doctype html><meta charset="utf-8"><title>Dalva's fighter set</title><style>
body{background:#1e1e24;color:#eee;font:15px system-ui,sans-serif;margin:0 20px 60px}
#bar{position:sticky;top:0;background:#1e1e24;padding:12px 0;border-bottom:1px solid #444;z-index:2}
button{background:#33333d;color:#eee;border:1px solid #555;border-radius:5px;padding:6px 12px;font:inherit;cursor:pointer}
.row{display:flex;gap:10px}.c{background:#28282f;border:3px solid #28282f;border-radius:8px;padding:6px;flex:0 1 310px}
.c img{width:100%;border-radius:4px;display:block;margin-top:4px}.t{cursor:pointer}.t:hover{border-color:#777}
.on{border-color:#3fbf5f;background:#1f3a27}.none .t{opacity:.45}.none .no{background:#a33}a{color:#9cf;float:right}
h2{font-size:18px;margin:26px 0 8px}input{background:#1a1a20;color:#eee;border:1px solid #555;border-radius:5px;padding:6px;width:420px;font:inherit}
textarea{width:100%;height:120px;background:#1a1a20;color:#eee;display:none}body.left section.done{display:none}</style>
<div id="bar"><button id="copy">Copy results</button> <button id="left">Show only unmarked</button> <b id="count"></b>
<span>Click the try you want on each sheet, or None is good. Top: the four frames. Bottom: the same frames moving.</span>
<textarea id="out"></textarea></div><main></main><script>
const S=__DATA__,K='dalva-set-1',M=JSON.parse(localStorage.getItem(K)||'{}'),main=document.querySelector('main');
function results(){return S.filter(s=>M[s.n]&&(M[s.n].p||M[s.n].note)).map(s=>s.n+': '+(M[s.n].p||'not picked')+(M[s.n].note?' | '+M[s.n].note:'')).join('\\n')}
function paint(){localStorage.setItem(K,JSON.stringify(M));let k=0;for(const s of S){const m=M[s.n]||{},e=document.getElementById(s.n);
if(m.p)k++;e.classList.toggle('none',m.p==='none');e.classList.toggle('done',!!m.p);
e.querySelectorAll('.t').forEach(t=>t.classList.toggle('on',t.dataset.i===m.p))}
document.getElementById('count').textContent=k+' of '+S.length+' marked'}
function pick(n,v){const m=M[n]=M[n]||{};m.p=m.p===v?'':v;paint()}
for(const s of S){const e=document.createElement('section');e.id=s.n;
let h='<h2>'+s.n+'</h2><div class="row"><div class="c">King<img loading="lazy" src="'+s.n+'/King.jpg"><img loading="lazy" src="'+s.n+'/King.webp"></div>';
for(let i=1;i<=s.t;i++)h+='<div class="c t" data-i="'+i+'">Try '+i+' <a target="_blank" href="'+s.n+'/'+i+'.jpg">full size</a><img loading="lazy" src="'+s.n+'/'+i+'.jpg"><img loading="lazy" src="'+s.n+'/'+i+'.webp"></div>';
e.innerHTML=h+'</div><p><button class="no">None is good</button> <input placeholder="Note (optional)"></p>';main.append(e);
e.querySelectorAll('.t').forEach(t=>t.onclick=v=>{if(v.target.tagName!=='A')pick(s.n,t.dataset.i)});
e.querySelector('.no').onclick=()=>pick(s.n,'none');
const q=e.querySelector('input');q.value=(M[s.n]||{}).note||'';q.oninput=()=>{(M[s.n]=M[s.n]||{}).note=q.value;paint()}}
document.getElementById('left').onclick=v=>{const on=document.body.classList.toggle('left');v.target.textContent=on?'Show all':'Show only unmarked'};
document.getElementById('copy').onclick=async v=>{const o=document.getElementById('out');o.value=results();o.style.display='block';o.select();
try{await navigator.clipboard.writeText(o.value)}catch(x){document.execCommand('copy')}v.target.textContent='Copied';setTimeout(()=>v.target.textContent='Copy results',1500)};
paint();</script>"""


def main():
    sheets = json.loads((LF / "ikemen-set/sheets.json").read_text())
    with ProcessPoolExecutor(6) as pool:
        data = [d for d in pool.map(build, sheets) if d]
    (OUT / "index.html").write_text(HTML.replace("__DATA__", json.dumps(data)), encoding="utf-8")
    print(len(data), "of", len(sheets), "sheets ->", OUT / "index.html")


if __name__ == "__main__":
    main()
