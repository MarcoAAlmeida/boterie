"""Makes a page with Dalva's fighter in darker suits, moving, to choose from. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-suits.py <Dalva folder>
Writes studio/outputs/last-fare/pub-dalva/index.html and one animation per suit and move.
Only the colours of the suit change; every drawing stays as it is.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs/last-fare/pub-dalva"
# her colours, from dark to light: the jacket and cap, and the trousers
JACKET = [(115, 95, 21), (187, 152, 18), (199, 166, 18), (216, 177, 17), (241, 206, 19), (251, 209, 14), (251, 215, 13), (252, 223, 13)]
TROUSERS = [(22, 27, 48), (23, 31, 64), (27, 37, 72), (30, 39, 74), (32, 44, 83), (37, 47, 86), (40, 51, 94), (45, 58, 104)]
BLACK = [(12, 12, 16), (18, 18, 23), (22, 22, 28), (25, 25, 31), (30, 30, 37), (34, 34, 41), (39, 39, 47), (47, 47, 56)]
# name: (what it is, jacket from its shadow to its light, trousers or None to keep the navy)
SUITS = {
    "now": ("Dalva today", None, None),
    "A": ("Charcoal, black trousers", ((30, 31, 37), (78, 80, 90)), BLACK),
    "B": ("Oxblood, black trousers", ((44, 10, 16), (118, 24, 36)), BLACK),
    "C": ("Bottle green, black trousers", ((10, 36, 28), (26, 82, 60)), BLACK),
    "D": ("Old gold, black trousers", ((52, 36, 12), (134, 93, 22)), BLACK),
    "E": ("Midnight blue, black trousers", ((14, 22, 50), (38, 56, 112)), BLACK),
    "F": ("Plum, black trousers", ((32, 14, 42), (82, 38, 98)), BLACK),
    "G": ("Khaki, khaki trousers", ((92, 78, 48), (190, 170, 122)), ((84, 72, 46), (158, 139, 96))),
    "H": ("Bright pink, pink trousers", ((150, 16, 88), (255, 74, 164)), ((128, 12, 76), (226, 48, 138))),
    "I": ("Bright pink, black trousers", ((150, 16, 88), (255, 74, 164)), BLACK),
}
MOVES = {"Stance": 0, "Heavy punch": 220, "Mirage Kick": 1400, "Tornado Kick": 1300, "Entrance": 190}


def swap(suit):
    """{her colour: the suit's colour}"""
    _, jacket, trousers = SUITS[suit]
    out = {}
    if jacket:
        lum = np.array([np.dot(c, (.3, .59, .11)) for c in JACKET])
        for c, t in zip(JACKET, (lum - lum[0]) / (lum[-1] - lum[0])):
            out[c] = tuple(round(a + (b - a) * t) for a, b in zip(*jacket))
    if trousers and len(trousers) == 2:  # from its shadow to its light
        trousers = [tuple(round(a + (b - a) * i / 7) for a, b in zip(*trousers)) for i in range(8)]
    if trousers:
        out.update(zip(TROUSERS, trousers))
    return out


def recolour(im, table):
    a = np.array(im)
    key = a[..., 0].astype(int) << 16 | a[..., 1].astype(int) << 8 | a[..., 2]
    out = a.copy()
    for old, new in table.items():
        out[key == (old[0] << 16 | old[1] << 8 | old[2]), :3] = new
    return Image.fromarray(out)


def main():
    folder = Path(sys.argv[1])
    air = (folder / "Anim.air").read_bytes().decode("latin-1")
    acts = {}
    for name, n in MOVES.items():
        body = re.search(rf"^\[Begin Action {n}\][^\n]*\n(.*?)(?=^\[Begin|\Z)", air, re.M | re.S)[1]
        acts[name] = [((int(g), int(i)), int(x), int(y), int(t), f) for g, i, x, y, t, f in
                      re.findall(r"^\s*(\d+)\s*,\s*(\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*(?:,\s*([HV]*))?", body, re.M)]
    sprites = ikemen_sff.read(folder / "Sprite.sff", {k for a in acts.values() for k, *_ in a})
    OUT.mkdir(parents=True, exist_ok=True)
    cells, scale = [], .62
    for suit, (title, *_) in SUITS.items():
        table, pics = swap(suit), {}
        for k, (im, axis) in sprites.items():
            pics[k] = (recolour(im, table), axis)
        row = ""
        for name, act in acts.items():
            frames, ticks = [], []
            boxes = [(x / .27 - sprites[k][1][0], y / .27 - sprites[k][1][1], *sprites[k][0].size) for k, x, y, _, _ in act]
            x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
            w, h = max(b[0] + b[2] for b in boxes) - x0, max(b[1] + b[3] for b in boxes) - y0
            for (k, _, _, t, _), b in zip(act, boxes):
                f = Image.new("RGBA", (int(w) + 1, int(h) + 1))
                f.paste(pics[k][0], (round(b[0] - x0), round(b[1] - y0)))
                frames.append(f.resize((round(f.width * scale), round(f.height * scale)), Image.LANCZOS))
                ticks.append(round((t if t > 0 else 40) * 1000 / 60))
            file = f"{suit}-{name.split()[0].lower()}.webp"
            frames[0].save(OUT / file, save_all=True, append_images=frames[1:], duration=ticks, loop=0, quality=88, disposal=2, method=2)
            row += f'<figure><img src="{file}"><figcaption>{name}</figcaption></figure>'
        cells.append(f'<section><h2>{suit if suit != "now" else ""} {title}</h2><div class="row">{row}</div></section>')
        print(suit, title)
    (OUT / "index.html").write_text(PAGE.replace("ROWS", "".join(cells)), encoding="utf-8")


PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Pub Dalva: suits</title>
<style>body{margin:0;background:#17181c;color:#eee;font:16px system-ui;padding:20px}h1{font-size:24px;margin:0 0 6px}h2{font-size:18px;margin:26px 0 6px}
.row{display:flex;gap:10px;overflow-x:auto;align-items:flex-end;padding:14px;border-radius:8px;background:var(--b,#6b4a2a)}figure{margin:0;flex:none;text-align:center}
img{height:270px;display:block}figcaption{font-size:13px;margin-top:6px;color:#fff;text-shadow:0 0 3px #000}
button{font:inherit;padding:8px 14px;margin:8px 8px 0 0;border:1px solid #666;border-radius:6px;background:#2a2c33;color:#eee;cursor:pointer}</style>
<h1>Pub Dalva: a darker suit</h1><p>Only the colours change. Try each on a different background, because dark suits can get lost at night.</p>
<button onclick="b('#6b4a2a')">Pub wood</button><button onclick="b('#1c2233')">Night street</button><button onclick="b('#9fb4c4')">Daylight</button>
ROWS<script>function b(c){document.body.style.setProperty('--b',c)}</script>"""

if __name__ == "__main__":
    main()
