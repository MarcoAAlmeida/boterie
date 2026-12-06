"""Composes a tall arcade level (about 2.4 screens) for the scrolling video test (2026-11-28,
"Tantrum Beam"): seven girders, many ladders, drums, the green boss on top and jah at the bottom.
Writes the whole level plus two screen-sized windows with the HUD drawn on top:
  top.png     first frame of clip 1 (the boss)
  bottom.png  last frame of clip 1 (jah), the scroll target
Private learning test. Logical pixels 256 wide, scaled 3x (nearest) to 768x576 windows.

Usage: python studio/scripts/compose-kong-tall.py [out-dir]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs/kong/kong-tall-1"
FONT = next((ROOT / "hub/node_modules/.pnpm").glob(
    "@fontsource+press-start-2p@*/node_modules/@fontsource/press-start-2p/files/press-start-2p-latin-400-normal.woff2"))
W, H, WIN, S = 256, 456, 192, 3
RED, DARK, WHITE, CYAN, PINK = (232, 40, 72), (120, 14, 40), (255, 255, 255), (40, 170, 255), (255, 80, 160)


def sprite(path, box, height, bg, tol, colors=24, erase=()):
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
    for x in range(x0, x1):
        y = round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
        d.line((x, y, x, y + 5), fill=RED)
        d.point((x, y + 1 + (2 - abs((x % 6) - 3)) if x % 6 else y + 3), fill=DARK)
        d.point((x, y + 5), fill=DARK)
    return lambda x: round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))


def ladder(d, x, top, bottom, broken=False):
    d.line((x, top, x, bottom), fill=WHITE)
    d.line((x + 7, top, x + 7, bottom), fill=WHITE)
    for y in range(top + 2, bottom, 4):
        if broken and top + 10 < y < bottom - 10:
            continue
        d.line((x, y, x + 7, y), fill=WHITE)


def drum(d, x, y, side=False):
    if side:
        d.ellipse((x, y, x + 9, y + 9), fill=(250, 210, 60), outline=DARK)
        d.line((x + 4, y + 1, x + 4, y + 8), fill=RED)
        d.line((x + 1, y + 4, x + 8, y + 4), fill=RED)
    else:
        d.rectangle((x, y, x + 9, y + 11), fill=RED, outline=DARK)
        d.line((x, y + 2, x + 9, y + 2), fill=WHITE)
        d.line((x, y + 9, x + 9, y + 9), fill=WHITE)


def hud(img, f):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 22), fill="black")
    d.text((96, 4), "jaime", font=f, fill=WHITE)
    d.text((136, 4), ".stream", font=f, fill=CYAN)
    d.text((4, 4), "1UP", font=f, fill=RED)
    d.text((4, 13), "000000", font=f, fill=WHITE)
    d.text((204, 4), "HI", font=f, fill=RED)
    d.text((204, 13), "025000", font=f, fill=WHITE)
    return img


def main():
    lvl = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(lvl)
    f = ImageFont.truetype(str(FONT), 8)
    # seven girders, alternating slopes (y at left, y at right)
    rows = [(6, 88, 200, 88), (24, 146, 250, 154), (6, 212, 232, 204), (24, 266, 250, 274),
            (6, 332, 232, 324), (24, 386, 250, 394), (4, 450, 252, 442)]
    gs = [girder(d, *r) for r in rows]
    girder(d, 200, 52, 244, 52)                       # hat platform
    ladder(d, 220, 58, gs[1](224))
    # ladders between each pair of girders: (x, broken?)
    plan = [[(176, False), (120, True)], [(40, False), (150, False), (210, True)],
            [(100, False), (190, False)], [(52, False), (140, True), (226, False)],
            [(84, False), (170, False)], [(36, True), (128, False), (214, False)]]
    for i, ls in enumerate(plan):
        for x, broken in ls:
            ladder(d, x, gs[i](x + 4) + 6, gs[i + 1](x + 4), broken)
    d.polygon([(218, 50), (226, 50), (222, 36)], fill=PINK, outline=WHITE)   # party hat
    d.point((222, 35), fill=(255, 230, 0))
    for x, y in [(8, 64), (19, 64), (13, 52)]:                              # drum stack by the boss
        drum(d, x, y + 12)
    for x, row in [(120, 1), (60, 2), (200, 3), (110, 4), (180, 5)]:        # drums rolling on the way down
        drum(d, x, gs[row](x) - 10, side=True)
    boss = sprite(ROOT / "outputs/kong/kong-stills-1/03-A-d70_00001_.png", (148, 118, 432, 356), 64, (0, 0, 0), 90)
    jah = sprite(ROOT / "characters/jah/keep/reference-anthro-sheet.png", (30, 968, 196, 1280), 44,
                 (255, 255, 255), 60, erase=[(140, 0, 166, 30)])
    lvl.paste(boss, (32, gs[0](60) - boss.height), boss)
    lvl.paste(jah, (66, gs[6](76) - jah.height), jah)
    OUT.mkdir(parents=True, exist_ok=True)
    lvl.resize((W * S, H * S), Image.NEAREST).save(OUT / "level.png")
    for name, y0 in [("top", 0), ("bottom", H - WIN)]:
        win = hud(lvl.crop((0, y0, W, y0 + WIN)), f)
        win.resize((W * S, WIN * S), Image.NEAREST).save(OUT / f"{name}.png")
    print(OUT, boss.size, jah.size)


if __name__ == "__main__":
    main()
