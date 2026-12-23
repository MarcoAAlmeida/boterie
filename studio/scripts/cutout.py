"""Cuts a character out of its plain white background into a transparent PNG (runs locally).

Usage: python studio/scripts/cutout.py <in.png> <out.png> [--box x0,y0,x1,y1] [--pad 24]
Only background connected to the image border is removed (flood fill from the edges), so
white inside the figure (t-shirt, eye highlights, sneaker soles) stays. Unlike pixelize.py,
enclosed white areas are never keyed out. --box crops the source first (e.g. a head
portrait); --pad adds transparent margin around the trimmed figure.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def cutout(im, thresh=40, crop=True, holes=()):
    """crop=False keeps the full frame, so a set of expressions stays aligned (mouth flap).
    holes: (x, y) points near background pockets enclosed by the figure (a headset cord loop,
    the gap between an arm and the body). The near-white region nearest each point, within
    40 px, is keyed out too. Eye whites and white kit elsewhere are left alone."""
    key = (255, 0, 255)
    filled = im.copy()
    w, h = im.size
    seeds = [(x, 0) for x in range(0, w, 16)] + [(x, h - 1) for x in range(0, w, 16)]
    seeds += [(0, y) for y in range(0, h, 16)] + [(w - 1, y) for y in range(0, h, 16)]
    for xy in seeds:
        c = filled.getpixel(xy)
        if c != key and min(c) >= 215:
            ImageDraw.floodfill(filled, xy, key, thresh=thresh)
    px = filled.load()
    a = Image.new("L", im.size, 255)
    ap = a.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] == key:
                ap[x, y] = 0
    if holes:
        m = Image.new("L", im.size, 0)
        mp, ip = m.load(), im.load()
        for y in range(h):
            for x in range(w):
                if ap[x, y] and min(ip[x, y]) >= 235:
                    mp[x, y] = 255
        for hx, hy in holes:
            near = [(abs(x - hx) + abs(y - hy), x, y)
                    for y in range(max(0, hy - 40), min(h, hy + 41), 2)
                    for x in range(max(0, hx - 40), min(w, hx + 41), 2) if mp[x, y] == 255]
            if near:
                ImageDraw.floodfill(m, min(near)[1:], 128)
        for y in range(h):
            for x in range(w):
                if mp[x, y] == 128:
                    ap[x, y] = 0
    a = a.filter(ImageFilter.MedianFilter(3))
    rgba = im.convert("RGBA")
    rgba.putalpha(a)
    return rgba.crop(a.getbbox()) if crop else rgba


def main():
    args = sys.argv[1:]
    box, pad = None, 24
    if "--box" in args:
        i = args.index("--box"); box = tuple(int(v) for v in args[i + 1].split(",")); del args[i:i + 2]
    if "--pad" in args:
        i = args.index("--pad"); pad = int(args[i + 1]); del args[i:i + 2]
    src, out = args
    im = Image.open(src).convert("RGB")
    if box:
        im = im.crop(box)
    fig = cutout(im)
    canvas = Image.new("RGBA", (fig.width + 2 * pad, fig.height + 2 * pad), (0, 0, 0, 0))
    canvas.alpha_composite(fig, (pad, pad))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(out, canvas.size)


if __name__ == "__main__":
    main()
