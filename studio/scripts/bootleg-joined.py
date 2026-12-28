"""Bootleg's 255,6 and 255,9: the model kept undoing the leg, so the guides put together in bootleg-dressed.py (round e) are the drawings.

Usage: python -X utf8 studio/scripts/bootleg-joined.py <folder to write>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GUIDES = Path(__file__).resolve().parents[2] / "studio/outputs/last-fare/bootleg-third-e-guides"
K = 1024 / 784

for n in (211, 214):
    im = Image.open(GUIDES / f"{n}.png").convert("RGB")
    if n == 211:  # draw the folded boot again at four times the size, with round corners, a cuff at the knee and shine
        big = im.resize((4096, 4096), Image.LANCZOS)
        shape = Image.new("L", big.size, 0)
        ImageDraw.Draw(shape).polygon([(round(x * K * 4), round(y * K * 4)) for x, y in ((566, 212), (556, 186), (506, 128), (482, 126), (458, 146), (456, 168), (478, 190), (520, 200), (545, 208))], fill=255)
        shape = shape.filter(ImageFilter.GaussianBlur(26)).point(lambda v: 255 if v > 110 else 0)
        inner = shape.filter(ImageFilter.GaussianBlur(14)).point(lambda v: 255 if v > 225 else 0)
        big.paste((0, 0, 0), (0, 0), shape)
        big.paste((22, 22, 26), (0, 0), inner)
        d = ImageDraw.Draw(big)
        p = lambda *points: [(round(x * K * 4), round(y * K * 4)) for x, y in points]
        d.line(p((498, 138), (520, 160), (536, 182)), fill=(205, 205, 212), width=20, joint="curve")
        d.line(p((476, 150), (490, 168), (508, 182)), fill=(92, 92, 100), width=14, joint="curve")
        im = big.resize((1024, 1024), Image.LANCZOS)
    a = np.array(im).astype(int)
    ground = np.median(a[:20, :20].reshape(-1, 3), axis=0)
    a[np.abs(a - ground).max(-1) < 14] = ground  # the repainted patches of ground
    to = Path(sys.argv[1]) / f"frame-{n}/joined.png"
    to.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a.astype("uint8")).save(to)
