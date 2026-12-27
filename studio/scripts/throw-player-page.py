"""Ryu and Dalva side by side at game speed, with a choice of her tries per sheet. Runs locally, no GPU.
Usage: python studio/scripts/throw-player-page.py <Dalva folder with Ryu's stand-in drawings>
Writes studio/outputs/last-fare/pub-dalva/moves/."""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

guides, cutter = import_module("ikemen-throw-guides"), import_module("ikemen-build")
LF, K = guides.ROOT / "studio/outputs/last-fare", guides.K
OUT = LF / "pub-dalva/moves"
USE = {"135-throw-wind-up": [(1600, 0)], "139-charge": guides.CHARGE[1], "136-throw-push": [(1600, 6), (1600, 7), (1600, 8)],
       "137-throw-return-charge": [(1600, 10), (1600, 11), (1600, 12)], "138-out-of-breath": guides.SHEETS["138-out-of-breath"]}
NAMES = {"135-throw-wind-up": "Start", "139-charge": "Charge", "136-throw-push": "Throw", "137-throw-return-charge": "Return", "138-out-of-breath": "Out of breath"}
SAME = {**guides.SAME, (3400, 0): (1600, 4), (3400, 1): (1600, 4)}


def cell(job):
    f, i, to = job
    if not to.exists():
        Image.fromarray(cutter.cut((str(f), i, False, None, None))).save(to, quality=90)


def main():
    folder = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    sheets = {s["sheet"]: s for s in json.loads((guides.OUT / "sheets.json").read_text())}
    where, jobs = {}, []
    for name, keys in USE.items():
        tries = [f for m in ("half", "more") for f in sorted((LF / f"last-fare-ikemen-set-3/{m}/{name}").glob("*_.png"))]
        for k in keys:
            c = sheets[name]["cells"].index("{}-{}".format(*k))
            gx, gy = sheets[name]["ground"][c]
            where["{}-{}".format(*k)] = {"sheet": name, "x": gx - c % 2 * 512, "y": gy - c // 2 * 512}
            jobs += [(f, c, OUT / f"{k[0]}-{k[1]}-{n}.webp") for n, f in enumerate(tries, 1)]
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(cell, jobs, chunksize=8))
    air, moves = (folder / "Anim.air").read_bytes().decode("latin-1"), []
    ryu = ikemen_sff.read(folder / "Sprite.sff", {(g, i) for g, n in ((1600, 14), (3400, 2), (3451, 6)) for i in range(n)})
    his = {}
    for n, title in ((1600, "Hadouken"), (3400, "Giant ball"), (3450, "Beam"), (3451, "Out of breath")):
        body = re.search(rf"^\[Begin Action {n}\][^\n]*\n(.*?)(?=^\[Begin|\Z)", air, re.M | re.S)[1]
        fr = []
        for g, i, t in re.findall(r"^\s*(\d+)\s*,\s*(\d+)\s*,\s*-?\d+\s*,\s*-?\d+\s*,\s*(-?\d+)", body, re.M):
            k = (int(g), int(i))
            r = "{}-{}".format(*k)
            im, (ax, ay) = ryu[k]
            im.convert("RGBA").resize((round(im.width * K), round(im.height * K)), Image.NEAREST).save(OUT / f"ryu-{r}.png")
            his[r] = [ax * K, ay * K]
            fr.append({"ryu": r, "her": "{}-{}".format(*SAME.get(k, k)), "t": int(t) if int(t) > 0 else 60})
        moves.append({"title": title, "frames": fr})
    cards = ""
    for name in USE:
        tries = [f for m in ("half", "more") for f in sorted((LF / f"last-fare-ikemen-set-3/{m}/{name}").glob("*_.png"))]
        Image.open(guides.PAGE / f"{name}-ryu.png").save(OUT / f"card-{name}.png")
        figs = ""
        for n, f in enumerate(tries, 1):
            Image.open(f).convert("RGB").resize((640, 640), Image.LANCZOS).save(OUT / f"card-{name}-{n}.webp", quality=88)
            figs += f'<figure data-s="{name}" data-n="{n}"><img src="card-{name}-{n}.webp"><figcaption>{n}</figcaption></figure>'
        cards += f'<h3>{NAMES[name]}</h3><div class="row"><figure class="ryu"><img src="card-{name}.png"><figcaption>Ryu</figcaption></figure><div class="grid">{figs}</div></div>'
    start = {"135-throw-wind-up": 1, "139-charge": 1, "136-throw-push": 4, "137-throw-return-charge": 4, "138-out-of-breath": 1}
    data = json.dumps({"moves": moves, "his": his, "where": where, "pick": start})
    (OUT / "index.html").write_text(HTML.replace("CARDS", cards).replace("DATA", data), encoding="utf-8")


HTML = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Ryu and Dalva, move by move</title>
<style>body{margin:0 auto;max-width:1500px;background:#17181c;color:#eee;font:16px/1.5 system-ui;padding:0 20px 40px}h1{font-size:24px;margin:14px 0 4px}h3{margin:22px 0 6px}
#top{position:sticky;top:0;background:#17181c;z-index:2;padding-bottom:10px;border-bottom:1px solid #444}canvas{width:100%;max-width:860px;display:block;border-radius:6px}
button{font:600 15px system-ui;padding:7px 14px;margin:0 6px 8px 0;border:0;border-radius:6px;background:#3a3c45;color:#eee;cursor:pointer}button.on{background:#ffd614;color:#111}
.row{display:grid;grid-template-columns:1fr 2fr;gap:12px;align-items:start}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}figure{margin:0;position:relative;border:3px solid transparent;border-radius:8px}
figure[data-s]{cursor:pointer}figure.on{border-color:#ffd614}figcaption{position:absolute;left:6px;top:4px;background:#000b;padding:0 8px;border-radius:5px;font-weight:600}img{width:100%;display:block;border-radius:5px}</style>
<div id="top"><h1>Ryu and Dalva, move by move</h1><div id="b"></div><canvas width="1160" height="470"></canvas></div>
<p>Click any of her cards: the animation uses it straight away. <button id="copy">Copy picks</button><span id="say"></span></p>CARDS<script>
const D=DATA,c=document.querySelector('canvas'),x=c.getContext('2d'),img={},get=s=>img[s]||(img[s]=Object.assign(new Image,{src:s}))
let m=0,i=0,left=0,slow=1,last=performance.now()
const pics=f=>[get('ryu-'+f.ryu+'.png'),get(f.her+'-'+D.pick[D.where[f.her].sheet]+'.webp')]
const load=()=>D.moves.forEach(v=>v.frames.forEach(pics))
const b=document.querySelector('#b'),bar=()=>{b.innerHTML='';D.moves.forEach((v,n)=>{const e=document.createElement('button');e.textContent=v.title;e.className=n==m?'on':'';e.onclick=()=>{m=n;i=0;left=0;bar()};b.append(e)})
const s=document.createElement('button');s.textContent='Slow motion';s.className=slow>1?'on':'';s.onclick=()=>{slow=slow>1?1:4;bar()};b.append(s)}
const mark=()=>document.querySelectorAll('figure[data-s]').forEach(f=>f.classList.toggle('on',D.pick[f.dataset.s]==f.dataset.n))
document.querySelectorAll('figure[data-s]').forEach(f=>f.onclick=()=>{D.pick[f.dataset.s]=+f.dataset.n;load();mark()})
document.querySelector('#copy').onclick=async()=>{const t=Object.entries(D.pick).map(([k,v])=>k+': '+v).join('\\n');try{await navigator.clipboard.writeText(t);document.querySelector('#say').textContent=' Copied'}catch{prompt('Copy these:',t)}}
function draw(now){left-=(now-last)*60/1000/slow;last=now;const F=D.moves[m].frames;if(left<-60)left=0;while(left<=0){i=(i+1)%F.length;left+=F[i].t}
const f=F[i],[r,h]=pics(f),w=D.where[f.her],a=D.his[f.ryu];x.fillStyle='#6b4a2a';x.fillRect(0,0,1160,470);x.fillStyle='#4a321c';x.fillRect(0,432,1160,38)
if(r.complete&&r.naturalWidth)x.drawImage(r,190-a[0],440-a[1]);if(h.complete&&h.naturalWidth)x.drawImage(h,770-w.x,440-w.y);requestAnimationFrame(draw)}
bar();load();mark();requestAnimationFrame(draw)</script>"""

if __name__ == "__main__":
    main()
