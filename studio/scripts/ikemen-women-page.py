"""The women in Marco's IKEMEN GO game, to choose who goes into Pulp Fight. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ikemen-women-page.py <game folder> <folder from ikemen-roster.py>
Writes studio/outputs/last-fare/pub-dalva/women/. The list below was made by eye from every character's stance.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "studio/outputs/last-fare/pub-dalva/women"
GROUPS = {  # folder -> where she is from
    "Already part of the plan": {"Dalva": "The Last Fare", "King": "King of Fighters, Art of Fighting"},
    "Street Fighter and other Capcom": {"Chun_Li": "Street Fighter", "cammy": "Street Fighter", "karin": "Street Fighter", "sakura": "Street Fighter",
        "Ingrid_SE": "Capcom Fighting", "DivinePoison": "Final Fight", "DivineJill": "Resident Evil", "morrigan": "Darkstalkers", "lei-lei": "Darkstalkers",
        "BBHood": "Darkstalkers"},
    "King of Fighters and other SNK": {"cvsmature": "King of Fighters", "Vice": "King of Fighters", "yuri": "Art of Fighting", "DivineMai": "Fatal Fury",
        "nakoruru": "Samurai Shodown"},
    "Mortal Kombat": {"UMK3_kitana": "", "UMK3_mileena": "", "UMK3_jade": "", "UMK3_skarlet": "", "UMK3_khameleon": "", "UMK3_Aurora": ""},
    "Tekken and other 3D fighters": {"DivineEliza": "Tekken", "DivineBlair": "Street Fighter EX"},
    "Guilty Gear and BlazBlue": {"baiken": "Guilty Gear", "Jam": "Guilty Gear", "may_xx": "Guilty Gear", "may": "Guilty Gear", "TOTSUGEKI": "Guilty Gear",
        "Kokonoe": "BlazBlue", "Mai": "BlazBlue", "Es": "BlazBlue"},
    "Original MUGEN characters and horror": {"akfgz": "Kung Fu Man's world", "ananzi": "", "noroko": "", "maxine": "", "Blaque": "", "Mei-Fang_R": "",
        "Ryuko-FA": "", "Sougetsu_Noah": "", "roomi": "Galaxy Fight"},
    "Melty Blood and other French-Bread": {"Ryougi_K": "Kara no Kyoukai", "VAkiha_K": "", "Hisui_Infinite_SE": "", "Kohaku_K": "", "MechHisui404_SE": "", "WLen_K": ""},
    "Anime, films and other games": {"G6_Nami": "One Piece", "G6_Robin": "One Piece", "Yang": "RWBY", "Ruby": "RWBY", "Yumi": "Senran Kagura", "Yoko": "Gurren Lagann",
        "Samus": "Metroid", "akane": "Ranma ½", "shampoo": "Ranma ½", "Asuna_SE": "Sword Art Online", "Yuuki_SE": "Sword Art Online", "Heart": "Arcana Heart",
        "Misaka": "Railgun", "Kuroko": "Railgun", "Homura_K": "Madoka Magica", "Haruhi Suzumiya": "", "Konata_SE": "Lucky Star", "rHinata": "Rival Schools", "Senna_K": "Bleach"},
}
NAMES = {"cvsmature": "Mature", "DivineMai": "Mai Shiranui", "Mai": "Mai Natsume", "Ryougi_K": "Shiki Ryougi", "TOTSUGEKI": "May (third version)", "may": "May (second version)",
         "may_xx": "May", "Blaque": "Blaque"}
NO_FACE = {"Ryougi_K", "G6_Nami", "G6_Robin", "Yoko", "Homura_K"}  # portraits whose palette ikemen_sff.py gets wrong
NOTES = {"cvsmature": "Her file calls her Kazuya by mistake", "Dalva": "Already in", "King": "Dalva's moves come from her"}


def main():
    game, roster = map(Path, sys.argv[1:])
    rows = {r["folder"].lower(): r for r in json.loads((roster / "roster.json").read_text(encoding="utf-8"))}
    OUT.mkdir(parents=True, exist_ok=True)
    body, total = "", 0
    for group, women in GROUPS.items():
        body += f"<h2>{html.escape(group)}</h2><div class='grid'>"
        for folder, origin in women.items():
            r = rows[folder.lower()]
            source = (game / "chars" / r["folder"] / r["definition"]).read_bytes().decode("utf-8", "replace")
            m = re.search(r"(?mi)^\s*localcoord\s*=\s*(\d+)", source)
            wide = int(m[1]) if m else 320
            w, h = r["stance"]
            im = Image.open(roster / f"{r['n']}-stance.webp")
            box = im.convert("RGBA").getbbox()
            tall = round((box[3] - box[1]) * 320 / wide)
            for kind in ("stance", "face"):
                if (roster / f"{r['n']}-{kind}.webp").exists():
                    shutil.copy(roster / f"{r['n']}-{kind}.webp", OUT / f"{r['n']}-{kind}.webp")
            face = f'<img class="face" src="{r["n"]}-face.webp">' if "face" in r and folder not in NO_FACE else ""
            facts = " · ".join(x for x in (origin, f"{r['drawings']} drawings", "" if r["listed"] else "not on your selection screen now", NOTES.get(folder, "")) if x)
            name = NAMES.get(folder, r["name"])
            body += (f'<article data-id="{html.escape(r["folder"])}" data-name="{html.escape(name)}"><div class="pics">{face}<img src="{r["n"]}-stance.webp"></div>'
                     f'<h3>{html.escape(name)}</h3><p>{html.escape(facts)}</p><div class="do"><button class="keep">Keep</button><button class="clone">Clone</button>'
                     f'<button class="no">No</button></div><input placeholder="Comment, or who to turn her into"></article>')
            total += 1
            print(f"{name:22} {r['folder']:20} {tall:4} px tall, {r['drawings']} drawings")
        body += "</div>"
    (OUT / "index.html").write_text(HTML.replace("TOTAL", str(total)).replace("BODY", body), encoding="utf-8")
    print(total, "women")


HTML = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Pulp Fight: choose the women</title>
<style>body{margin:0 auto;max-width:1500px;background:#17181c;color:#eee;font:16px/1.45 system-ui;padding:20px 20px 100px}h1{font-size:26px;margin:0}h2{font-size:21px;margin:34px 0 10px}h3{font-size:17px;margin:8px 10px 0}
p{max-width:70ch}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}article{border:3px solid #33353d;border-radius:8px;background:#22242a;overflow:hidden}
article p{margin:2px 10px 8px;font-size:14px;color:#b9bcc6}.pics{display:flex;gap:6px;height:210px;background:#565866;justify-content:center;align-items:flex-end;padding:8px}
.pics img{max-width:50%;height:100%;object-fit:contain;object-position:bottom;image-rendering:pixelated;min-width:0;flex:1}
.do{display:flex;gap:6px;padding:0 10px}button{font:600 14px system-ui;padding:7px 14px;border:0;border-radius:6px;background:#3a3c45;color:#eee;cursor:pointer;flex:1}
input{box-sizing:border-box;width:calc(100% - 20px);margin:8px 10px 10px;font:14px system-ui;padding:6px 8px;border:1px solid #555;border-radius:6px;background:#17181c;color:#eee}
article.keep{border-color:#3ecf6b}article.clone{border-color:#ffd614}article.no{border-color:#e5484d}article.no .pics{opacity:.3}.keep button.keep{background:#3ecf6b;color:#111}.clone button.clone{background:#ffd614;color:#111}.no button.no{background:#e5484d}
#bar{position:fixed;left:0;right:0;bottom:0;background:#26272d;padding:12px 20px;display:flex;gap:16px;align-items:center}#bar button{flex:none;background:#ffd614;color:#111;font-size:16px}#bar #only{background:#3a3c45;color:#eee}
body.only article:not(.keep):not(.clone){display:none}</style>
<h1>Pulp Fight: choose the women</h1><p>TOTAL women from your IKEMEN folder. <b>Keep</b>: she plays as she is. <b>Clone</b>: her moves become a new character of ours, as King's became Dalva's.
You can leave the rest blank. The drawings count includes effects: fewer means less to redraw for a clone. Your choices are remembered in this browser.</p>BODY
<div id="bar"><button id="copy">Copy choices</button><button id="only">Show only my choices</button><span></span></div><script>
const key='pulp-women',R=JSON.parse(localStorage[key]||'{}'),say=document.querySelector('#bar span'),A=[...document.querySelectorAll('article')]
const show=()=>{A.forEach(a=>{for(const v of['keep','clone','no'])a.classList.toggle(v,(R[a.dataset.id]||{}).v==v)});const n=v=>Object.values(R).filter(r=>r.v==v).length
say.textContent=n('keep')+' to keep, '+n('clone')+' to clone, '+n('no')+' no';localStorage[key]=JSON.stringify(R)}
A.forEach(a=>{const g=()=>R[a.dataset.id]||(R[a.dataset.id]={}),i=a.querySelector('input');i.value=(R[a.dataset.id]||{}).c||'';i.oninput=()=>{g().c=i.value;show()}
for(const v of['keep','clone','no'])a.querySelector('button.'+v).onclick=()=>{const r=g();r.v=r.v==v?'':v;show()}})
document.querySelector('#only').onclick=e=>{e.target.textContent=document.body.classList.toggle('only')?'Show everyone':'Show only my choices'}
document.querySelector('#copy').onclick=async()=>{const t=A.filter(a=>{const r=R[a.dataset.id]||{};return r.v||r.c}).map(a=>{const r=R[a.dataset.id];return a.dataset.name+' ('+a.dataset.id+') | '+(r.v||'-')+(r.c?' | '+r.c:'')}).join('\\n')
try{await navigator.clipboard.writeText(t);say.textContent='Copied'}catch{prompt('Copy this:',t)}};show()</script>"""

if __name__ == "__main__":
    main()
