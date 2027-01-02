"""Cuts the sheets of ryo-all.py into single drawings that play in place, for the studio page and the build. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ryo-all-cut.py [sheet ...]        all sheets that have arrived, or some
       python -X utf8 studio/scripts/ryo-all-cut.py --test             cuts the guides themselves: every fit must be close to 1
Reads outputs/last-fare/ryo-all-<shape>/words/<sheet>/*.png and ryo-guides/all/layout.json. Writes outputs/last-fare/ryo-all-cut/words/frame-<n>/words_0000<try>_.png and
ryo-guides/ryo-all/frames.json; <n> is the drawing's place in full-run.json's "draw", so it never changes. A figure that stands is moved so that its feet are where Ryu's are,
one that crouches or lies so that it touches the ground there; one in the air goes where it covers him best.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
e = import_module("estela-all-cut")
LF, PAD, BG = ROOT / "studio/outputs/last-fare", e.PAD, (200, 200, 200)


def sheet(job):
    name, o, file, t, number, out = job
    (cw, ch), cols, s = o["cell"], o["cols"], o["scale"]
    guide = e.shape(Image.open(o.get("guide") or LF / f"ryo-guides/all/{name}.png"))
    a, pieces = e.cut(Image.open(file))
    owner, joined = np.full(guide.shape, -1, np.int16), 0
    for y, x in pieces:
        if len(y) < 60:
            continue
        at = y // ch * cols + x // cw
        n = np.bincount(at)
        touch = (n > .25 * n.sum()).sum() > 1
        joined += touch
        owner[y, x] = at if touch else n.argmax()
    fits, frames = [], {}
    for i, c in enumerate(o["cells"]):
        if c.get("filler"):
            continue
        k = tuple(c["sprite"])
        x0, y0, size = i % cols * cw - PAD, i // cols * ch - PAD, (ch + 2 * PAD, cw + 2 * PAD)
        mine, his, rgb = np.zeros(size, bool), np.zeros(size, bool), np.zeros((*size, 3), np.uint8)
        H, W = guide.shape
        sy, sx = slice(max(0, y0), min(H, y0 + size[0])), slice(max(0, x0), min(W, x0 + size[1]))
        to = slice(sy.start - y0, sy.stop - y0), slice(sx.start - x0, sx.stop - x0)
        mine[to], rgb[to] = owner[sy, sx] == i, a[sy, sx]
        his[PAD:-PAD, PAD:-PAD] = guide[y0 + PAD:y0 + PAD + ch, x0 + PAD:x0 + PAD + cw]
        axis = c["axis"][0] - x0, c["axis"][1] - y0
        frames[number[k]] = {"sprite": k, "scale": s, "axis": [round(v, 1) for v in axis]}
        if mine.sum() < 500:
            fits.append((0.0, k, 0, 0))
            continue
        dx, dy = e.best(mine, his)
        g, h = e.feet(mine), e.feet(his)
        ground = abs(h[2] - axis[1]) < 7 * s
        if ground:
            dy = h[2] - g[2]
            if his.any(1).sum() > 55 * s and abs((h[1] - h[0]) - (g[1] - g[0])) < 8 * s:
                mid = round((h[0] + h[1] - g[0] - g[1]) / 2)
                if e.fit(e.moved(mine, mid, dy), his) > e.fit(e.moved(mine, dx, dy), his) - .05:
                    dx = mid
        fits.append((round(e.fit(e.moved(mine, dx, dy), his), 2), k, dx, dy))
        rgb[~mine] = 0
        soft = np.array(Image.fromarray((mine * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6)))
        pic = Image.fromarray(e.moved(np.dstack([rgb, soft]), dx, dy), "RGBA")
        if "STUDIO_RGBA" in os.environ:  # for the build: the same drawing with its transparent edge
            pic.save(Path(os.environ["STUDIO_RGBA"]) / f"{file.parent.parent.parent.name}_{name}_{k[0]}-{k[1]}_{t}.png")
        flat = Image.new("RGB", pic.size, BG)
        flat.paste(pic, (0, 0), pic)
        f = out / f"words/frame-{number[k]}/words_{t:05}_.png"
        f.parent.mkdir(parents=True, exist_ok=True)
        flat.save(f)
    return name, t, joined, fits, frames


def main():
    test, only = "--test" in sys.argv, [a for a in sys.argv[1:] if a[0] != "-"]
    layout = json.loads((LF / "ryo-guides/all/layout.json").read_text("utf-8"))
    draw = json.loads((ROOT / "studio/characters/ryo/ikemen/full-run.json").read_text("utf-8"))["draw"]
    number = {tuple(map(int, k.split("-"))): i for i, k in enumerate(draw, 1)}
    out, jobs = LF / ("ryo-all-cut-test" if test else "ryo-all-cut"), []
    for name, o in layout.items():
        files = [LF / f"ryo-guides/all/{name}.png"] if test else sorted(LF.glob(f"ryo-all-*/words/{name}/*.png"))
        jobs += [(name, o, f, 1 if test else int(f.stem.strip("_").split("_")[-1]), number, out) for f in files if not only or name in only]
    frames, low, every = {}, [], {}
    with ProcessPoolExecutor(3) as pool:
        for name, t, joined, fits, some in pool.map(sheet, jobs):
            frames |= some
            for f in fits:
                every.setdefault(number[f[1]], {})[t] = f[0]
            low += [(f[0], f[1], t) for f in fits if f[0] < .5]
            if not test or joined or min(fits)[0] < .9:
                print(f"{name:9} try {t} fit {np.mean([f[0] for f in fits]):.2f} lowest {min(fits)[:2]} most moved {max(max(abs(f[2]), abs(f[3])) for f in fits)} px", f"JOINED {joined}" if joined else "")
    if not test:   # how well each drawing's outline matches Ryu's: fits.json, and the ones to look at first
        file = out / "fits.json"
        old = json.loads(file.read_text("utf-8")) if file.exists() else {}
        old |= {str(k): v for k, v in every.items()}
        file.write_text(json.dumps(old) + "\n", "utf-8")
        print("furthest from Ryu's outline (best try):", sorted((max(v.values()), int(k)) for k, v in old.items())[:16])
    to = LF / ("ryo-guides/ryo-all-test" if test else "ryo-guides/ryo-all")
    to.mkdir(parents=True, exist_ok=True)
    if not only:
        (to / "frames.json").write_text(json.dumps(frames) + "\n", "utf-8")
    print(len(frames), "of", len(draw), "drawings from", len(jobs), "pictures; poor fits:", low[:40])


if __name__ == "__main__":
    main()
