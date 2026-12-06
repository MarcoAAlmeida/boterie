"""Composes a start frame for the arcade video test (2026-11-28): our own single-screen level drawn
in code (girders, ladders, drums, HUD with the jaime.stream title), jah from the canon sheet and a
green boss cut from still 03 (kong-stills-1), both shrunk to pixel art. Private learning test.

Works on a 256x192 "logical pixel" screen, then scales 3x (nearest) to 768x576, the video size.
Usage: python studio/scripts/compose-kong-frame.py [out.png]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs/kong/kong-frame-1/start-jah-kong.png"
FONT = next((ROOT / "hub/node_modules/.pnpm").glob(
    "@fontsource+press-start-2p@*/node_modules/@fontsource/press-start-2p/files/press-start-2p-latin-400-normal.woff2"))
W, H, S = 256, 192, 3
RED, DARK, WHITE, CYAN, PINK = (232, 40, 72), (120, 14, 40), (255, 255, 255), (40, 170, 255), (255, 80, 160)


def sprite(path, box, height, bg, tol, colors=24, erase=()):
    """Crop, cut the background (near bg colour) to transparent, shrink to `height` px, reduce colours."""
    im = Image.open(path).convert("RGB").crop(box)
    d = ImageDraw.Draw(im)
    for r in erase:
        d.rectangle(r, fill=bg)
    w = round(im.width * height / im.height)
    small = im.resize((w, height), Image.BOX).quantize(colors, method=Image.Quantize.MEDIANCUT).convert("RGB")
    mask = Image.new("L", small.size, 0)
    px, mp = small.load(), mask.load()
    for y in range(small.height):
        for x in range(small.width):
            if sum(abs(a - b) for a, b in zip(px[x, y], bg)) > tol:
                mp[x, y] = 255
    small.putalpha(mask)
    return small


def girder(d, x0, y0, x1, y1):
    """A sloped girder 6 px thick: red band, dark triangle truss."""
    for x in range(x0, x1):
        y = round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
        d.line((x, y, x, y + 5), fill=RED)
        d.point((x, y + 1 + (2 - abs((x % 6) - 3)) if x % 6 else y + 3), fill=DARK)
        d.point((x, y + 5), fill=DARK)
    return lambda x: round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))


def ladder(d, x, top, bottom):
    d.line((x, top, x, bottom), fill=WHITE)
    d.line((x + 7, top, x + 7, bottom), fill=WHITE)
    for y in range(top + 2, bottom, 4):
        d.line((x, y, x + 7, y), fill=WHITE)


def drum(d, x, y, side=False):
    """A small rolling drum (side view: shell with hoops) or a standing one (front view)."""
    if side:
        d.ellipse((x, y, x + 9, y + 9), fill=(250, 210, 60), outline=DARK)
        d.line((x + 4, y + 1, x + 4, y + 8), fill=RED)
        d.line((x + 1, y + 4, x + 8, y + 4), fill=RED)
    else:
        d.rectangle((x, y, x + 9, y + 11), fill=RED, outline=DARK)
        d.line((x, y + 2, x + 9, y + 2), fill=WHITE)
        d.line((x, y + 9, x + 9, y + 9), fill=WHITE)


def main():
    scr = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(scr)
    f = ImageFont.truetype(str(FONT), 8)
    # HUD: title centred, score and hi-score in the corners
    d.text((96, 4), "jaime", font=f, fill=WHITE)
    d.text((136, 4), ".stream", font=f, fill=CYAN)
    d.text((4, 4), "1UP", font=f, fill=RED)
    d.text((4, 13), "000000", font=f, fill=WHITE)
    d.text((204, 4), "HI", font=f, fill=RED)
    d.text((204, 13), "025000", font=f, fill=WHITE)
    # level: three girders and a small hat platform (our own layout)
    top = girder(d, 6, 88, 196, 88)
    mid = girder(d, 30, 122, 250, 130)
    bot = girder(d, 4, 182, 230, 172)
    girder(d, 200, 52, 244, 52)
    ladder(d, 220, 58, 133)                      # hat platform down to the middle girder
    ladder(d, 180, top(180) + 6, mid(180))        # top to middle
    ladder(d, 60, mid(60) + 6, bot(60))           # middle to bottom
    ladder(d, 150, mid(150) + 6, bot(150))        # middle to bottom (broken look: short rungs kept)
    # party hat on the small platform
    d.polygon([(218, 50), (226, 50), (222, 36)], fill=PINK, outline=WHITE)
    d.point((222, 35), fill=(255, 230, 0))
    # drums: a stack next to the boss, two rolling on the girders
    for i, (x, y) in enumerate([(8, 64), (19, 64), (13, 52)]):
        drum(d, x, y + 12)
    drum(d, 120, mid(120) - 10, side=True)
    drum(d, 190, bot(190) - 10, side=True)
    # characters
    boss = sprite(ROOT / "outputs/kong/kong-stills-1/03-A-d70_00001_.png", (148, 118, 432, 356), 64, (0, 0, 0), 90)
    jah = sprite(ROOT / "characters/jah/keep/reference-anthro-sheet.png", (30, 968, 196, 1280), 44,
                 (255, 255, 255), 60, erase=[(140, 0, 166, 30)])
    scr.paste(boss, (32, top(60) - boss.height), boss)
    scr.paste(jah, (86, bot(100) - jah.height), jah)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    scr.resize((W * S, H * S), Image.NEAREST).save(OUT)
    print(OUT, boss.size, jah.size)


if __name__ == "__main__":
    main()
