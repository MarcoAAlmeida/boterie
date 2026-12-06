"""Storyboard for the "Tantrum Beam" video (2026-11-29): one 1.6-screen level drawn in code, four
keyframes rendered through a 256x192 camera window, and a 2x2 board with captions for review.
Each keyframe is a world state: camera y, actor poses and positions, drums, effects. The level and HUD
never change, so clip seams can't drift. Private learning test.

Outputs (outputs/kong/kong-board-1/): k1.png .. k4.png (768x576, video frames), board.png (review sheet).
Usage: python studio/scripts/compose-kong-board.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/kong/kong-board-2"
FONT = next((ROOT / "hub/node_modules/.pnpm").glob(
    "@fontsource+press-start-2p@*/node_modules/@fontsource/press-start-2p/files/press-start-2p-latin-400-normal.woff2"))
SHEET = ROOT / "characters/jah/keep/reference-anthro-sheet.png"
# jah sitting dazed: frame 237 of last night's clip 2 (kong-tall-1), copied here; already pixel art at 3x
DAZED_SRC = ROOT / "outputs/kong/kong-board-1/jah-dazed-src.png"  # frame 237 of kong-tall clip 2
BOSS_SRC = ROOT / "outputs/kong/kong-stills-1/03-A-d70_00001_.png"
W, H, WIN, S = 256, 310, 192, 3
RED, DARK, WHITE, CYAN, PINK = (232, 40, 72), (120, 14, 40), (255, 255, 255), (40, 170, 255), (255, 80, 160)
GLOW, YELLOW, SMOKE = (120, 255, 90), (255, 230, 0), (90, 90, 90)

# five girders (x0, y0, x1, y1), alternating slopes; 54 px apart so jah (44 px) fits between them
ROWS = [(6, 86, 200, 86), (24, 136, 250, 144), (6, 196, 232, 188), (24, 244, 250, 252), (4, 304, 252, 296)]
LADDERS = [[(176, False), (120, True)], [(44, False), (150, False), (212, True)],
           [(100, False), (196, False)], [(52, False), (140, True), (222, False)]]


def at(row, x):
    x0, y0, x1, y1 = ROWS[row]
    return round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))


def sprite(path, box, height, bg, tol, colors=24, erase=(), flip=False):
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
    return small.transpose(Image.FLIP_LEFT_RIGHT) if flip else small


def girder(d, x0, y0, x1, y1):
    for x in range(x0, x1):
        y = round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
        d.line((x, y, x, y + 5), fill=RED)
        d.point((x, y + 1 + (2 - abs((x % 6) - 3)) if x % 6 else y + 3), fill=DARK)
        d.point((x, y + 5), fill=DARK)


def ladder(d, x, top, bottom, broken=False):
    d.line((x, top, x, bottom), fill=WHITE)
    d.line((x + 7, top, x + 7, bottom), fill=WHITE)
    for y in range(top + 2, bottom, 4):
        if not (broken and top + 10 < y < bottom - 10):
            d.line((x, y, x + 7, y), fill=WHITE)


def drum(d, x, y, side=False):
    """Standing drum (stack) or a rolling one, sitting on y (its bottom edge)."""
    if side:
        d.ellipse((x, y - 10, x + 9, y - 1), fill=(250, 210, 60), outline=DARK)
        d.line((x + 4, y - 9, x + 4, y - 2), fill=RED)
        d.line((x + 1, y - 6, x + 8, y - 6), fill=RED)
    else:
        d.rectangle((x, y - 12, x + 9, y - 1), fill=RED, outline=DARK)
        d.line((x, y - 10, x + 9, y - 10), fill=WHITE)
        d.line((x, y - 3, x + 9, y - 3), fill=WHITE)


def level():
    img = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(img)
    for r in ROWS:
        girder(d, *r)
    girder(d, 200, 50, 244, 50)                               # hat platform
    ladder(d, 220, 56, at(1, 224))
    for i, ls in enumerate(LADDERS):
        for x, broken in ls:
            ladder(d, x, at(i, x + 4) + 6, at(i + 1, x + 4), broken)
    d.polygon([(218, 48), (226, 48), (222, 34)], fill=PINK, outline=WHITE)   # party hat
    d.point((222, 33), fill=YELLOW)
    return img


def hud(img, f, hi="025000"):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 22), fill="black")
    d.text((96, 4), "jaime", font=f, fill=WHITE)
    d.text((136, 4), ".stream", font=f, fill=CYAN)
    d.text((4, 4), "1UP", font=f, fill=RED)
    d.text((4, 13), "000000", font=f, fill=WHITE)
    d.text((204, 4), "HI", font=f, fill=RED)
    d.text((204, 13), hi, font=f, fill=WHITE)


STAR = ["..#..", "#####", ".###.", ".#.#.", "#...#"]   # 5x5 cartoon star


def stars(d, cx, cy):
    """A ring of five cartoon stars around (cx, cy), like the ones H3 drew in clip 2."""
    for dx, dy in [(-14, 2), (-8, -6), (0, -9), (8, -6), (14, 2)]:
        for j, row in enumerate(STAR):
            for i, c in enumerate(row):
                if c == "#":
                    d.point((cx + dx + i - 2, cy + dy + j - 2), fill=YELLOW)


# --- the four keyframes: camera y + what is where -------------------------------------------
def keyframes(spr):
    boss, front, back, lying = spr
    bx = 30                                                    # boss stands at the left of the top girder

    def k1(img, d):    # clip 1 start: the boss beside a full stack of drums, about to pick one up
        img.paste(boss, (bx, at(0, 60) - boss.height), boss)
        for x, y in [(110, 0), (121, 0), (132, 0), (115, -12), (126, -12)]:
            drum(d, x, at(0, x) + y)
        return 0

    def k2(img, d):    # clip 1 end / clip 2 start: bottom level, two thrown drums roll in from the left
        img.paste(front, (172, at(4, 182) - front.height), front)
        drum(d, 40, at(4, 44), side=True)
        drum(d, 86, at(4, 90), side=True)
        drum(d, 160, at(3, 164), side=True)
        return H - WIN

    def k3(img, d):    # clip 2 end / clip 3 start: jah climbed to girder 2, boss in view, stack lower
        img.paste(boss, (bx, at(0, 60) - boss.height), boss)
        for x, y in [(110, 0), (121, 0)]:
            drum(d, x, at(0, x) + y)
        img.paste(front, (190, at(1, 200) - front.height), front)   # facing us and the boss, free to react
        return 0

    def k4(img, d):    # clip 3 end: jah knocked flat with stars, scorch where the beam hit, boss smug
        img.paste(boss, (bx, at(0, 60) - boss.height), boss)
        for x, y in [(110, 0), (121, 0)]:
            drum(d, x, at(0, x) + y)
        img.paste(lying, (192, at(1, 206) - lying.height), lying)
        stars(d, 207, at(1, 206) - lying.height - 4)
        for x in range(150, 250, 3):                           # scorch line along girder 2
            d.point((x, at(1, x) - 1), fill=SMOKE)
        return 0

    return [k1, k2, k3, k4]


CAPTIONS = [   # one 15 s generation (Multiframe Reference): keyframes pinned at 0, 5, 10 and 15 s
    ("K1  0s", "Boss beside its drum stack, stage top.", "0-5s: it picks drums up and hurls them;", "camera scrolls down after the drums."),
    ("K2  5s", "Bottom level: jah looks up, the", "thrown drums roll in from the left.", "5-10s: he jumps them, climbs; camera up."),
    ("K3  10s", "jah on girder 2 facing the boss,", "stack down to two drums.", "10-15s: tantrum, stomp, beam; jah flinches."),
    ("K4  15s", "Beam hit: jah sits dazed, goofy grin,", "stars circling, scorch on girder.", "Boss smug. Game-over jingle."),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f = ImageFont.truetype(str(FONT), 8)
    spr = (
        sprite(BOSS_SRC, (148, 118, 432, 356), 64, (0, 0, 0), 90),
        sprite(SHEET, (30, 968, 196, 1280), 44, (255, 255, 255), 60, erase=[(140, 0, 166, 30)]),
        sprite(SHEET, (196, 4, 366, 226), 42, (255, 255, 255), 60),
        sprite(DAZED_SRC, (540, 295, 626, 382), 30, (0, 0, 0), 70),
    )
    frames = []
    for i, k in enumerate(keyframes(spr), 1):
        img = level()
        y0 = k(img, ImageDraw.Draw(img))
        win = img.crop((0, y0, W, y0 + WIN))
        hud(win, f)
        win = win.resize((W * S, WIN * S), Image.NEAREST)
        win.save(OUT / f"k{i}.png")
        frames.append(win)
    # review board: 2x2 keyframes at half size, four caption lines under each
    cf = ImageFont.truetype("arial.ttf", 18)
    pw, ph, cap = 384, 288, 104
    board = Image.new("RGB", (pw * 2 + 30, (ph + cap) * 2 + 30), (24, 24, 32))
    bd = ImageDraw.Draw(board)
    for i, (fr, lines) in enumerate(zip(frames, CAPTIONS)):
        x, y = 10 + (i % 2) * (pw + 10), 10 + (i // 2) * (ph + cap + 10)
        board.paste(fr.resize((pw, ph), Image.NEAREST), (x, y))
        for j, t in enumerate(lines):
            bd.text((x + 4, y + ph + 6 + j * 24), t, font=cf, fill=YELLOW if j == 0 else (230, 230, 230))
    board.save(OUT / "board.png")
    print(OUT, [s.size for s in spr])


if __name__ == "__main__":
    main()
