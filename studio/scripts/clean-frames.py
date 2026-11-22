"""raw/<anim>/*.png -> frames/<anim>/*.png: pixel-art game frames.

Steps per frame:
  1. background to transparent (flood fill from the border, so white inside him stays)
  2. fit into the cell from anim.json, feet on the bottom edge, centred
  3. hard alpha (no half-transparent pixels)
One shared palette for all frames (anim.json "colors"), so colours can't drift between frames,
then a 1-pixel outline (anim.json "outline").

Usage: python studio/scripts/clean-frames.py [character]   (default: jah)
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
char = sys.argv[1] if len(sys.argv) > 1 else "jah"
ANIM = ROOT / "characters" / char / "anim"
cfg = json.loads((ANIM / "anim.json").read_text(encoding="utf-8"))
CW, CH = cfg["cell"]
KEY = (255, 0, 255)


def cut_background(im: Image.Image) -> Image.Image:
    im = ImageOps.expand(im.convert("RGB"), border=2, fill=(255, 255, 255))
    flood = im.copy()
    ImageDraw.floodfill(flood, (0, 0), KEY, thresh=60)
    rgba = im.convert("RGBA")
    px, fp = rgba.load(), flood.load()
    for y in range(im.height):
        for x in range(im.width):
            if fp[x, y] == KEY:
                px[x, y] = (255, 255, 255, 0)
    return rgba.crop(rgba.getbbox())


def fit(im: Image.Image) -> Image.Image:
    s = min((CW - 2) / im.width, (CH - 1) / im.height)
    w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
    small = im.resize((w, h), Image.LANCZOS)
    cell = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    cell.paste(small, ((CW - w) // 2, CH - 1 - h), small)
    a = cell.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    cell.putalpha(a)
    return cell


def outline(cell: Image.Image, color) -> Image.Image:
    a = cell.getchannel("A").load()
    out = cell.copy()
    px = out.load()
    for y in range(CH):
        for x in range(CW):
            if a[x, y]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < CW and 0 <= ny < CH and a[nx, ny]:
                    px[x, y] = (*color, 255)
                    break
    return out


jobs = []
for anim in cfg["animations"]:
    for f in sorted((ANIM / "raw" / anim).glob("*.png")):
        jobs.append((anim, f.name, fit(cut_background(Image.open(f)))))
if not jobs:
    sys.exit("no raw frames")

# one palette for every frame: quantize a mosaic of all of them
mosaic = Image.new("RGB", (CW * len(jobs), CH), (0, 0, 0))
for i, (_, _, cell) in enumerate(jobs):
    mosaic.paste(cell.convert("RGB"), (i * CW, 0), cell)
pal = mosaic.quantize(colors=cfg.get("colors", 24), dither=Image.Dither.NONE)

for anim, name, cell in jobs:
    q = cell.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE).convert("RGBA")
    q.putalpha(cell.getchannel("A"))
    if cfg.get("outline"):
        q = outline(q, tuple(cfg["outline"]))
    out = ANIM / "frames" / anim
    out.mkdir(parents=True, exist_ok=True)
    q.save(out / name)
print(f"{len(jobs)} frames cleaned into {ANIM / 'frames'}")
