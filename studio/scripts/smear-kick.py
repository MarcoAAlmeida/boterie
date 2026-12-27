"""Adds King's speed smear to Dalva's fast kicks: the kicking leg narrows to a thread between the hip and the foot.

Usage: python studio/scripts/smear-kick.py <folder with frame-<n>/*.png> <folder to write>
A new file per picture; the originals stay as they are. The leg's line is measured per frame, on the 512-pixel picture.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LEG = {353: ((225, 170), (440, 74), 40), 355: ((215, 168), (435, 80), 33), 356: ((215, 167), (465, 145), 33), 359: ((225, 185), (425, 259), 33)}  # hip, ankle, half the band around the leg: all of the leg, none of the arm
THREAD, AT = 0.1, 0.6  # the leg's width at its thinnest; how far along the leg that is


def smear(im, hip, ankle, reach):
    a = np.array(im.convert("RGB")).astype(float)
    k = im.width / 512
    h, f = np.array(hip) * k, np.array(ankle) * k
    length = np.hypot(*(f - h))
    ax = (f - h) / length
    nx = np.array([-ax[1], ax[0]])
    ys, xs = np.mgrid[:im.height, :im.width]
    t = (xs - h[0]) * ax[0] + (ys - h[1]) * ax[1]
    d = (xs - h[0]) * nx[0] + (ys - h[1]) * nx[1]
    u = np.clip(t / length, 0, 1)
    v = np.where(u < AT, u / AT, (1 - u) / (1 - AT))
    w = 1 - (1 - THREAD) * v * v * (3 - 2 * v)
    band = (t > 0) & (t < length) & (np.abs(d) < reach * k)
    s = d / w
    sx = np.clip(h[0] + t * ax[0] + s * nx[0], 0, im.width - 1.001)
    sy = np.clip(h[1] + t * ax[1] + s * nx[1], 0, im.height - 1.001)
    x0, y0 = sx.astype(int), sy.astype(int)
    fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    b = (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy
    b[np.abs(s) >= reach * k] = np.median(a[:20, :20].reshape(-1, 3), axis=0)
    a[band] = b[band]
    return Image.fromarray(a.round().astype("uint8"))


if __name__ == "__main__":
    src, out = map(Path, sys.argv[1:3])
    for n, leg in LEG.items():
        for p in sorted((src / f"frame-{n}").glob("*.png")):
            to = out / f"frame-{n}" / p.name
            to.parent.mkdir(parents=True, exist_ok=True)
            smear(Image.open(p), *leg).save(to)
            print(to)
