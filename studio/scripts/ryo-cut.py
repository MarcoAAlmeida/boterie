"""Cuts the sheets of ryo-moves.py into single drawings that play in place, for the studio page. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ryo-cut.py <batch prefix> <model>       e.g. ryo-9-words words
Reads outputs/last-fare/<prefix>-{2,3}/<model>/<sheet>/*.png and ryo-guides/moves/layout.json. Writes outputs/last-fare/<prefix>-cut/<model>/frame-<n>/<model>_0000<try>_.png
and ryo-guides/<prefix>/frames.json. A figure that stands is moved so that its feet are where Ryu's are; the others go where they cover him best.
"""
import json
import os
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
e = import_module("estela-all-cut")
LF, PAD, BG = ROOT / "studio/outputs/last-fare", e.PAD, (200, 200, 200)


def main():
    prefix, model = sys.argv[1:3]
    layout = json.loads((LF / "ryo-guides/moves/layout.json").read_text("utf-8"))
    number, frames = {}, {}
    for o in layout.values():
        for c in o["cells"]:
            k = tuple(c["sprite"])
            if k not in number:
                number[k] = len(number) + 1
    for name, o in layout.items():
        (cw, ch), cols, s = o["cell"], o["cols"], o["scale"]
        guide = e.shape(Image.open(LF / f"ryo-guides/moves/{name}.png"))
        for file in sorted((LF / f"{prefix}-{o['rows']}/{model}/{name}").glob("*.png")):
            t = int(file.stem.strip("_").split("_")[-1])
            a, pieces = e.cut(Image.open(file))
            owner, joined = np.full(guide.shape, -1, np.int16), 0
            for y, x in pieces:
                if len(y) < 60:
                    continue
                at = y // ch * cols + x // cw
                n = np.bincount(at)
                joined += (n > .25 * n.sum()).sum() > 1
                owner[y, x] = n.argmax()
            fits, done = [], set()
            for i, c in enumerate(o["cells"]):
                k = tuple(c["sprite"])
                if k in done or (name != "stance" and k[0] == 0):  # fillers
                    continue
                done.add(k)
                x0, y0, size = i % cols * cw - PAD, i // cols * ch - PAD, (ch + 2 * PAD, cw + 2 * PAD)
                mine, his, rgb = np.zeros(size, bool), np.zeros(size, bool), np.zeros((*size, 3), np.uint8)
                H, W = guide.shape
                sy, sx = slice(max(0, y0), min(H, y0 + size[0])), slice(max(0, x0), min(W, x0 + size[1]))
                to = slice(sy.start - y0, sy.stop - y0), slice(sx.start - x0, sx.stop - x0)
                mine[to], rgb[to] = owner[sy, sx] == i, a[sy, sx]
                his[PAD:-PAD, PAD:-PAD] = guide[y0 + PAD:y0 + PAD + ch, x0 + PAD:x0 + PAD + cw]
                axis = c["axis"][0] - x0, c["axis"][1] - y0
                dx, dy = e.best(mine, his)
                g, h = e.feet(mine), e.feet(his)
                dy = h[2] - g[2]  # every drawing of this test stands on the ground
                if abs((h[1] - h[0]) - (g[1] - g[0])) < 8 * s:
                    mid = round((h[0] + h[1] - g[0] - g[1]) / 2)
                    if e.fit(e.moved(mine, mid, dy), his) > e.fit(e.moved(mine, dx, dy), his) - .05:
                        dx = mid
                fits.append((round(e.fit(e.moved(mine, dx, dy), his), 2), k[1], dx, dy))
                rgb[~mine] = 0
                soft = np.array(Image.fromarray((mine * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6)))
                pic = Image.fromarray(e.moved(np.dstack([rgb, soft]), dx, dy), "RGBA")
                if "STUDIO_RGBA" in os.environ:  # for the build: the same drawing with its transparent edge
                    pic.save(Path(os.environ["STUDIO_RGBA"]) / f"{file.parent.parent.parent.name}_{name}_{k[0]}-{k[1]}_{t}.png")
                flat = Image.new("RGB", pic.size, BG)
                flat.paste(pic, (0, 0), pic)
                f = LF / f"{prefix}-cut/{model}/frame-{number[k]}/{model}_{t:05}_.png"
                f.parent.mkdir(parents=True, exist_ok=True)
                flat.save(f)
                frames[number[k]] = {"sprite": k, "scale": s, "axis": [round(v, 1) for v in axis]}
            print(f"{name:11} try {t} fit {np.mean([f[0] for f in fits]):.2f} lowest {min(fits)[:2]} most moved {max(max(abs(f[2]), abs(f[3])) for f in fits)} px", f"JOINED {joined}" if joined else "")
    out = LF / f"ryo-guides/{prefix}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "frames.json").write_text(json.dumps(frames) + "\n", "utf-8")
    (out / "names.json").write_text(json.dumps({"0": "Stance", "1000": "Hadouken", "805": "Seoi Nage"}) + "\n", "utf-8")
    print(len(frames), "drawings")


if __name__ == "__main__":
    main()
