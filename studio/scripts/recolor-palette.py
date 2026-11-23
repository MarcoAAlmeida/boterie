"""Recolours pixel art to the Resurrect 64 palette (runs locally).

Two modes:
  nearest   every opaque pixel -> the nearest palette colour (weighted RGB distance).
            Good for whole tilesets (Ninja Adventure, Kenney) to test them on-palette.
  ramp      the image's distinct colours, sorted by brightness, are spread over a chosen
            ramp (dark -> light). Good for UI frames: a grey Kenney panel becomes an
            "ink" panel, a red button a "crimson" button, keeping its shading.

Usage:
  python studio/scripts/recolor-palette.py nearest <in.png> <out.png>
  python studio/scripts/recolor-palette.py ramp <ramp or #hex,#hex,...> <in.png> <out.png>
Ramps: see RAMPS below (same as studio/hub/src/theme/palette.js).
Alpha is kept (hard alpha recommended for pixel art).
"""
import re
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PALETTE_JS = ROOT / "studio/hub/src/theme/palette.js"


def load_palette():
    """Reads the palette and ramps from palette.js, the single source of the hex values."""
    text = PALETTE_JS.read_text(encoding="utf-8")
    main = text.split("export const RAMPS")[0]
    pal = [h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}", main)]
    ramps = {}
    for name, body in re.findall(r"(\w+): \[([^\]]*)\]", text.split("export const RAMPS")[1]):
        ramps[name] = [h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}", body)]
    return pal, ramps


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def nearest(c, pal):
    # "redmean" weighted distance: cheap and closer to perception than plain RGB
    best, bd = None, 1e18
    for p in pal:
        rm = (c[0] + p[0]) / 2
        dr, dg, db = c[0] - p[0], c[1] - p[1], c[2] - p[2]
        d = (2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db
        if d < bd:
            best, bd = p, d
    return best


def recolor(im, mapping_fn):
    im = im.convert("RGBA")
    px = im.load()
    cache = {}
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            key = (r, g, b)
            if key not in cache:
                cache[key] = mapping_fn(key)
            px[x, y] = (*cache[key], a)
    return im


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    pal, ramps = load_palette()
    mode = sys.argv[1]
    if mode == "nearest":
        src, dst = sys.argv[2], sys.argv[3]
        cols = [rgb(h) for h in pal]
        out = recolor(Image.open(src), lambda c: nearest(c, cols))
    elif mode == "ramp":
        ramp, src, dst = sys.argv[2], sys.argv[3], sys.argv[4]
        # a ramp name, or an explicit comma list of palette hex values (rank order, may be
        # non-monotonic, e.g. a dark fill with a light rim)
        hexes = ramps[ramp] if ramp in ramps else [h.strip().upper() for h in ramp.split(",")]
        missing = [h for h in hexes if h not in pal]
        if missing:
            sys.exit(f"not in the palette: {missing}")
        target = [rgb(h) for h in hexes]
        im = Image.open(src).convert("RGBA")
        colours = sorted({p[:3] for p in im.getdata() if p[3] > 0}, key=lum)
        n, m = len(colours), len(target)
        table = {c: target[round(i * (m - 1) / max(n - 1, 1))] for i, c in enumerate(colours)}
        out = recolor(im, lambda c: table[c])
    else:
        sys.exit(__doc__)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    out.save(dst)
    print(f"{src} -> {dst}")


if __name__ == "__main__":
    main()
