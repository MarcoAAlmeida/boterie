"""The results page of the throw and warehouse kata session: every try, to click and copy. Runs locally, no GPU.
Usage: python studio/scripts/throw-results-page.py   (again whenever new pictures or films arrive)"""
import json
from pathlib import Path

from PIL import Image

LF = Path(__file__).resolve().parents[1] / "outputs/last-fare"
OUT = LF / "pub-dalva/results"


def small(f, width):
    to = OUT / (f"{f.parents[2].name}-{f.parent.parent.name}-{width}-{f.stem}.webp")
    if not to.exists() or to.stat().st_mtime < f.stat().st_mtime:
        im = Image.open(f).convert("RGB")
        im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(to, quality=88)
    return to.name


def card(name, n, inner):
    return (f'<figure data-id="{name}: {n}">{inner}<figcaption>{n}</figcaption><div class="do"><button class="ok">Approve</button><button class="no">Reject</button>'
            '<input placeholder="Comment"></div></figure>')


def row(name, title, files, width, wide, first=""):
    """files: (number, path) pairs"""
    cells = "".join(card(name, n, f'<a href="{small(f, width)}" target="_blank"><img loading="lazy" src="{small(f, width)}"></a>') for n, f in files)
    return f'<h3>{title}</h3><div class="{"wide" if wide else "four"}">{first}{cells}</div>' if cells else ""


def tries(pattern):
    return list(enumerate(sorted(LF.glob(pattern)), 1))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    parts = []
    films = "".join(f'<div class="film"><h3>{f.stem.replace("-", " ").capitalize()}</h3>' + card(f"clip-{f.stem}", 1, f'<video src="{f.name}" controls loop muted autoplay '
                    'playsinline></video>') + "</div>" for f in sorted(OUT.glob("*.mp4")))
    parts.append(("clips", "Clips", films))
    rooms = (("a-moonlight", "Moonlight"), ("b-taxi", "Taxi"), ("c-dawn", "Dawn"))
    hands = "".join(row(f"final-hands-{p}", t, [(1, LF / f"hadouken-hands/{p}-done.png")], 1392, True) for p, t in (
        ("sheet", "Finished: the throwing card for the game"), *((p, f"Finished: {t}, your throw picture") for p, t in rooms)) if (LF / f"hadouken-hands/{p}-done.png").exists())
    failed = ""
    for folder, key, note in (("last-fare-hadouken-hands-2", "second-hands", " (second attempt)"), ("last-fare-hadouken-hands", "first-hands", " (first attempt)")):
        for p, t in (("sheet", "For the game: your throwing card with new hands"), *((p, f"{t}: your throw picture with new hands") for p, t in rooms)):
            failed += row(f"{key}-{p}", t + note, tries(f"{folder}/*/{p}/*_.png"), 1024 if p == "sheet" else 1392, True)
    parts.append(("hands", "The new hands (finished)", '<p><a href="../hands/">See them large, next to Ryu</a></p>' + hands))
    kata = ""
    for place, title in rooms:
        for shot in ("1-stance", "2-charge", "3-throw"):
            kata += row(f"{place}-{shot}", f"{title}: {shot[2:]}", tries(f"last-fare-kata-4/*/{place}-{shot}/*_.png"), 1392, True)
            kata += row(f"redrawn-{place}-{shot}", f"{title}: {shot[2:]}, redrawn in the unchanged room", tries(f"last-fare-kata-4b/*/{place}-{shot}/*_.png"), 1392, True)
    parts.append(("kata", "The kata", kata))
    poses = ""
    for sheet, title in (("139-charge", "Charging, second round"), ("136-throw-push", "Throwing"), ("137-throw-return-charge", "Coming back to guard"),
                         ("138-out-of-breath", "Out of breath"), ("135-throw-wind-up", "Start (only the first pose is used)")):
        fs = [(i + 4 * (m == "more"), f) for m in ("half", "more") for i, f in tries(f"last-fare-ikemen-set-3/{m}/{sheet}/*_.png")]
        ryu = f'<figure class="ryu"><img src="../moves/card-{sheet}.png"><figcaption>Ryu</figcaption></figure>'
        poses += row(sheet, title, fs, 1024, False, ryu)
    parts.append(("poses", "Poses for the game", '<p><a href="../moves/">See them move next to Ryu</a></p>' + poses))
    parts.append(("rooms", "The empty warehouses", "".join(row(f"room-{p}", t, tries(f"last-fare-kata-4-plates/*/{p}/*_.png"), 1392, True) for p, t in rooms)))
    parts.append(("failed", "My failed attempts at the hands (ignore)", failed))
    parts = [p for p in parts if p[2]]
    picks = LF.parents[1] / "characters/nina/ikemen/picks-3.txt"
    body = "".join(f'<h2 id="{a}">{b}</h2>{c}' for a, b, c in parts)
    links = "".join(f'<a href="#{a}">{b}</a>' for a, b, _ in parts)
    (OUT / "index.html").write_text(HTML.replace("BODY", body).replace("LINKS", links).replace("PICKS", json.dumps(picks.read_text(encoding="utf-8").split("\n"))), encoding="utf-8")


HTML = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Dalva's throw: review</title>
<style>html{scroll-padding-top:60px}body{margin:0 auto;max-width:1500px;background:#17181c;color:#eee;font:16px/1.5 system-ui;padding:20px 20px 90px}h1{font-size:26px;margin:0}h2{font-size:22px;margin:36px 0 4px}
h3{font-size:16px;margin:18px 0 6px}a{color:#8cf}nav{position:sticky;top:0;background:#17181c;padding:10px 0;z-index:2;display:flex;gap:18px;flex-wrap:wrap;border-bottom:1px solid #444}
figure{margin:0;position:relative;border:3px solid #33353d;border-radius:8px;background:#22242a}figure.ok{border-color:#3ecf6b}figure.no{border-color:#e5484d}figure.no img{opacity:.35}
figcaption{position:absolute;left:8px;top:6px;background:#000b;padding:0 9px;border-radius:5px;font-weight:600}img,video{width:100%;display:block;border-radius:5px 5px 0 0}
.four{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.wide{display:grid;grid-template-columns:1fr 1fr;gap:8px}.do{display:flex;gap:6px;padding:6px;flex-wrap:wrap}
button{font:600 14px system-ui;padding:6px 11px;border:0;border-radius:6px;background:#3a3c45;color:#eee;cursor:pointer}.ok .ok{background:#3ecf6b;color:#111}.no .no{background:#e5484d}
input{flex:1;min-width:110px;font:14px system-ui;padding:5px 8px;border:1px solid #555;border-radius:6px;background:#17181c;color:#eee}
#bar{position:fixed;left:0;right:0;bottom:0;background:#26272d;padding:12px 20px;display:flex;gap:16px;align-items:center;z-index:3}#bar button{background:#ffd614;color:#111;font-size:16px}</style>
<h1>Dalva's throw and the warehouse kata</h1><p>Approve, reject or comment, then copy your review and paste it to me. It is remembered in this browser. Click a picture to see it large.</p><nav>LINKS</nav>BODY
<div id="bar"><button>Copy review</button><span></span></div><script>
const key='throw-review',R=JSON.parse(localStorage[key]||'null')||Object.fromEntries(PICKS.filter(x=>x).map(x=>[x,{v:'ok'}])),say=document.querySelector('#bar span'),F=[...document.querySelectorAll('figure[data-id]')]
const show=()=>{F.forEach(f=>{const r=R[f.dataset.id]||{};f.classList.toggle('ok',r.v=='ok');f.classList.toggle('no',r.v=='no')});const n=v=>Object.values(R).filter(r=>r.v==v).length
say.textContent=n('ok')+' approved, '+n('no')+' rejected, '+Object.values(R).filter(r=>r.c).length+' comments';localStorage[key]=JSON.stringify(R)}
F.forEach(f=>{const id=f.dataset.id,g=()=>R[id]||(R[id]={}),i=f.querySelector('input');i.value=(R[id]||{}).c||'';i.oninput=()=>{g().c=i.value;show()}
for(const v of['ok','no'])f.querySelector('button.'+v).onclick=()=>{const r=g();r.v=r.v==v?'':v;show()}})
document.querySelector('#bar button').onclick=async()=>{const t=Object.entries(R).filter(([,r])=>r.v||r.c).map(([k,r])=>k+' | '+({ok:'approved',no:'rejected'}[r.v]||'-')+(r.c?' | '+r.c:'')).sort().join('\\n')
try{await navigator.clipboard.writeText(t);say.textContent='Copied'}catch{prompt('Copy this:',t)}};show()</script>"""

if __name__ == "__main__":
    main()
