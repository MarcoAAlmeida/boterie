"""Turns generated frames into clean pixel sprites: same height, same palette, transparent
background, 1-pixel outline. Runs locally, no GPU.

Usage:
  python studio/scripts/pixelize.py palette <master.png> <palette.json> [--colors 20]
      builds the fixed palette from the master art; the eye green is always added
  python studio/scripts/pixelize.py frames <palette.json> <out_dir> <png>... [--height 128] [--sheet]
      one <name>.png sprite per input (feet at the bottom edge); --sheet also writes
      out_dir/sheet.png at 4x so the pixels are visible

Why a fixed palette: each AI frame has slightly different colours. Mapping every frame onto the
same small palette stops colours flickering in the animation and keeps the eyes green.
"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EYE_GREEN = [(46, 125, 50), (102, 187, 106)]  # dark and light green, always in the palette
OUTLINE = (40, 26, 22)  # dark brown outline


def figure(path, thresh=40):
    """Crop to the figure on a plain background; returns RGBA with the background transparent.
    Only background connected to the image border is removed (flood fill from the corners), so
    white inside the figure (gingham, eye whites) stays."""
    im = Image.open(path).convert("RGB")
    key = (255, 0, 255)
    filled = im.copy()
    for xy in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
        if filled.getpixel(xy) != key:
            ImageDraw.floodfill(filled, xy, key, thresh=thresh)
    # Background can also be enclosed by the figure (the gap between an arm and the body). Those
    # pockets are large near-white areas; gingham squares and eye whites are much smaller.
    min_pocket = im.width * im.height // 400
    fp = filled.load()
    pocket, seen = (0, 255, 255), (254, 254, 253)
    for y in range(0, im.height, 4):
        for x in range(0, im.width, 4):
            if min(fp[x, y]) >= 235 and fp[x, y] not in (key, seen):
                ImageDraw.floodfill(filled, (x, y), pocket, thresh=20)
                arr = np.array(filled)
                mask = np.all(arr == pocket, axis=2)
                # large: background, keyed out; small: part of the figure, marked as seen
                arr[mask] = key if mask.sum() >= min_pocket else seen
                filled = Image.fromarray(arr)
                fp = filled.load()
    a = Image.new("L", im.size, 0)
    ap = a.load()
    for y in range(im.height):
        for x in range(im.width):
            ap[x, y] = 0 if fp[x, y] == key else 255
    a = a.filter(ImageFilter.MedianFilter(3))
    box = a.getbbox()
    rgba = im.convert("RGBA")
    rgba.putalpha(a)
    return rgba.crop(box)


def build_palette(master, out, n=20):
    fig = figure(master)
    rgb = Image.new("RGB", fig.size, (255, 255, 255))
    rgb.paste(fig, mask=fig.getchannel("A"))
    q = rgb.quantize(colors=n, method=Image.MEDIANCUT, dither=Image.NONE)
    pal = q.getpalette()[: 3 * n]
    cols = [tuple(pal[i:i + 3]) for i in range(0, len(pal), 3)]
    cols = cols + EYE_GREEN + [OUTLINE]  # white stays: the gingham and the eyes need it
    Path(out).write_text(json.dumps({"colors": cols}, indent=1))
    print(f"{len(cols)} colours -> {out}")


def to_palette(im, cols):
    pal_im = Image.new("P", (1, 1))
    flat = [v for c in cols for v in c]
    pal_im.putpalette(flat + flat[:3] * (256 - len(cols)))
    return im.convert("RGB").quantize(palette=pal_im, dither=Image.NONE).convert("RGB")


def sprite(path, cols, height=128):
    fig = figure(path)
    w = max(1, round(fig.width * height / fig.height))
    small = fig.resize((w, height), Image.LANCZOS)
    alpha = small.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    rgb = to_palette(small, cols)
    out = Image.new("RGBA", (w + 2, height + 1), (0, 0, 0, 0))  # room for the outline, feet stay on the bottom row
    out.paste(rgb, (1, 1), alpha)
    # 1-pixel outline: transparent pixels next to the figure become the outline colour
    a = out.getchannel("A")
    grown = a.filter(ImageFilter.MaxFilter(3))
    o = out.load()
    ap, gp = a.load(), grown.load()
    for y in range(out.height):
        for x in range(out.width):
            if ap[x, y] == 0 and gp[x, y] == 255:
                o[x, y] = (*OUTLINE, 255)
    return out


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args[0] == "palette":
        n = int(args[args.index("--colors") + 1]) if "--colors" in args else 20
        build_palette(args[1], args[2], n)
        return
    if args[0] != "frames":
        sys.exit(__doc__)
    height = int(args[args.index("--height") + 1]) if "--height" in args else 128
    cols = [tuple(c) for c in json.loads(Path(args[1]).read_text())["colors"]]
    out_dir = Path(args[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    files = [a for a in args[3:] if a.endswith(".png")]
    sprites = []
    for f in files:
        s = sprite(f, cols, height)
        name = Path(f).parent.name + "-" + Path(f).stem if Path(f).stem.startswith(("ComfyUI", "qwen", "run", "idle")) else Path(f).stem
        s.save(out_dir / f"{name}.png")
        sprites.append(s)
    if "--sheet" in args and sprites:
        cw, ch = max(s.width for s in sprites), max(s.height for s in sprites)
        cols_n = min(len(sprites), 8)
        rows = (len(sprites) + cols_n - 1) // cols_n
        sheet = Image.new("RGBA", (cw * cols_n, ch * rows), (200, 225, 240, 255))
        for i, s in enumerate(sprites):
            sheet.paste(s, ((i % cols_n) * cw + (cw - s.width) // 2, (i // cols_n) * ch + ch - s.height), s)
        sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(out_dir / "sheet.png")
    print(f"{len(sprites)} sprites -> {out_dir}")


if __name__ == "__main__":
    main()
