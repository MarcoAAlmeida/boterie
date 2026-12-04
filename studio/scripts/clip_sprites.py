"""Turns a Wan clip that started from the 128 px sprite enlarged 4x into game frames.
Runs locally, no GPU.

Usage:
  python studio/scripts/clip_sprites.py <frames_dir> <out_dir> [--key 0064ff] [--scale 4]
         [--loop | --all | --range A-B] [--ms 63]

Each frame is shrunk by exactly --scale, so the figure lands back on the sprite's own pixel grid
(nothing is re-drawn), the flat background is keyed out, and the colours are mapped onto the
fixed palette (studio/characters/atelier/palette.json). No outline is added: the sprite's own
1 px line carries through the clip (agreed with Marco 2026-12-01).

--loop (default) keeps one cycle: the start (frames 8-16, past the still image easing into
motion) and end with the closest match. --all keeps every frame (one-offs such as the jump).
Writes out_dir/NN.png (one shared crop box, so the feet stay put), out_dir/sheet.png (one
row) and <out_dir>_3x.gif (a preview on a light background).
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageStat

sys.path.insert(0, str(Path(__file__).parent))
from pixelize import EYE_GREEN, to_palette  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PALETTE = ROOT / "studio" / "characters" / "atelier" / "palette.json"


def arg(args, name, default):
    return args[args.index(name) + 1] if name in args else default


def frame(path, key, scale, cols):
    im = Image.open(path).convert("RGB")
    dom = max(range(3), key=lambda i: key[i])  # the key's main channel (blue for 0064ff)
    others = [i for i in range(3) if i != dom]
    keyness = lambda c: c[dom] - max(c[i] for i in others)  # noqa: E731
    # 1. background connected to the frame edge (flood fill from the corners)
    marker = (255, 0, 255) if key != (255, 0, 255) else (0, 255, 0)
    filled = im.copy()
    for xy in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
        if filled.getpixel(xy) != marker:
            ImageDraw.floodfill(filled, xy, marker, thresh=60)
    a = ImageChops.difference(filled, Image.new("RGB", im.size, marker)).convert("L").point(lambda v: 255 if v else 0)
    # 2. enclosed pockets of background (between the legs, under an arm)
    ip, ap = im.load(), a.load()
    for y in range(im.height):
        for x in range(im.width):
            c = ip[x, y]
            if ap[x, y] and sum((c[i] - key[i]) ** 2 for i in range(3)) < 50 * 50 and keyness(c) > 60:
                ap[x, y] = 0
    # 3. shrink onto the sprite grid
    w, h = im.width // scale, im.height // scale
    small = im.resize((w, h), Image.BOX)
    sa = a.resize((w, h), Image.BOX).point(lambda v: 255 if v >= 128 else 0)
    sp, sap = small.load(), sa.load()
    # 4. background spill on the edge, 2 px deep
    for _ in range(2):
        drop = [(x, y) for y in range(h) for x in range(w) if sap[x, y] and keyness(sp[x, y]) > 25 and any(
            not (0 <= x + dx < w and 0 <= y + dy < h) or not sap[x + dx, y + dy]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for xy in drop:
            sap[xy] = 0
    # 5. specks: opaque islands under 8 px
    seen = set()
    for y in range(h):
        for x in range(w):
            if sap[x, y] and (x, y) not in seen:
                comp, st = [], [(x, y)]
                seen.add((x, y))
                while st:
                    cx, cy = st.pop()
                    comp.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            n = (cx + dx, cy + dy)
                            if 0 <= n[0] < w and 0 <= n[1] < h and sap[n] and n not in seen:
                                seen.add(n)
                                st.append(n)
                if len(comp) < 8:
                    for xy in comp:
                        sap[xy] = 0
    rgb = to_palette(small, cols)
    # 6. on a green key, eye green below the head is spill (eyes and rose leaves are on the head)
    if dom == 1 and sa.getbbox():
        rp = rgb.load()
        for y in range(sa.getbbox()[1] + 45, h):
            for x in range(w):
                if sap[x, y] and rp[x, y] in EYE_GREEN:
                    sap[x, y] = 0
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(rgb, (0, 0), sa)
    return out


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    src, out = Path(args[0]), Path(args[1])
    key = tuple(bytes.fromhex(arg(args, "--key", "0064ff")))
    scale, ms = int(arg(args, "--scale", 4)), int(arg(args, "--ms", 63))
    cols = [tuple(c) for c in json.loads(PALETTE.read_text())["colors"]]
    frames = [frame(f, key, scale, cols) for f in sorted(src.glob("*.png"))]
    if "--all" in args:
        s, e = 0, len(frames)
    elif "--range" in args:
        s, e = (int(v) for v in arg(args, "--range", "").split("-"))
        e += 1
    else:
        def diff(i, j):
            return sum(ImageStat.Stat(ImageChops.difference(frames[i], frames[j])).mean)
        _, s, e = min(((diff(s, e), s, e) for s in range(8, 17) for e in range(s + 10, len(frames))),
                      key=lambda t: t[0])
    keep = frames[s:e]
    boxes = [f.getbbox() for f in keep if f.getbbox()]
    box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    keep = [f.crop(box) for f in keep]
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    sheet = Image.new("RGBA", (keep[0].width * len(keep), keep[0].height))
    gif = []
    for i, f in enumerate(keep):
        f.save(out / f"{i:02d}.png")
        sheet.paste(f, (i * f.width, 0))
        bg = Image.new("RGBA", f.size, (200, 225, 240, 255))
        bg.alpha_composite(f)
        gif.append(bg.convert("RGB").resize((f.width * 3, f.height * 3), Image.NEAREST))
    sheet.save(out / "sheet.png")
    gif[0].save(out.parent / f"{out.name}_3x.gif", save_all=True, append_images=gif[1:], duration=ms, loop=0)
    heights = sorted({f.getbbox()[3] - f.getbbox()[1] for f in keep if f.getbbox()})
    print(f"{out.name}: frames {s}-{e - 1} ({len(keep)}), cell {keep[0].size}, figure {heights[0]}-{heights[-1]} px")


if __name__ == "__main__":
    main()
