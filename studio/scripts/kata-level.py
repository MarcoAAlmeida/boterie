"""Puts the six picked kata pictures on one background, so a film made from them doesn't flicker (runs locally, after kata-guides.py).

The model painted a new sky colour and new clouds each time, on the same pier. This keeps the two fighters and
their shadows from each picture and takes everything else from the empty pier Marco picked.
In: studio/outputs/last-fare/kata-film/<shot>-raw.png. Out: <shot>.png and sheet.png there.
Usage: python -X utf8 studio/scripts/kata-level.py [shot ...]   (kick-1 needs punch-2.png; one shot per process is quicker)
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
LF = ROOT / "studio/outputs/last-fare"
FILM = LF / "kata-film"
HEAD = [(158, 70), (185, 40), (245, 34), (310, 45), (322, 62), (316, 82), (330, 128), (294, 128), (292, 182), (272, 192), (235, 172), (205, 150), (190, 110)]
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
    only = sys.argv[1:] or SHOTS
    for i, shot in enumerate(SHOTS):
        if shot not in only:
            continue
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
        # the old sky left as a glow around them: eat it from outside, up to the black outline
        out_ = m.point(lambda v: 255 * (v < 128))
        for _ in range(9):
            grown = np.array(out_.filter(ImageFilter.MaxFilter(3))) > 0
            out_ = Image.fromarray((((np.array(out_) > 0) | grown & (dusk | (d < 34))) * 255).astype("uint8"))
        # the headlights' brown light on the planks between their legs
        brown = (yy > 440) & (yy < 610) & (r > 75) & (r < 190) & (g > 48) & (r - g > 15) & (r - g < 75) & (g - b > -5) & (g - b < 60)
        brown = Image.fromarray((brown * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(5))
        out_ = ImageChops.lighter(out_, brown) if shot == "punch-2" else out_
        m = out_.point(lambda v: 255 - v).filter(ImageFilter.GaussianBlur(0.7))
        out = plate.copy()
        out.paste(im, (0, 0), m)
        if shot == "kick-1":  # the brim hid her eyes: her face from the punch
            src = Image.open(FILM / "punch-2.png").convert("RGB")
            face = Image.new("L", src.size)
            ImageDraw.Draw(face).polygon([(820 + x / 2.025, 195 + y / 2.025) for x, y in HEAD], fill=255)
            face = face.filter(ImageFilter.GaussianBlur(0.6))
            at = (770 - 820 - 36, 30)
            out.paste(src, at, face)
        out.save(FILM / f"{shot}.png")
        sheet.paste(out.resize((696, 376), Image.LANCZOS), (i % 2 * 700, i // 2 * 380))
    if len(only) == len(SHOTS):
        sheet.save(FILM / "sheet.png")


if __name__ == "__main__":
    main()
