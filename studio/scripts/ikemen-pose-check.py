"""Compares each picture of an IKEMEN pose batch with the guide it was made from. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-pose-check.py <out.html> <batch.json> [<batch.json> ...]
The page groups the pictures by pose. Each detail (facing, face, arms ...) is marked good or bad by clicking;
"Copy results" gives the marks as text to paste into chat. Marks are kept in the browser.
Batches from ikemen-guides.py work too: a four-frame sheet is cut up, turned upright where needed and also played.
Overlap is the area shared by the two silhouettes over their joint area, best match within a small shift:
100% is King's exact outline. Dalva's jacket, hair and cap are bulkier than King's, so 100% isn't the goal.
The outline can't tell front from back: which way she faces has to be judged by eye.
Pictures made from a turned guide are turned back first. Also writes overlap.csv in each batch's folder.
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
N = 256


def outline(im):
    a = np.asarray(im.convert("RGB").resize((N, N), Image.BOX)).astype(int)
    edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    return np.abs(a - np.median(edge, axis=0)).max(axis=2) > 32


def overlap(a, b):
    best = 0
    for dy in range(-12, 13, 3):
        for dx in range(-12, 13, 3):
            c = np.roll(b, (dy, dx), (0, 1))
            best = max(best, (a & c).sum() / max(1, (a | c).sum()))
    return best


# which way King faces in each pose, read from her frames at full size
FACING = {
    "stance": "Body and face turned to the right, three-quarter view.",
    "kick": "Seen from the side, leaning back. Head low, face in profile to the right.",
    "crouch": "Body and face turned to the right, three-quarter view.",
    "tornado": "We see her BACK. Head in profile, looking left.",
    "lying": "On her back, chest and face UP, head hanging back at the left.",
    "handstand": "We see mostly her BACK. Head in profile, face on the left side of the head.",
    "headfall": "We see her BACK. Head in profile, face on the left side of the head.",
    "flip": "We see her BACK and side. Head turned away, face towards the right.",
    "flash": "Chest towards us, face towards us, upside down.",
}
DETAILS = ["Facing", "Face", "Arms and hands", "Legs", "Cap", "Hair", "Jacket", "Trousers", "Shoes", "Clean edges", "Same in every frame", "Movement"]
PAGE = """<!doctype html><meta charset="utf-8"><title>Dalva: hard poses</title><style>
body{background:#1e1e24;color:#eee;font:15px sans-serif;margin:0 24px 80px}h2{margin:34px 0 4px}p{color:#bbb;margin:4px 0 10px}
#bar{position:sticky;top:0;background:#1e1e24;padding:12px 0;border-bottom:1px solid #444;z-index:2;display:flex;gap:14px;align-items:center}
button{font:inherit;color:#eee;background:#33333d;border:1px solid #555;border-radius:6px;padding:5px 10px;cursor:pointer}
.r{display:flex;gap:14px;flex-wrap:wrap}.c{width:300px;background:#26262e;border-radius:8px;padding:8px;box-sizing:border-box}
.c.pick{outline:3px solid #4caf50}.c.no{opacity:.45}.c img{width:100%;border-radius:4px;display:block;margin-bottom:4px}.turn img{transform:rotate(180deg)}
.t{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}.t button{font-size:13px;padding:3px 8px}.good{background:#2e7d32}.bad{background:#b3261e}
.h{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}.h span{display:flex;gap:5px}.h button{font-size:13px;padding:3px 8px}
input{width:100%;box-sizing:border-box;margin-top:8px;background:#1e1e24;color:#eee;border:1px solid #555;border-radius:4px;padding:5px}
textarea{display:none;width:100%;height:160px;background:#111;color:#eee}</style>
<div id=bar><button id=copy>Copy results</button><span id=n></span><button id=clear>Clear all</button></div><textarea id=out></textarea>
<p>Click a detail once for good (green +), twice for bad (red -), three times to clear. Keep or Reject the whole picture.
Click a picture to open it full size. "Turn over" shows a row the other way up, which makes upside-down faces easier to judge.</p>
<div id=rows></div><script>
const ROWS=__ROWS__,D=__DETAILS__,KEY='__KEY__';let S={};try{S=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
const $=(t,p,x,c)=>{const e=document.createElement(t);if(x)e.textContent=x;if(c)e.className=c;p.append(e);return e};
const st=c=>S[c]||(S[c]={d:{},v:'',note:''});
function text(){const o=[];for(const r of ROWS)for(const i of r.items){const s=S[i.code];if(!s)continue;
 const g=D.filter(d=>s.d[d]==1),b=D.filter(d=>s.d[d]==-1);if(!g.length&&!b.length&&!s.v&&!s.note)continue;
 o.push(`${i.code} ${r.pose}${s.v?' ['+s.v+']':''}${g.length?' | good: '+g.join(', '):''}${b.length?' | bad: '+b.join(', '):''}${s.note?' | note: '+s.note:''}`)}return o}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}document.getElementById('n').textContent=text().length+' pictures marked'}
const all=document.getElementById('rows');
for(const r of ROWS){$('h2',all,r.pose);$('p',all,'King: '+r.facing);const b=$('button',all,'Turn over');const w=$('div',all,'','r');b.style.marginBottom='8px';b.onclick=()=>w.classList.toggle('turn');
 const k=$('div',w,'','c');const kh=$('div',k,'','h');$('b',kh,'King');$('img',k).src=r.king;if(r.kingplay)$('img',k).src=r.kingplay;
 for(const i of r.items){const c=$('div',w,'','c'),h=$('div',c,'','h');$('b',h,i.code);const v=$('span',h),im=$('img',c);im.src=i.src;im.loading='lazy';im.style.cursor='zoom-in';im.onclick=()=>open(i.src);if(i.play)$('img',c).src=i.play;
  const paint=[];for(const x of ['keep','reject']){const q=$('button',v,x=='keep'?'Keep':'Reject');q.onclick=()=>{const s=st(i.code);s.v=s.v==x?'':x;draw()};paint.push(()=>q.className=st(i.code).v==x?(x=='keep'?'good':'bad'):'')}
  const t=$('div',c,'','t');for(const d of D){const q=$('button',t,d);q.onclick=()=>{const s=st(i.code);s.d[d]=s.d[d]==1?-1:s.d[d]==-1?0:1;draw()};paint.push(()=>{const z=st(i.code).d[d];q.className=z==1?'good':z==-1?'bad':'';q.textContent=(z==1?'+ ':z==-1?'- ':'')+d})}
  const n=$('input',c);n.placeholder='Note (optional)';n.oninput=()=>{st(i.code).note=n.value.trim();save()};
  function draw(){paint.forEach(f=>f());n.value=st(i.code).note;c.className='c'+(st(i.code).v=='keep'?' pick':st(i.code).v=='reject'?' no':'');save()}draw()}}
document.getElementById('copy').onclick=async e=>{const t=text().join('\\n')||'Nothing marked yet',o=document.getElementById('out');o.value=t;o.style.display='block';o.select();
 try{await navigator.clipboard.writeText(t)}catch(x){document.execCommand('copy')}e.target.textContent='Copied';setTimeout(()=>e.target.textContent='Copy results',1500)};
document.getElementById('clear').onclick=()=>{if(confirm('Clear every mark?')){S={};save();location.reload()}};
</script>"""


def guides():
    """POSES and cell() from ikemen-guides.py (its name can't be imported directly)."""
    spec = importlib.util.spec_from_file_location("guides", Path(__file__).with_name("ikemen-guides.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cut(sheet, turn):
    """The four frames of a 2x2 sheet, upright, in order."""
    h = sheet.width // 2
    cells = [sheet.crop((n % 2 * h, n // 2 * h, n % 2 * h + h, n // 2 * h + h)) for n in range(4)]
    return [c.rotate(180) if turn else c for c in cells]


def join(cells, path):
    h = cells[0].width
    im = Image.new("RGB", (2 * h, 2 * h))
    for n, c in enumerate(cells):
        im.paste(c, (n % 2 * h, n // 2 * h))
    im.save(path)
    play = path.with_suffix(".webp")
    small = [c.resize((400, 400), Image.LANCZOS) for c in cells]
    small[0].save(play, save_all=True, append_images=small[1:], duration=180, loop=0, quality=85)
    return play


def sheet_rows(batch, src, up, letter, poses, rel):
    g = guides()
    for r, (name, c) in enumerate(batch["concepts"].items(), 1):
        pose, kind = name.rsplit("-", 1)
        frames, which, turn, facing = g.POSES[pose]
        ims = [Image.open(g.KING / f"{f}.png").convert("RGBA") for f in frames]
        k = min(4.4, *(470 / max(i.size) for i in ims))
        king = up / f"king-{name}.png"
        item = {"pose": f"{pose}, {'four frames' if kind == 'sheet' else 'one frame'}", "items": [], "king": rel(king),
                "facing": FACING[pose] if kind == "one" else "Compare each frame with King's, then watch it move."}
        if kind == "sheet":
            item["kingplay"] = rel(join([g.cell(i, k, 512) for i in ims], king))
        else:
            g.cell(ims[which], min(8, 900 / max(ims[which].size)), 1024).save(king)
        poses[name] = item
        k = 0
        for m in batch["models"]:
            for f in sorted((src / m / name).glob("*.png")):
                k += 1
                im, out = Image.open(f).convert("RGB"), up / f"{r:02}-{k}-{name}-{m}.png"
                card = {"code": f"{letter}{r}.{k}", "src": rel(out)}
                if kind == "sheet":
                    card["play"] = rel(join(cut(im, turn), out))
                else:
                    (im.rotate(180) if turn else im).save(out)
                item["items"].append(card)


def main():
    page = Path(sys.argv[1]).resolve()
    rel = lambda p: Path(p).resolve().relative_to(page.parent).as_posix()
    poses = {}
    for n, arg in enumerate(sys.argv[2:]):
        batch = json.loads(Path(arg).read_text())
        src = ROOT / "studio/outputs" / batch["name"]
        up = src / "upright"
        up.mkdir(exist_ok=True)
        if "guides-2/" in next(iter(batch["concepts"].values()))["reference"]:
            sheet_rows(batch, src, up, chr(ord("C") + n), poses, rel)
            continue
        rows = []
        for r, (name, c) in enumerate(batch["concepts"].items(), 1):
            pose = name.rsplit("-", 1)[0]
            king = (ROOT / c["reference"]).with_name(f"{pose}-king.png")
            row = poses.setdefault(pose, {"pose": pose, "facing": FACING.get(pose, ""), "king": rel(king), "items": []})
            base, k = outline(Image.open(king)), 0
            for m in batch["models"]:
                for f in sorted((src / m / name).glob("*.png")):
                    k += 1
                    im = Image.open(f).convert("RGB")
                    if name.endswith("-turned"):
                        im = im.rotate(180)
                    out = up / f"{r:02}-{k}-{name}-{m}.png"
                    im.save(out)
                    code = f"{chr(64 + n + 1) if n else ''}{r}.{k}"
                    rows.append([code, name, m, f"{overlap(base, outline(im)):.2f}"])
                    row["items"].append({"code": code, "src": rel(out)})
        with (src / "overlap.csv").open("w", newline="") as fh:
            csv.writer(fh).writerows([["code", "pose", "lora", "overlap"], *rows])
        for x in rows:
            print(*x)
    page.write_text(PAGE.replace("__ROWS__", json.dumps(list(poses.values()))).replace("__DETAILS__", json.dumps(DETAILS))
                    .replace("__KEY__", page.stem), encoding="utf-8")


if __name__ == "__main__":
    main()
