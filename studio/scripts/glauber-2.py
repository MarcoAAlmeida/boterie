"""The follow-up to the Glauber film, 1080 x 1920 (Marco, 2026-12-30: make it say "A Dalva tá danada, essa gaúcha agora dá hadouken", "don't make it obvious, play with the words"). No GPU.
A cordel in seven verses about hunger and rage; the sentence is inside its words, in order. At the end the other letters fall and what is left must be read aloud; Jaq's voice says the last word.

Usage: python -X utf8 studio/scripts/glauber-2.py [try <jpg> | mix | <scene>...]     -> outputs/last-fare/glauber-2/film/glauber-2.mp4;  try: a sheet of pictures;  mix: only the sound again;  <scene>: draw only these again
Camera, light, letters and instruments are those of ryo-glauber.py.
"""
import re
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
g, k7 = import_module("ryo-glauber"), import_module("ryo-kurosawa")
W, H = g.W, g.H = 1080, 1920
FPS, RATE, BEAT, S = g.FPS, g.RATE, g.BEAT, g.S
LF, OUT = k7.LF, k7.LF / "glauber-2/film"
PLAN = [("black", 3), ("star", 9), ("mute", 8), ("sea", 5), ("promise", 6), ("hunger", 8), ("rage", 8), ("axe", 6), ("fight", 16), ("throw", 9), ("white", 2), ("down", 6), ("run", 10), ("wall", 19), ("end", 5)]
AT = dict(zip([n for n, _ in PLAN], np.cumsum([0] + [b for _, b in PLAN]).tolist()))
FRAMES = sum(b for _, b in PLAN) * BEAT
# The words of each scene: (beat, lines, size, height on the screen). Every one is also a blow on the drum.
SAY = {"mute": [(3, ["ESTÁ"], 350, .80), (5, ["ESTÁ", "MUDA."], 350, .77)], "sea": [(2, ["NADA."], 430, .40)], "promise": [(2, ["PROMESSA."], 218, .80)],
       "hunger": [(1, ["MINGAU."], 285, .84), (5, ["CHÁ."], 520, .28)], "rage": [(2, ["TRAGO"], 390, .80), (4, ["TRAGO", "RAIVA."], 390, .76)], "down": [(3.5, ["QUEM?"], 350, .22)], "axe": [(1, ["CADA"], 440, .16), (3, ["MACHADO"], 262, .84)]}
POEM = ["[A] ESTRELA [D'ALVA]", "ES[TÁ] MU[DA]. [NADA].", "PROM[ESSA].", "MIN[GAU]. [CHÁ].", "TR[AGO] [RA]IVA.", "CA[DA] MAC[HADO]", "[OU QUEM]?"]
SHED = [8, 9, 10, 11, 12, 13, 14.5]                                        # the beat of "wall" on which each verse loses its other letters
JAQ = k7.JAQ                                                                # "Hadouken", her voice in the game
KEEP, NAME, WORKERS = {}, "glauber-2", 5


def once(key, make):
    if key not in KEEP:
        KEEP[key] = make()
    return KEEP[key]


def clip(path):
    def read():
        with av.open(str(LF / path / "s1.mp4")) as c:
            return [g.grey(f.to_image().convert("RGB")) for f in c.decode(video=0)]
    return once(path, read)


def past(name):
    return once(name, lambda: Image.open(LF / f"last-fare-lora-test-3/{k7.PAST[name]}.png").convert("L"))


def still(name):
    return once(name, lambda: g.grey(g.still(name).convert("RGB")))


def star(f, x, y, size):
    """The morning star, cut in wood"""
    r = int(size * 1.4) + 2
    x0, x1, y0, y1 = max(0, int(x - r)), min(W, int(x + r)), max(0, int(y - r)), min(H, int(y + r))
    if x0 >= x1 or y0 >= y1:
        return f
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = np.abs(xx - x), np.abs(yy - y)
    a, b = dx ** .62 + dy ** .62, ((dx + dy) / 1.5) ** .62 + (np.abs(dx - dy) / 1.5) ** .62
    ray = lambda s: (a < s ** .62) | (b < (s * .55) ** .62)
    f = f.copy()
    f[y0:y1, x0:x1] = np.where(ray(size), 255, np.where(ray(size * 1.35) | (np.hypot(dx, dy) < size * .42), 0, f[y0:y1, x0:x1]))
    return f


def sky(k):
    """The woodcut port, without the moon"""
    f = g.night(k, False)
    def moon():
        yy, xx = np.mgrid[0:H // 2, 0:W].astype(np.float32)
        return np.hypot(xx - W * .5, yy - H * .24) < 126
    f[:H // 2] = np.where(once("moon", moon), np.roll(f[:H // 2], 300, 1), f[:H // 2])
    return f


Z = 6.7                                                                     # pixels of the film for one of the game


def moves(who, action):
    """One move of the game as woodcuts: [(tick, black and white, mask, axis)], length"""
    def make():
        dalva = who == "dalva"
        t = (k7.GAME / ("Dalva/Anim.air" if dalva else "Ryo/Ryo.air")).read_text("latin-1")
        b = [b for b in re.split(r"\[Begin Action ", t, flags=re.I) if b.startswith(f"{action}]")][0]
        rows = [l.split(";")[0].split(",") for l in b.splitlines() if re.match(r"\s*\d+\s*,", l)]
        rows = [(*(int(v) for v in r[:5]), "H" in (r[5] if len(r) > 5 else "").upper()) for r in rows]
        if dalva:
            raw = {n: (im.convert("RGBA"), ax, .27027) for n, (im, ax) in import_module("ryo-moves").ikemen_sff.read(k7.GAME / "Dalva/Sprite.sff", {r[:2] for r in rows}).items()}
        else:
            info = once("ryo", lambda: __import__("json").loads((LF / "ryo-build/frames.json").read_text()))
            raw = {(x, y): (Image.open(LF / f"ryo-build/best/{x}-{y}.png").convert("RGBA"), info[f"{x}-{y}"]["axis"], 1 / info[f"{x}-{y}"]["scale"]) for x, y in {r[:2] for r in rows} if (LF / f"ryo-build/best/{x}-{y}.png").exists()}
        out, at = [], 0
        for a, i, dx, dy, d, flip in rows:
            if (a, i) in raw:
                im, axis, scale = raw[a, i]
                q = Z * scale
                im = im.resize((max(1, round(im.width * q)), max(1, round(im.height * q))), Image.LANCZOS)
                ax, ay = axis[0] * q, axis[1] * q
                if flip:
                    im, ax = im.transpose(Image.FLIP_LEFT_RIGHT), im.width - ax
                m = im.getchannel("A")
                g_ = np.asarray(im.convert("RGB").convert("L", (.36, .52, .12, 0)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
                yy, xx = np.mgrid[0:im.height, 0:im.width]
                cut = ((g_ + 16 * np.sin((yy + xx * .5) * .6) > (100 if dalva else 122)) * 255).astype(np.uint8)
                whole = Image.new("L", (im.width + 24, im.height + 24))
                whole.paste(m, (12, 12))
                black = Image.new("L", whole.size)
                black.paste(Image.fromarray(np.where(np.asarray(m) > 128, cut, 0).astype(np.uint8)), (12, 12))
                out.append((at, black, whole.filter(ImageFilter.MaxFilter(15)), (ax + 12 - dx * Z, ay + 12 - dy * Z)))
            at += d if d > 0 else 20
        return out, at
    return once(f"{who}{action}", make)


def pose(who, action, tick):
    rows, _ = moves(who, action)
    return [r for r in rows if r[0] <= tick][-1]


def stand(page, drawing, x, floor, mirror=False):
    _, im, m, (ax, ay) = drawing
    if mirror:
        im, m, ax = im.transpose(Image.FLIP_LEFT_RIGHT), m.transpose(Image.FLIP_LEFT_RIGHT), im.width - ax
    at = (int(x - ax), int(floor - ay))
    page.paste(0, at, m), page.paste(im, at, im.point(lambda v: 255 * (v > 0)))
    return page


def dust(f, k):
    return np.clip(f + np.random.default_rng(k).normal(0, 9, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1), 0, 255)


def axe(turn, split):
    page = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(page)
    for y in range(int(H * .62), H, 26):                                     # the block, with its grain
        d.line([(150, y), (W - 150, y + 6 * np.sin(y))], fill=255, width=9)
    if split:
        d.polygon([(W / 2 - 14, H * .60), (W / 2 + 14, H * .60), (W / 2 + 4, H)], fill=0)
        d.line([(W / 2 - 70, H * .61), (W / 2 - 34, H * .74)], fill=0, width=16), d.line([(W / 2 + 80, H * .61), (W / 2 + 30, H * .80)], fill=0, width=14)
    tool = Image.new("LA", (1500, 1500), (0, 0))
    t = ImageDraw.Draw(tool)
    t.line([(750, 1130), (1420, 760)], fill=(0, 255), width=74), t.line([(750, 1130), (1420, 760)], fill=(255, 255), width=46)
    for i in range(9):
        t.line([(800 + i * 68, 1096 - i * 37), (850 + i * 68, 1080 - i * 37)], fill=(0, 255), width=5)
    edge = [(740 + 290 * np.sin(v), 1190 + 140 * np.cos(v)) for v in np.linspace(-1.15, 1.15, 25)]
    blade = [(672, 1035), (820, 1035), (836, 1120), *edge[::-1], (656, 1120)]
    t.polygon(blade, fill=(255, 255)), t.line(blade + blade[:1], fill=(0, 255), width=12)
    t.line([(740 + 262 * np.sin(v), 1150 + 128 * np.cos(v)) for v in np.linspace(-1.0, 1.0, 25)], fill=(0, 255), width=7)
    t.ellipse((716, 1062, 776, 1100), fill=(0, 255))
    tool = tool.rotate(turn, Image.BICUBIC, center=(1420, 760))
    page.paste(tool.getchannel("L"), (-210, -140), tool.getchannel("A"))
    return page


# The fight, in beats: (beats, her move, her x from and to, his moves [(from beat, move)], his x from and to, beats of the blows)
FIGHT = [(2, 190, .20, .27, [(0, 0)], .84, .76, []),
         (2, 1400, .30, .44, [(0, 0), (.5, 5000), (1, 5010), (1.5, 5000)], .74, .80, [.5, 1, 1.5]),
         (2, 1200, .30, .46, [(0, 0), (1, 5030)], .78, .84, [1]),
         (2, 1310, .42, .50, [(0, 0), (1, 5070), (1.35, 5100), (1.6, 5110)], .80, .80, [1]),
         (2, 181, .46, .40, [(0, 5110), (.6, 5120)], .80, .80, []),
         (4, 3300, .38, .50, [(0, 0), *((.5 * i, (5000, 5010)[i % 2]) for i in range(1, 8))], .76, .84, [.5, 1, 1.5, 2, 2.5, 3, 3.5]),
         (2, 1100, .48, .17, [(0, 5030), (.5, 5010)], .82, .80, [])]


def act(j, beats, move, x0, x1, his, y0, y1):
    q = j / (beats * BEAT)
    page = Image.fromarray(once("dark", lambda: sky(0)).astype(np.uint8))
    go = [m for m in his if m[0] * BEAT <= j][-1]
    _, long = moves("dalva", move)
    stand(page, pose("ryo", go[1], (j - go[0] * BEAT) * 2.5 % 60 if go[1] == 0 else (j - go[0] * BEAT) * 2.2), W * (y0 + (y1 - y0) * q), H * .9, True)
    up = 190 * np.sin(np.pi * min(1, q * 1.25)) if move == 1100 else 0
    stand(page, pose("dalva", move, min(long - 1, q * long)), W * (x0 + (x1 - x0) * q), H * .9 - up)
    return page


def fight(n):
    k, blow = 0, 0
    for i, (beats, move, x0, x1, his, y0, y1, hits) in enumerate(FIGHT):
        for j in range(beats * BEAT):
            page = act(j, beats, move, x0, x1, his, y0, y1)
            last = [h for h in hits if h * BEAT <= j]
            since = j - last[-1] * BEAT if last else 99
            near = (0, .10, .16, .10, .30, .26, 0)[i]
            f = g.shoot(page, .54 if near else .5, .72 if near else .5, .95 - near, k, 260 + i, 3.2 if since < 5 else 1.0, 3 * (-1) ** (i + len(last)) if last else 0)
            if since < 2 and (move not in (1400, 3300) or last[-1] in (.5, 2, 3.5)):       # negative for an instant; never more than two in a second
                f = 255 - f
            if since < 11 and (move != 3300 or last[-1] in (1.5, 3, 3.5)):
                f = g.say(f, ["OU"], 300 + 22 * i, k, 270 + i + len(last), .30, (.72, .28)[(i + len(last)) % 2])
            yield dust(f, k)
            k += 1
    assert k == n


def down(n):
    """The ball comes in, and Ryo lies on his back"""
    for k in range(n):
        page = Image.fromarray(once("night2", lambda: sky(0)).astype(np.uint8))
        b = k / BEAT
        move, t0 = [m for m in ((0, 0), (1, 5030), (1.3, 5035), (1.75, 5050), (2.35, 5100), (2.8, 5110)) if m[0] <= b][-1][::-1]
        fly = np.clip((b - 1) / 1.35, 0, 1)
        stand(page, pose("ryo", move, (k - t0 * BEAT) * 2.2), W * (.56 + .10 * fly), H * .9 - 420 * np.sin(np.pi * fly), True)
        if b < 1.25:
            f = star(np.asarray(page).astype(np.float32), W * (-.1 + .62 * min(1, b)), H * .90 - 430, 330 if b < 1 else 330 + 1600 * (b - 1))
            page = Image.fromarray(f.astype(np.uint8))
        if b >= 1:
            stand(page, pose("dalva", 1600 if b < 3 else 195, 40 if b < 3 else (k - 3 * BEAT) * 1.5), W * .15, H * .9)
        f = g.shoot(page, .5, .5 + .22 * min(1, max(0, b - 2.4)), .95 - .12 * min(1, max(0, b - 2.4)), k, 295, 4 if 1 <= b < 1.5 or 2.35 <= b < 2.7 else 1, 3 * (b >= 1))
        if 1 <= b < 1.16:
            f = 255 - f
        yield dust(f, k)


def tiles():
    """The verses as letters: [(font, [(letter, belongs to the sentence, x)])]"""
    out = []
    for line in POEM:
        size = 236
        plain = re.sub(r"[\[\]]", "", line)
        font = ImageFont.truetype(g.FONT, size)
        size = int(size * min(1, 960 / font.getlength(plain)))
        font = ImageFont.truetype(g.FONT, size)
        x0, inside, n, row = (W - font.getlength(plain)) / 2, False, 0, []
        for c in line:
            if c in "[]":
                inside = c == "["
            else:
                row.append((c, inside, x0 + font.getlength(plain[:n])))
                n += 1
        out.append((font, row))
    return out


def wall(n):
    rows = tiles()
    for k in range(n):
        im = Image.new("L", (W, H), 0)
        d, r = ImageDraw.Draw(im), np.random.default_rng(k // 3)
        for v, (font, row) in enumerate(rows):
            if k < v * BEAT * .5:
                continue
            y, s = H * (.115 + .128 * v), k - SHED[v] * BEAT
            for i, (c, mine, x) in enumerate(row):
                fall = 0 if mine or s < 0 else 9 * s + 5.5 * s * s
                if fall < 1400:
                    d.text((x + r.integers(-3, 4), y + fall + r.integers(-3, 4)), c, font=font, fill=255, anchor="lm")
        f = np.asarray(im).astype(np.float32)
        late = np.random.default_rng(k)
        paper = 246 - f * .97 + late.normal(0, 8, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
        f = g.shoot(Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)), .5, .5, .985, k, 300, .5)
        if k >= SHED[-1] * BEAT:
            f = 255 - f                                                      # the last word turns the paper into night, once
        yield f


def shot(name, n):
    if name in ("black", "white"):
        for k in range(n):
            yield np.zeros((H, W), np.float32) if name == "black" else dust(np.full((H, W), 250, np.float32), k)
    elif name == "star":
        a, b = g.words(["A ESTRELA", "D'ALVA"], 236, 0, 3, .55), g.words(["CORDEL EM SETE VERSOS"], 104, 0, 4, .72)
        for k in range(n):
            f = star(sky(k), W * .5, H * (.25 + .28 * max(0, 1 - k / (BEAT * 3)) ** 2), 250 * min(1, .25 + k / (BEAT * 2.5)) * (1 + .07 * np.sin(k / 4)))
            f = g.shoot(Image.fromarray(f.astype(np.uint8)), .5, .5, .96, k, 200, .8)
            for w, top, low, at in ((a, .425, .675, 4), (b, .685, .755, 6)):
                if k >= at * BEAT:
                    f[int(top * H):int(low * H)] = 246 * (1 - w[int(top * H):int(low * H)])
            yield dust(f, k)
    elif name == "mute":
        fr = clip("ryo-kurosawa/take/c4")
        for k in range(n):
            i = min(3, k // (BEAT * 2))
            yield g.burn(g.shoot(fr[min(123, (44, 60, 72, 78)[i] + int((k % (BEAT * 2)) * .3))], (.525, .515, .53, .53)[i], (.5, .5, .5, .5)[i], (.30, .30, .315, .30)[i], k, 210 + i, 1.3), 1.25, k)
    elif name == "sea":
        im = still("title")
        for k in range(n):
            yield g.burn(g.shoot(im, .72 + .10 * k / n, .56, .24, k, 220, 2.0), 3.3 + 1.4 * k / n, k)
    elif name == "promise":
        im = still("intro-list")
        for k in range(n):
            yield g.burn(g.shoot(im, .70 + .05 * np.sin(k / 5), .55 + .12 * k / n, .27, k, 230, 1.8, -9), g.exposure(im, 90) * 1.05, k)
    elif name == "hunger":
        cell, desk = past("cell"), still("ending-desk")
        for k in range(n):
            first = k < BEAT * 4
            yield g.burn(g.shoot(cell, .49, .34, .27 - .0006 * k, k, 240, 1.4), g.exposure(cell, 92) * 1.0, k) if first else g.burn(g.shoot(desk, .31, .70, .23 - .0007 * (k - BEAT * 4), k, 241, 1.7, 5), g.exposure(desk, 90) * .95, k)
    elif name == "rage":
        fr = clip("ryo-kurosawa/take/n2")
        for k in range(n):
            i = min(3, k // (BEAT * 2))
            yield g.burn(g.shoot(fr[(20, 52, 86, 106)[i] + int(k % (BEAT * 2) * .6)], (.27, .72, .27, .5)[i], .56, (.29, .29, .24, .315)[i], k, 250 + i, 1.5 + .5 * i, (-1) ** i * 3), 1.15, k)
    elif name == "axe":
        for k in range(n):
            hit = k >= BEAT * 3
            f = np.asarray(axe(0 if hit else -62 + 10 * np.sin(k / 9) if k < BEAT * 2.6 else -62 * (1 - (k - BEAT * 2.6) / (BEAT * .4)) ** .5, hit)).astype(np.float32)
            f = g.shoot(Image.fromarray(f.astype(np.uint8)), .5, .5, .96, k, 255, 3.2 if 0 <= k - BEAT * 3 < 7 else .8)
            yield dust(255 - f if 0 <= k - BEAT * 3 < 2 else f, k)
    elif name == "fight":
        yield from fight(n)
    elif name == "down":
        yield from down(n)
    elif name == "throw":                                                    # the same blow again, and then at us
        c, d, e = clip("ryo-kurosawa/take/c6"), clip("ryo-kurosawa/take/n3"), clip("ryo-kurosawa/take/n5")
        for k in range(n):
            if k < BEAT * 5:
                i, j = divmod(k, BEAT * 2 if k < BEAT * 4 else BEAT * 4)
                i, j = (2, k - BEAT * 4) if k >= BEAT * 4 else (i, j)
                x, w = ((.50, .315), (.62, .22), (.42, .30))[i]
                im = c[62 + j] if j < 14 and i < 2 else d[min(20, max(0, j - 14 if i < 2 else j))]
                f = g.burn(g.shoot(im, x, (.5, .42, .5)[i], w, k, 280 + i, 2.4, (-1) ** i * 4), 1.5, k)
                yield 255 - f if i < 2 and 14 <= j < 16 else f
            else:
                q = (k - BEAT * 5) / (n - BEAT * 5 - 1)
                yield g.burn(g.shoot(e[int(6 + 117 * q ** .8)], .5, .5, .97, k, 285, 2.2), 1.35 + 5 * max(0, q - .75), k)
    elif name == "run":
        long = moves("dalva", 100)[1]
        for k in range(n):
            page = Image.fromarray(star(sky(k * 5), W * .7 - k * .9, H * .2, 170 + 8 * np.sin(k / 4)).astype(np.uint8))
            stand(page, pose("dalva", 100, (k * 2.1) % long), W * (.10 + .62 * k / n), int(H * .905))
            i = k // (BEAT * 4)
            yield dust(g.shoot(page, (.5, .30 + .45 * k / n, .5)[min(2, i)], (.5, .68, .5)[min(2, i)], (.95, .60, .95)[min(2, i)], k, 290 + i, 1.8), k)
    elif name == "wall":
        yield from wall(n)
    elif name == "end":
        for k in range(n):
            yield g.card(["DÁ NADA."], 270, k, 310) if k < BEAT * 3 else np.zeros((H, W), np.float32)


def pictures(name, n):
    for k, f in enumerate(shot(name, n)):
        at = [w for w in SAY.get(name, []) if k >= w[0] * BEAT]
        if at and not (name == "hunger" and at[-1][0] == 1 and k >= BEAT * 4):
            b, lines, size, y = at[-1]
            jolt = 1 + .22 * max(0, 1 - (k - b * BEAT) / 4)
            f = g.say(f, lines, int(size * jolt), k, int(100 + b), y)
        if k % 47 == 11 and name not in ("black", "white", "end"):
            f = f.copy()
            x = np.random.default_rng(k).integers(90, W - 90)
            f[:, x:x + 2] = 240
        yield np.clip(f, 0, 255).astype(np.uint8)


def draw(job):
    name, beats = job
    with av.open(str(OUT / f"{name}.mp4"), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "25", "preset": "fast", "bf": "0", "threads": "2"})
        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
        k = -1
        for k, f in enumerate(pictures(name, beats * BEAT)):
            p = av.VideoFrame.from_ndarray(np.ascontiguousarray(np.repeat(f[..., None], 3, 2)), format="rgb24")
            p.pts, p.time_base = k, Fraction(1, FPS)
            c.mux(v.encode(p))
        c.mux(v.encode())
    assert k + 1 == beats * BEAT, (name, k + 1)


def trial(job):
    name, beats = job
    SKY0 = once("sky0", lambda: KEEP.get("real sky", sky)(0))
    n = beats * BEAT
    many = {"wall": 9, "throw": 6, "fight": 22, "down": 6, "star": 3, "run": 4, "mute": 4, "hunger": 3, "rage": 4, "axe": 4}.get(name, 1 if name in ("black", "white", "end") else 2)
    want, out = {int(n * (q + .6) / many) for q in range(many)}, []
    now, blank = [0], np.zeros((H, W), np.float32)
    for where, what in ((g, "burn"), (g, "shoot"), (g, "say"), (sys.modules[__name__], "dust"), (sys.modules[__name__], "sky")):      # only the wanted pictures are worked out
        real = once(f"real {what}", lambda: getattr(where, what))
        setattr(where, what, lambda *a, real=real, **o: real(*a, **o) if now[0] in want else blank.copy())
    for key in ("dark", "night2"):
        KEEP[key] = SKY0
    todo = pictures(name, n)
    for k in range(n):
        now[0] = k
        f = next(todo)
        if k in want:
            im = Image.fromarray(f).resize((158, 281), Image.LANCZOS)
            ImageDraw.Draw(im).text((3, 3), f"{(AT[name] * BEAT + k) / FPS:.1f}", fill=128)
            out.append(im)
    return out


def sheet(path, *only):
    with ProcessPoolExecutor(5) as pool:
        got = [f for some in pool.map(trial, [p for p in PLAN if not only or p[0] in only]) for f in some]
    page = Image.new("L", (12 * 160, -(-len(got) // 12) * 284), 90)
    for i, f in enumerate(got):
        page.paste(f, (i % 12 * 160, i // 12 * 284))
    page.save(path, quality=92)


# ---------------------------------------------------------------- sound
def sound():
    n, rng = int(FRAMES / FPS * RATE), g.rng
    x, A = np.zeros((2, n)), AT

    def put(beat, s, vol=1.0, side=.5):
        i = int(beat * S * RATE)
        s = s[:max(0, n - i)]
        x[0, i:i + len(s)] += s * vol * (1 - side) * 1.4
        x[1, i:i + len(s)] += s * vol * side * 1.4

    def toque(a, b, vol=1.0):
        for p in np.arange(a, b, 2):
            for at, m, buzz, long in ((0, 53, .5, .3), (.25, 53, .5, .3), (.5, 51, 0, 1.1), (1, 53, 0, 1.1), (1.5, 51, 0, .5)):
                if p + at < b:
                    put(p + at, g.berimbau(m, buzz, long), .8 * vol, .42), put(p + at, g.caxixi(), .5 * vol, .6)

    def baiao(a, b, vol=1.0, full=True):
        for p in np.arange(a, b, 2):
            for at, low, h in ((0, 1, 1), (.75, 1, .8), (1, 0, .5), (1.5, 1, .55)):
                put(p + at, g.zabumba(low), h * vol)
            for q in range(8):
                put(p + q / 4, g.triangle(q % 4 == 2), .55 * vol, .75)
                if full:
                    put(p + q / 4 + abs(rng.normal(0, .008)), g.atabaque(50 if q % 3 else 45, q in (2, 5, 7)), (.75 if q in (0, 3, 6) else .4) * vol, .3)

    def play(a, notes, vol, end=1e9, voice=g.rabeca):
        for at, m, d in notes:
            if a + at < end:
                put(a + at, voice(m, min(d, end - a - at), vol), 1, .45)

    def blow(b, vol=1.0, slap=True):
        put(b, g.zabumba(), 1.6 * vol), put(b, g.atabaque(41), 1.2 * vol)
        if slap:
            put(b, g.atabaque(50, True), .9 * vol)

    # her tune: Ryo's from the first film turned upside down, in the same mode
    tune = [(0, 74, .5), (.5, 69, .5), (1, 66, 1), (2, 64, .5), (2.5, 66, .5), (3, 68, 1), (4, 69, .5), (4.5, 68, .5), (5, 66, .5), (5.5, 64, .5), (6, 62, 2)]
    reply = [(0, 62, 1), (1, 64, .5), (1.5, 66, .5), (2, 68, 1), (3, 69, .5), (3.5, 71, .5), (4, 72, .5), (4.5, 71, .5), (5, 69, .5), (5.5, 72, .5), (6, 74, 2)]
    put(1, g.berimbau(51, 0, 2.4)), put(2.25, g.berimbau(53, 0, 2.0), .9)
    toque(A["star"], A["mute"], .8), play(A["star"] + 1, tune, .9)
    toque(A["sea"] + 3, A["promise"], .6), toque(A["promise"], A["hunger"], .5)
    play(A["promise"], [(0, 69, 1.5), (1.5, 68, .5), (3, 66, 1), (4, 64, 1), (5, 62, 1)], .8)
    baiao(A["hunger"], A["rage"], .5, False), play(A["hunger"], reply, .8)
    for p in np.arange(A["rage"], A["axe"] + 2.5, .5):                         # nerves
        put(p, g.atabaque(45), .3 + .06 * (p - A["rage"]), .35)
    put(A["rage"] + 4, g.crowd(50, 4), 2.2), put(A["axe"], g.crowd(54, 3), 2.2)
    for name, words in SAY.items():                                          # every word is a blow
        if name != "down":
            for w in words:
                blow(A[name] + w[0], .9)
    hit = A["axe"] + 3
    t = np.arange(int(.5 * RATE)) / RATE
    put(hit, g.band(rng.normal(0, 1, len(t)), 250, 5000) * np.exp(-t * 30), 1.8), blow(hit, 1.3)
    a, b = A["fight"], A["throw"]
    baiao(a, b, .8), toque(a, b, .7), play(a, tune, 1.0), play(a + 8, reply, 1.05)
    at, i = a, 0
    for beats, move, *_, hits in FIGHT:
        for h in hits:
            blow(at + h, 1.05), put(at + h, g.crowd((62, 64, 66, 68, 69, 71, 72, 73, 74, 76, 78, 79)[i % 12], .45), 2.4)
            t = np.arange(int(.25 * RATE)) / RATE
            put(at + h, g.band(rng.normal(0, 1, len(t)), 200, 3500) * np.exp(-t * 26), .9)
            i += 1
        at += beats
    for p in np.arange(b - 2, b, .125):
        put(p, g.atabaque(47, p % .25 > 0), .3 + .3 * (p - b + 2), .4)
    for at in (14 / BEAT, 2 + 14 / BEAT, 4, 5):
        blow(b + at, 1.3), put(b + at, g.crowd(62, .9), 3), put(b + at, g.crowd(66, .9), 2.4), put(b + at, g.triangle(True), 1.5)
    long = 4 * S
    t = np.arange(int(long * RATE)) / RATE                                   # the light coming at us
    put(b + 5, g.band(rng.normal(0, 1, len(t)), 90, 2800) * (t / long) ** 2.2, 1.1), put(b + 5, g.crowd(62, 4), 2.6), put(b + 5, g.crowd(69, 4), 2.2)
    d = A["down"]
    for at, m in ((0, 51),):
        put(d + at, g.berimbau(m, 0, .9), .8)
    blow(d + 1, 1.4), put(d + 1, g.crowd(66, .8), 3), blow(d + 2.35, 1.2, False), put(d + 2.7, g.zabumba(), .7), put(d + 3.5, g.berimbau(53, 0, 1.6), .9), put(d + 3.5, g.atabaque(43), 1)
    a, b = A["run"], A["wall"]
    baiao(a, b, 1.0), toque(a, b, .8), play(a, tune, 1.05, b), play(a, tune, 1.8, b, g.crowd), play(a + 8, reply, 1.05, b)
    w = A["wall"]
    for i in range(7):                                                       # the verses arrive, then lose their letters
        put(w + i * .5, g.atabaque(43 + i), .9), put(w + i * .5, g.caxixi(1.2), .7)
        put(w + SHED[i], g.berimbau((51, 53, 51, 53, 56, 58, 63)[i], 0, 1.3), .9), put(w + SHED[i], g.caxixi(1.4), .8)
    toque(w + 4, w + 8, .45)
    put(A["end"], g.zabumba(), 1.8), put(A["end"], g.atabaque(38), 1.5), put(A["end"] + 1.5, g.berimbau(51, 0, 1.8), .9)
    x = g.hall(x, .9, .22, 150, 4500)
    i, j = int(A["white"] * S * RATE), int(d * S * RATE)
    x[:, i:j] *= np.interp(np.arange(j - i), (0, .05 * RATE), (1, 0))
    x = np.tanh(x * .85)
    x = x / np.abs(x).max() * .74
    with wave.open(str(JAQ), "rb") as f:                                     # Jaq's own take, whole
        assert f.getsampwidth() == 2
        v = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, f.getnchannels()).mean(1) / 32768
        v = np.interp(np.arange(int(len(v) * RATE / f.getframerate())) * f.getframerate() / RATE, np.arange(len(v)), v)
    start = int((w + SHED[-1]) * S * RATE)
    loud = np.nonzero(np.abs(v) > .1 * np.abs(v).max())[0][0]
    start -= min(loud, int(.3 * RATE))
    v = v / np.abs(v).max() * .74
    print("voice", round(start / RATE, 2), "to", round((start + len(v)) / RATE, 2))
    both = g.hall(np.stack([np.pad(v, (0, RATE))] * 2), 1.4, .3, 150, 5000)
    both = both / np.abs(both).max() * .74
    stop = min(n, start + both.shape[1])
    x[:, start:stop] = x[:, start:stop] * .45 + both[:, :stop - start]
    t = np.arange(n) / RATE
    x += g.band(rng.normal(0, 1, n), 300, 5000) * .007 * (t > .3)
    x *= np.interp(t, (0, .2, n / RATE - .5, n / RATE), (0, 1, 1, 0))
    return (x / np.abs(x).max() * .82).astype(np.float32)


def main(only):
    OUT.mkdir(parents=True, exist_ok=True)
    if only != ["mix"]:
        jobs = sorted((p for p in PLAN if not only or p[0] in only), key=lambda p: -p[1])
        with ProcessPoolExecutor(WORKERS) as pool:
            list(pool.map(draw, jobs))
    s = sound()
    with av.open(str(OUT / f"{NAME}.mp4"), "w", options={"movflags": "faststart"}) as c:
        out, base = None, 0
        for name, _ in PLAN:
            with av.open(str(OUT / f"{name}.mp4")) as i:
                v = i.streams.video[0]
                if out is None:
                    out, a = c.add_stream_from_template(v), c.add_stream("aac", rate=RATE, layout="stereo")
                    a.bit_rate = 224000
                tick, k = Fraction(1, FPS) / v.time_base, 0
                for p in i.demux(v):
                    if p.dts is not None:
                        p.pts, p.dts, p.stream = int(p.pts + base * tick), int(p.dts + base * tick), out
                        c.mux(p)
                        k += 1
                base += k
        for i in range(0, s.shape[1], 1024):
            p = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[:, i:i + 1024]), format="fltp", layout="stereo")
            p.sample_rate, p.pts, p.time_base = RATE, i, Fraction(1, RATE)
            c.mux(a.encode(p))
        c.mux(a.encode())
    print("frames", base, "of", FRAMES, "sound", round(s.shape[1] / RATE, 2), "loudness each 3 s", [round(100 * float(np.sqrt((s[:, i:i + 3 * RATE] ** 2).mean()))) for i in range(0, s.shape[1], 3 * RATE)])


if __name__ == "__main__":
    if sys.argv[1:2] == ["try"]:
        sheet(*sys.argv[2:])
    else:
        main(sys.argv[1:])
