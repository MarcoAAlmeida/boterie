"""Cuts Estela's move sheets (nine figures in one picture) into single drawings that play in place. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/estela-cut.py <out folder>
Reads estela-16-sheet (stance) and estela-16-high (high kick) and writes <out>/frame-<n>/<sheet>_.png: transparent, 1024x1024, with the
numbering, scale and axis of estela-15-guides/frames.json. Each drawing is moved so that her feet stand where Mature's do, because the
model lets the figures drift a little. Prints how far each had to move.
"""
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
parts = import_module("ikemen-build").parts
LF, SIDE, SCALE, AXIS, CELL = ROOT / "studio/outputs/last-fare", 1024, 7.6, (254, 877), 512
SHEETS = [("estela-16-sheet/sheet/stance", 1, 9, 4.3, (262, 480)), ("estela-16-high/high/kick", 10, 8, 3.9, (126, 470))]  # folder, first drawing, how many, scale, axis in its cell


def cut(im):
    a = np.array(im.convert("RGB")).astype(int)
    ground = np.median(a[14:30].reshape(-1, 3), axis=0)
    a[:8], a[-8:], a[:, :8], a[:, -8:] = ground, ground, ground, ground  # the model's thin dark line along the edges
    grey = (np.abs(a - ground).max(-1) < 26) & (a.max(-1) - a.min(-1) < 18)
    solid = ~grey
    for i, p in enumerate(parts(grey)):
        if i and (len(p[0]) < 12 or np.abs(np.median(a[p], axis=0) - ground).max() > 8):  # shine, earrings, buckle: not the ground seen through a gap
            solid[p] = True
    keep = np.zeros(solid.shape, bool)
    body = parts(solid)
    for p in body:
        if len(p[0]) >= .01 * len(body[0][0]):
            keep[p] = True
    a[~keep] = 0
    soft = np.array(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6)))
    return Image.fromarray(np.dstack([a.astype(np.uint8), soft]), "RGBA")


def feet(k):
    """Outer ends of what stands on the ground, the ground, and her height."""
    ys = np.nonzero(k.sum(1) > 3)[0]
    xs = np.nonzero(k[ys[-1] - round((ys[-1] - ys[0]) * .05):ys[-1] + 1].any(0))[0]
    return np.array([xs[0], xs[-1], ys[-1], ys[-1] - ys[0]])


def main():
    out = Path(sys.argv[1])
    guide = {n: feet(np.abs(np.array(Image.open(LF / f"estela-15-guides/{n}.png").convert("RGB")).astype(int) - 200).max(-1) > 45) for n in range(1, 18)}
    for folder, first, count, scale, axis in SHEETS:
        for f in sorted((LF / folder).glob("*.png")):
            sheet, z, moved, heights = cut(Image.open(f)), SCALE / scale, [], []
            cells = []
            for i in range(count):
                x, y = i % 3 * CELL, i // 3 * CELL
                big = sheet.crop((x, y, x + CELL, y + CELL)).resize((round(CELL * z),) * 2, Image.LANCZOS)
                im = Image.new("RGBA", (SIDE, SIDE))
                im.paste(big, (round(AXIS[0] - axis[0] * z), round(AXIS[1] - axis[1] * z)))
                cells.append((im, feet(np.array(im)[..., 3] > 128)))
            for i, (im, at) in enumerate(cells):
                want = guide[first + i]
                dx = round((want[0] + want[1] - at[0] - at[1]) / 2) if first == 1 or abs((want[1] - want[0]) - (at[1] - at[0])) < 60 else 0
                dy = round(want[2] - at[2])
                pic = Image.new("RGBA", (SIDE, SIDE))
                pic.paste(im, (dx, dy))
                to = out / f"frame-{first + i}"
                to.mkdir(parents=True, exist_ok=True)
                pic.save(to / f"{f.parent.name}_{f.stem.strip('_')[-1]}_.png")
                moved.append((dx, dy))
                heights.append(int(at[3]))
            print(f.name, "moved", moved, "heights", heights, "stride", [int(c[1][1] - c[1][0]) for c in cells])


if __name__ == "__main__":
    main()
