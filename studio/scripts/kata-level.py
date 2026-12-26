"""Puts the six picked kata pictures on one background, so a film made from them doesn't flicker (runs locally, after kata-guides.py).

The model painted a new sky colour and new clouds each time, on the same pier. This keeps the two fighters and
their shadows from each picture and takes everything else from the empty pier Marco picked.
In: studio/outputs/last-fare/kata-film/<shot>-raw.png. Out: <shot>.png and sheet.png there.
Usage: python -X utf8 studio/scripts/kata-level.py
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
LF = ROOT / "studio/outputs/last-fare"
FILM = LF / "kata-film"
SHOTS = ["defense-1", "defense-2", "punch-1", "punch-2", "kick-1", "kick-2"]
spec = importlib.util.spec_from_file_location("build", ROOT / "studio/scripts/ikemen-build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def main():
    plate = Image.open(sorted((LF / "last-fare-kata-plate").glob("**/*_.png"))[3]).convert("RGB")
    p = np.array(plate).astype(float)
    h, w, _ = p.shape
    first = np.array(Image.open(sorted((LF / "last-fare-kata-plate").glob("**/*_.png"))[0]).convert("RGB")).astype(int)
    sheet = Image.new("RGB", (2 * 700, 3 * 380))
    for i, shot in enumerate(SHOTS):
        im = Image.open(FILM / f"{shot}-raw.png").convert("RGB")
        a = np.array(im).astype(float)
        # the same row of sky or sea has one colour: compare each picture with its own row, then with the plate's
        level = a.copy()
        for y in range(h):
            level[y] += np.median(p[y] - a[y], axis=0)
        d = np.array(Image.fromarray(np.abs(level - p).max(axis=2).clip(0, 255).astype("uint8")).filter(ImageFilter.MedianFilter(5)))
        # where kata-guides.py put the fighters: that is always theirs; close around it, whatever differs from the pier
        guide = np.array(Image.open(LF / f"kata-guides/{shot}.png").convert("RGB")).astype(int)
        body = Image.fromarray(((np.abs(guide - first).max(axis=2) > 14) * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5))
        yy = np.arange(h)[:, None]
        reach = [np.array(body.filter(ImageFilter.MaxFilter(n))) > 0 for n in (81, 23)]  # hair and hands may stick out; legs don't
        near = np.where(yy < 350, *reach)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        dusk = (yy < 350) & (r > 90) & (g > 60) & (g < 175) & (b > 85) & (r - g < 125) & (r - b < 110) & (b - r < 60) & (r + b > 1.5 * g + 90)
        dusk |= (yy > 290) & (yy < 352) & (r > 190) & (g > 85) & (g < 178) & (b > 70) & (b < 175)  # the pink strip of the horizon
        solid = (d > 34) & (near | (yy > 640)) & ~dusk
        solid |= np.array(body.filter(ImageFilter.MinFilter(3))) > 0
        keep = np.zeros((h, w), bool)
        for part in build.parts(solid):
            if len(part[0]) > 1500:
                keep[part] = True
        m = Image.fromarray((keep * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
        hole = ~(np.array(m) > 0)
        for part in build.parts(hole):  # gaps inside a figure
            if len(part[0]) < 900:
                hole[part] = False
        m = Image.fromarray((~hole * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
        out = plate.copy()
        out.paste(im, (0, 0), m)
        out.save(FILM / f"{shot}.png")
        sheet.paste(out.resize((696, 376), Image.LANCZOS), (i % 2 * 700, i // 2 * 380))
    sheet.save(FILM / "sheet.png")


if __name__ == "__main__":
    main()
