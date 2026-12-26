"""Gives blank faces on Dalva's picked drawings the face of another picked drawing (runs locally, no GPU).

For each blank head it finds the good head whose cap, hair and jaw fit best (shift, turn, size), and copies only
the face below the visor. Writes studio/outputs/last-fare/ikemen-transplant/<frame>.png (116 px heads, for
ikemen-build.py) and heads.json.

Usage: python -X utf8 studio/scripts/ikemen-transplant.py
"""
import importlib.util
import json
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "studio/outputs/last-fare"
OUT = LF / "ikemen-transplant"
GOOD = """0-0 0-1 0-2 0-3 21-0 21-1 21-2 21-3 21-4 21-5 21-6 21-7 100-0 100-1 100-2 100-3 100-5 101-0 105-1 105-2 120-0 200-1 200-2 200-3
220-1 220-2 400-1 5040-20 5075-0 5010-10 5020-30 650-4 650-5 1201-11 1201-13 1201-14 181-3 181-5 800-0 205-0 205-4 41-1 41-2 41-3
5060-0 5040-10 5040-3 5120-0 600-1 220-4 5000-30""".split()
Z = 116
spec = importlib.util.spec_from_file_location("faces", ROOT / "studio/scripts/ikemen-faces.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)


@lru_cache(None)
def crop(frame, size=Z):
    x, y = F.head_of(frame)
    box = (int(x - size / 2), int(y - size / 2))
    return F.cell(frame).crop((*box, box[0] + size, box[1] + size)), [int(x - Z / 2), int(y - Z / 2)]


def skin(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (r > 150) & (r - g > 25) & (b > 60) & (g > b - 5) & (g - b < 90)


def fit(frame):
    target, box = crop(frame)
    t = np.array(target)
    small = np.array(target.resize((58, 58), Image.LANCZOS)).astype(np.float32)
    yy, xx = np.mgrid[0:58, 0:58]
    w = np.exp(-((xx - 29) ** 2 + (yy - 27) ** 2) / (2 * 15 ** 2)).astype(np.float32)[..., None]
    best = (1e18,)
    for good in GOOD:
        if good == frame:
            continue
        big = crop(good, 176)[0]
        for flip in (False, True):
            b = big.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else big
            for size in (0.94, 1.04):
                for turn in range(-40, 41, 10):
                    im = b.rotate(turn, Image.BILINEAR, fillcolor=(200, 200, 200)).resize((round(88 * size),) * 2, Image.LANCZOS)
                    a, m = np.array(im).astype(np.float32), (round(88 * size) - 58) // 2
                    for dy in range(-10, 11, 4):
                        for dx in range(-10, 11, 4):
                            if m + dy < 0 or m + dx < 0:
                                continue
                            c = a[m + dy:m + dy + 58, m + dx:m + dx + 58]
                            if c.shape != small.shape:
                                continue
                            e = float((np.abs(c - small) * w).sum()) * (1.06 if flip else 1)
                            if e < best[0]:
                                best = (e, good, flip, size, turn, dx, dy)
    e, good, flip, size, turn, dx, dy = best
    big = crop(good, 176)[0]
    if flip:
        big = big.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    fine = (1e18,)
    yy, xx = np.mgrid[0:Z, 0:Z]
    w = np.exp(-((xx - 58) ** 2 + (yy - 54) ** 2) / (2 * 26 ** 2)).astype(np.float32)[..., None]
    for s in (size - .04, size, size + .04):
        for r in (turn - 4, turn, turn + 4):
            n = round(176 * s)
            a, m = np.array(big.rotate(r, Image.BICUBIC, fillcolor=(200, 200, 200)).resize((n, n), Image.LANCZOS)).astype(np.float32), (n - Z) // 2
            for y in range(2 * dy - 4, 2 * dy + 5, 1):
                for x in range(2 * dx - 4, 2 * dx + 5, 1):
                    c = a[max(m + y, 0):, max(m + x, 0):][:Z, :Z]
                    if c.shape == t.shape:
                        q = float((np.abs(c - t) * w).sum())
                        if q < fine[0]:
                            fine = (q, c)
    src = fine[1].clip(0, 255).astype("uint8")
    # the face: skin of either head near the middle, with its holes (eyes, lips, nose) closed
    near = (xx - 58) ** 2 + (yy - 58) ** 2 < 36 ** 2
    face = Image.fromarray(((skin(src) & near) * 255).astype("uint8"))
    face = face.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(3))
    own = Image.fromarray((skin(t) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(9))
    mask = Image.fromarray(np.minimum(np.array(face), np.array(own))).filter(ImageFilter.GaussianBlur(0.8))
    # same skin tone as the drawing it goes into
    a, b = skin(src) & (np.array(mask) > 128), skin(t) & near
    s = src.astype(float)
    if a.sum() > 30 and b.sum() > 30:
        s = s * np.where(skin(src)[..., None], np.median(t[b], axis=0) / np.median(src[a], axis=0), 1)
    out = target.copy()
    out.paste(Image.fromarray(s.clip(0, 255).astype("uint8")), (0, 0), mask)
    out.save(OUT / f"{frame}.png")
    return frame, {"from": good, "flip": flip, "turn": turn, "box": box, "fit": round(fine[0] / w.sum() / 3, 1)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frames = list(json.loads((LF / "ikemen-faces/heads.json").read_text()))
    with ProcessPoolExecutor(6) as pool:
        done = dict(pool.map(fit, frames))
    (OUT / "heads.json").write_text(json.dumps(done, indent=1), encoding="utf-8")
    sheet = Image.new("RGB", (9 * 236, 4 * 124), (20, 20, 20))
    for i, f in enumerate(frames):
        print(f, done[f])
        sheet.paste(crop(f)[0], (i % 9 * 236, i // 9 * 124))
        sheet.paste(Image.open(OUT / f"{f}.png"), (i % 9 * 236 + 116, i // 9 * 124))
    sheet.save(OUT / "sheet.png")


if __name__ == "__main__":
    main()
