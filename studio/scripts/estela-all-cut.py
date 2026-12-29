"""Cuts the sheets of estela-all.py into single drawings that play in place. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/estela-all-cut.py <out folder> [picks] [sheet ...]     picks: only the chosen tries, picks.json
Reads estela-all-guides/layout.json and the pictures in estela-all-??/<model>/<sheet>/ (of the walk, s21, only the second round). Writes <out>/<try>/<sprite>.png (transparent; the
drawing's cell plus PAD on every side) and <out>/scores/<sheet>.json. A figure that stands is moved so that its feet are on the ground where
Mature's are; the others go where they cover hers best. "fit" is how much of the two shapes is common, 1 is all of it.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
parts = import_module("ikemen-build").parts
LF, PAD, FAR = ROOT / "studio/outputs/last-fare", 60, 40
BLUE = (83, 143, 168)  # the dress in the accepted stance; every sheet is brought to it


def cut(im):
    """The painting without its ground, and its connected pieces, biggest first."""
    a = np.array(im.convert("RGB")).astype(int)
    ground = np.median(a[14:30].reshape(-1, 3), axis=0)
    a[:8], a[-8:], a[:, :8], a[:, -8:] = ground, ground, ground, ground  # the model's thin dark line along the edges
    grey = (np.abs(a - ground).max(-1) < 26) & (a.max(-1) - a.min(-1) < 18)
    solid = ~grey
    for i, p in enumerate(parts(grey)):
        if i and (len(p[0]) < 12 or np.abs(np.median(a[p], axis=0) - ground).max() > 8):  # shine, earrings, buckle: not the ground seen through a gap
            solid[p] = True
    return a.astype(np.uint8), parts(solid)


def number(file):
    """The try; the second fixes are tries 5 to 8."""
    return str(int(Path(file).stem.strip("_")[-1]) + (4 if Path(file).parent.parent.name == "fix" else 0))


def shape(guide):
    return np.abs(np.array(guide.convert("RGB")).astype(int) - 200).max(-1) > 30


def fit(a, b):
    return float((a & b).sum() / max(1, (a | b).sum()))


def best(mine, hers):
    """The move of at most FAR pixels that makes the two shapes cover each other best."""
    f = np.fft.rfft2
    c = np.fft.irfft2(f(hers.astype(float)) * np.conj(f(mine.astype(float))), hers.shape)
    ys = xs = np.r_[0:FAR + 1, -FAR:0]
    c = c[np.ix_(ys, xs)]
    y, x = np.unravel_index(c.argmax(), c.shape)
    return int(xs[x]), int(ys[y])


def moved(k, dx, dy):
    out = np.zeros_like(k)
    h, w = k.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = k[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return out


def feet(k):
    """Outer ends of what stands on the ground, and the ground."""
    ys = np.nonzero(k.sum(1) > 3)[0]
    xs = np.nonzero(k[ys[-1] - round((ys[-1] - ys[0]) * .05):ys[-1] + 1].any(0))[0]
    return int(xs[0]), int(xs[-1]), int(ys[-1])


def sheet(job):
    name, o, file, out = job
    a, pieces = cut(Image.open(file))
    guide = shape(Image.open(LF / f"estela-all-guides/{name}.png"))
    (cw, ch), cols, scale = o["cell"], o["cols"], o["scale"]
    owner = np.full(guide.shape, -1, np.int16)
    joined = 0
    for y, x in pieces:
        if len(y) < 60:
            continue
        at = y // ch * cols + x // cw
        n = np.bincount(at, minlength=o["figures"])
        if (n > .25 * n.sum()).sum() > 1:  # two figures touch
            joined += 1
            owner[y, x] = at
        else:
            owner[y, x] = n.argmax()
    low = np.arange(a.shape[0])[:, None] % ch > .5 * ch if name == "s1101-0" else True  # there the arm's blue trail is over her head: measure the skirt
    p = a[(owner >= 0) & low].astype(int)
    dress = p[(p[:, 2] > p[:, 0] + 40) & (p[:, 2] > 90)]
    middle = np.median(dress, axis=0)
    light = np.clip(BLUE[1] / middle[1], .88, 1.12)
    tint = np.clip(np.array(BLUE) / (middle * light), .75, 1.3)
    f = a.astype(np.float32)
    of_dress = np.clip((f[..., 2] - f[..., 0] - 15) / 40, 0, 1)[..., None]  # skin and hair keep their colour
    a = np.clip(f * light * (1 + of_dress * (tint.astype(np.float32) - 1)), 0, 255).astype(np.uint8)
    t, report = number(file), []
    for i, c in enumerate(o["cells"]):
        x0, y0 = i % cols * cw - PAD, i // cols * ch - PAD
        size = (ch + 2 * PAD, cw + 2 * PAD)
        mine, hers, rgb = np.zeros(size, bool), np.zeros(size, bool), np.zeros((*size, 3), np.uint8)
        H, W = guide.shape
        sy, sx = slice(max(0, y0), min(H, y0 + size[0])), slice(max(0, x0), min(W, x0 + size[1]))
        to = slice(sy.start - y0, sy.stop - y0), slice(sx.start - x0, sx.stop - x0)
        mine[to] = owner[sy, sx] == i
        rgb[to] = a[sy, sx]
        hers[PAD:-PAD, PAD:-PAD] = guide[y0 + PAD:y0 + PAD + ch, x0 + PAD:x0 + PAD + cw]
        axis = (c["axis"][0] - x0, c["axis"][1] - y0)
        line = {"n": c["n"], "sprite": c["sprite"], "scale": scale, "axis": [round(v, 1) for v in axis]}
        if mine.sum() < 500:
            report.append({**line, "fit": 0})
            continue
        dx, dy = best(mine, hers)
        g, h = feet(mine), feet(hers)
        stands = abs(h[2] - axis[1]) < 7 * scale and hers.any(1).sum() > 55 * scale
        if stands:
            dy = h[2] - g[2]
            if abs((h[1] - h[0]) - (g[1] - g[0])) < 8 * scale:
                middle = round((h[0] + h[1] - g[0] - g[1]) / 2)
                if fit(moved(mine, middle, dy), hers) > fit(moved(mine, dx, dy), hers) - .05:  # else a hem or a hand was taken for a foot
                    dx = middle
        elif abs(h[2] - axis[1]) < 7 * scale:  # crouched or lying on the ground
            dy = h[2] - g[2]
        rgb[~mine] = 0
        soft = np.array(Image.fromarray((mine * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6)))
        pic = moved(np.dstack([rgb, soft]), dx, dy)
        f = out / t / f"{c['sprite'][0]}-{c['sprite'][1]}.png"
        f.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(pic, "RGBA").save(f)
        r, gr, b = (rgb[mine].astype(int)[:, j] for j in range(3))
        blue = rgb[mine][(b > r + 40) & (b > 90)]
        report.append({**line, "fit": round(fit(moved(mine, dx, dy), hers), 3), "move": [round(dx / scale, 1), round(dy / scale, 1)], "stands": bool(stands),
                       "area": round(float(mine.sum() / hers.sum()), 2), "blue": np.median(blue, axis=0).astype(int).tolist() if len(blue) else None})
    return name, t, joined, report


def main():
    out, only = Path(sys.argv[1]), [a for a in sys.argv[2:] if a != "picks"]
    picks = json.loads((ROOT / "studio/characters/estela/ikemen/picks.json").read_text("utf-8")) if "picks" in sys.argv[2:] else {}
    layout = json.loads((LF / "estela-all-guides/layout.json").read_text("utf-8"))
    jobs = [(n, layout[n], f, out) for f in sorted(LF.glob("estela-all-??/*/*/*.png")) if (n := f.parent.name) in layout and not (n.startswith("s21-") and f.parent.parent.name == "sheet12") and (not only or n in only)]
    if picks:
        jobs = [j for j in jobs if number(j[2]) == str(picks[j[0]])]
    (out / "scores").mkdir(parents=True, exist_ok=True)
    got = {}
    with ProcessPoolExecutor(2) as pool:
        for name, t, joined, report in pool.map(sheet, jobs):
            got.setdefault(name, {})[t] = {"joined": joined, "drawings": report}
    for name, tries in got.items():
        (out / f"scores/{name}.json").write_text(json.dumps(tries) + "\n", "utf-8")
        for t, r in sorted(tries.items()):
            fits = [d["fit"] for d in r["drawings"]]
            blues = [d["blue"] for d in r["drawings"] if d.get("blue")]
            print(f"{name:9} try {t} fit {np.mean(fits):.2f} lowest {min(fits):.2f}", f"joined {r['joined']}" if r["joined"] else "", "blue", np.median(blues, axis=0).astype(int).tolist(),
                  "moved", max((max(map(abs, d["move"])) for d in r["drawings"] if "move" in d), default=0))


if __name__ == "__main__":
    main()
