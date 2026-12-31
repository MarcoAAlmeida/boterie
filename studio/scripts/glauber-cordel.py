"""A Peleja da Gaúcha com o Homem da Luz, 1080 x 1920 (Marco, 2026-12-30, on glauber-2: "make it plainer, it's not a riddle, it's a cordel, for godssake. Animations were good"). No GPU.
Four sextilhas (lines of seven syllables, rhyme on the 2nd, 4th and 6th) and a refrain that says it: "A Dalva tá danada [...] essa gaúcha agora dá hadouken!"

Usage: python -X utf8 studio/scripts/glauber-cordel.py [try <jpg> [scene...] | mix | <scene>...]     -> outputs/last-fare/glauber-2/cordel/cordel.mp4
"""
import sys
import wave
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
b = import_module("glauber-2")
g, W, H, BEAT, S, FPS, RATE, once, stand, pose, moves = b.g, b.W, b.H, b.BEAT, b.S, b.FPS, b.RATE, b.once, b.stand, b.pose, b.moves
VERSES = [("Meu povo, preste atenção", "no que agora eu vou contar:"), ("Dalva, de quepe amarelo,", "veio no porto parar"), ("e viu um homem de branco", "que fez a noite brilhar."),
          ("— Bah, que luz é essa, moço?", "Me ensina, que eu quero ter!"), ("— Da sua conta não é,", "e nem queira se meter!"), ("Pra quê? Falou com a gaúcha!", "Aí é que eu quero ver."),
          ("Deu pernada, deu rasteira,", "deu no alto, deu no chão,"), ("o Ryo caiu sentado", "sem saber por que razão."), ("Levantou, bateu a roupa", "e lhe ensinou a lição."),
          ("Juntou as mãos na cintura,", "fechou a cara, e então…"), ("clareou o porto inteiro", "feito noite de São João!"), ("Corre a notícia no cais", "e já virou um refrão:")]
REFRAIN = [(0, "A DALVA TÁ DANADA,"), (4, "NÃO TEM MEDO DE NINGUÉM:"), (8, "ESSA GAÚCHA AGORA"), (12, "DÁ HADOUKEN!")]
PLAN = [("title", 9), *((f"v{i}", 6) for i in range(10)), ("throw", 9), ("white", 1), ("v10", 7), ("v11", 6), ("refrain", 20), ("end", 4)]
b.PLAN, b.SAY, b.NAME, b.OUT, b.WORKERS = PLAN, {}, "cordel", b.LF / "glauber-2/cordel", 3
b.AT = AT = dict(zip([n for n, _ in PLAN], np.cumsum([0] + [q for _, q in PLAN]).tolist()))
b.FRAMES = FRAMES = sum(q for _, q in PLAN) * BEAT
FLOOR = H * .9
WANT = set()


def strip(f, lines, k, top=.035, at=(0, 2)):
    """The verse on a strip of paper, one line on each strong beat"""
    def make():
        out = []
        for i, t in enumerate(lines):
            im = Image.new("L", (W, H))
            size = 100
            while ImageFont.truetype(g.FONT, size).getlength(t) > 990:
                size -= 2
            ImageDraw.Draw(im).text((W / 2, H * top + 78 + 124 * i), t, font=ImageFont.truetype(g.FONT, size), fill=255, anchor="mm")
            out.append(np.asarray(im).astype(np.float32) / 255)
        return out
    ink = once(("strip",) + tuple(lines), make)
    y0, y1 = int(H * top), int(H * top) + 40 + 124 * len(lines)
    edge = (5 * np.sin(np.arange(W) / 37) + 4 * np.sin(np.arange(W) / 11)).astype(int)
    rows = np.arange(H)[:, None]
    f = np.where((rows > y0 + edge - 9) & (rows < y1 + edge + 9), 0, f)
    f = np.where((rows > y0 + edge) & (rows < y1 + edge), 246, f)
    for m, a in zip(ink, at):
        if k >= a * BEAT:
            f = f * (1 - m) + 6 * m
    return f


def flags(page, k, y=.285):
    """Bandeirinhas and paper balloons of São João"""
    d = ImageDraw.Draw(page)
    for row, (y0, sag, way) in enumerate(((y, 70, 1), (y + .055, 95, -1))):
        pts = [(x, H * y0 + sag * np.sin(np.pi * x / W) + 7 * np.sin(k / 9 + x / 160)) for x in range(-20, W + 60, 20)]
        d.line(pts, fill=0, width=13), d.line(pts, fill=255, width=5)
        for i, x in enumerate(range(20 + 40 * row, W, 92)):
            yy = H * y0 + sag * np.sin(np.pi * x / W) + 7 * np.sin(k / 9 + x / 160)
            s = 9 * np.sin(k / 7 + i * 1.7) * way
            d.polygon([(x - 33, yy), (x + 33, yy), (x + 31 + s, yy + 82), (x + s, yy + 56), (x - 31 + s, yy + 82)], fill=0)
            if (i + row) % 2:
                d.polygon([(x - 23, yy + 8), (x + 23, yy + 8), (x + 21 + s, yy + 66), (x + s, yy + 44), (x - 21 + s, yy + 66)], fill=255)
            else:
                d.line([(x - 23, yy + 8), (x + 23, yy + 8), (x + 21 + s, yy + 66), (x + s, yy + 44), (x - 21 + s, yy + 66), (x - 23, yy + 8)], fill=255, width=6)
    for i, (x, sz) in enumerate(((.17, 62), (.83, 78), (.55, 44))):
        yy = H * (.60 - .09 * i) - (k * (1.0 + .3 * i)) % 260
        xx = W * x + 14 * np.sin(k / 17 + i)
        for grow, c in ((1.22, 0), (1, 255)):
            z = sz * grow
            d.polygon([(xx, yy - z * 1.3), (xx + z, yy), (xx, yy + z * 1.3), (xx - z, yy)], fill=c)
        d.line([(xx - sz, yy), (xx + sz, yy)], fill=0, width=6), d.line([(xx, yy - sz * 1.3), (xx, yy + sz * 1.3)], fill=0, width=6)
    return page


def rocket(f, x, y, j):
    """A firework: rays that open and thin out"""
    if not 0 <= j < 16:
        return f
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(14):
        a = i * np.pi / 7 + .2
        r0, r1 = 30 + 13 * j, 60 + 26 * min(j, 9)
        if r1 > r0:
            for w, c in ((17, 0), (9, 255)):
                d.line([(x + r0 * np.cos(a), y + r0 * np.sin(a)), (x + r1 * np.cos(a), y + r1 * np.sin(a))], fill=c, width=w)
    return np.asarray(im).astype(np.float32)


def page_(k=0):
    return Image.fromarray(once("still sky", lambda: b.sky(0)).astype(np.uint8))


def loop(who, move, k, speed=2.4):
    return pose(who, move, (k * speed) % moves(who, move)[1])


def once_(who, move, q):
    """A move from its start to its end while q goes from 0 to 1"""
    long = moves(who, move)[1]
    return pose(who, move, min(long - 1, max(0, q) * long))


def verse(i, n):
    for k in range(n):
        if WANT and k not in WANT:                                           # a preview draws only what it shows
            yield None
            continue
        q, t = k / n, k / BEAT                                               # t: beats
        p, cam, ball, neg, shake, lean = page_(), (.5, .5, .97), None, False, .8, 0
        if i == 0:                                                           # she walks in
            stand(p, loop("dalva", 20, k, 2.0), W * (-.12 + .52 * q), FLOOR)
        elif i == 1:
            stand(p, once_("dalva", 190, q * 1.15), W * .42, FLOOR)
            cam = (.5, .5 + .10 * q, .97 - .20 * q)
        elif i == 2:                                                         # he throws his light out to sea
            stand(p, once_("ryo", 1000, (k % (3 * BEAT)) / (3 * BEAT)), W * .30, FLOOR)
            c = (k % (3 * BEAT)) - 17
            ball = (W * .50 + 34 * c, FLOOR - 415, 210) if c >= 0 else None
        elif i == 3:
            stand(p, loop("ryo", 0, k), W * .72, FLOOR, True), stand(p, once_("dalva", 181, q), W * .30, FLOOR)
            cam = (.48, .62, .90 - .08 * q)
        elif i == 4:
            stand(p, loop("dalva", 0, k), W * .22, FLOOR), stand(p, loop("ryo", 195, k, 1.6) if once("has195", lambda: has("ryo", 195)) else loop("ryo", 0, k), W * .72, FLOOR, True)
            cam = (.62, .62, .86 - .12 * q)
        elif i == 5:
            stand(p, loop("ryo", 0, k), W * .80, FLOOR, True), stand(p, once_("dalva", 195, q) if t < 3 else loop("dalva", 0, k, 3), W * .30, FLOOR)
            z = min(1, max(0, t - 3) * 3)
            cam, neg, shake = (.5 - .08 * z, .5 + .15 * z, .97 - .27 * z), 0 <= k - 3 * BEAT < 2, 2.5 if z else .8
        elif i == 6:                                                         # kick, slide, high kicks: two beats each
            j, m = divmod(k, BEAT * 2)
            u = m / (BEAT * 2)
            hits = ((.5, 1, 1.5), (1.0,), (.5, 1, 1.5))[j]
            last = [h for h in hits if h * BEAT <= m]
            since = m - last[-1] * BEAT if last else 99
            hit = (5000, 5010)[len(last) % 2]
            if j == 1:
                r = pose("ryo", 5070, (m - BEAT) * 2) if last and since < 6 else pose("ryo", 5100 if since < 10 else 5110, 0) if last else loop("ryo", 0, k)
                stand(p, r, W * .74, FLOOR, True)
            else:
                stand(p, pose("ryo", hit, since * 2) if last else loop("ryo", 0, k), W * (.72 + .04 * u), FLOOR, True)
            stand(p, once_("dalva", (1400, 1310, 3300)[j], u if j < 2 else u * .5), W * ((.28, .34, .32)[j] + .10 * u), FLOOR)
            cam, shake, lean = (.55, .60, .86), 3.2 if since < 5 else 1, 3 * (-1) ** (j + len(last)) if last else 0
            neg = since < 2 and last[-1] == hits[0]
        elif i == 7:                                                         # he sits there
            r = pose("ryo", 5070, k * 2) if t < .6 else pose("ryo", 5070, 999)
            drop = (r[3][1] - r[2].getbbox()[3]) * min(1, t / .6) ** 2           # down to the floor
            stand(p, r, W * .66, FLOOR + 34 * min(1, t / .6) + drop, True), stand(p, loop("dalva", 0, k) if t < 3 else once_("dalva", 181, (t - 3) / 3), W * .20, FLOOR)
            cam = (.54, .5 + .18 * q, .97 - .25 * q)
        elif i == 8:                                                         # up again, and side by side
            if t < 2:
                stand(p, once_("ryo", 5120, t / 2), W * .66, FLOOR, True), stand(p, loop("dalva", 0, k), W * .22, FLOOR)
            else:
                u = ((k - 2 * BEAT) % (2 * BEAT)) / (2 * BEAT)
                stand(p, once_("ryo", 1000, u), W * .60, FLOOR), stand(p, once_("dalva", 1600, u if t >= 4 else u * .55), W * .16, FLOOR)
                c = (k - 2 * BEAT) % (2 * BEAT) - 12
                ball = (W * .78 + 34 * c, FLOOR - 415, 190) if c >= 0 else None
        elif i == 9:
            fr = b.clip("ryo-kurosawa/take/c6")
            f = g.burn(g.shoot(fr[min(61, int(6 + 55 * q))], .50 + .02 * q, .5, .315 - .05 * q, k, 280, 1.8), 1.4, k)
            yield strip(f, VERSES[i], k, .82)                                 # below, so that her face is free
            continue
        elif i == 10:                                                        # the ball comes, he flies, and the whole port lights up
            m, t0 = [z for z in ((0, 0), (1, 5030), (1.3, 5035), (1.75, 5050), (2.35, 5100), (2.8, 5110)) if z[0] <= t][-1][::-1]
            fly = np.clip((t - 1) / 1.35, 0, 1)
            if t >= 1.5:
                flags(p, k)
            stand(p, pose("ryo", m, (k - t0 * BEAT) * 2.2), W * (.60 + .12 * fly), FLOOR - 380 * np.sin(np.pi * fly), True)
            stand(p, pose("dalva", 1600, 40) if t < 3 else once_("dalva", 195, (t - 3) / 2), W * .18, FLOOR)
            if t < 1.25:
                ball = (W * (-.1 + .66 * min(1, t)), FLOOR - 430, 330 if t < 1 else 330 + 1500 * (t - 1))
            neg, shake, lean = 1 <= t < 1.16, 4 if 1 <= t < 1.5 or 2.35 <= t < 2.7 else 1, 2 if 1 <= t < 3 else 0
        elif i == 11:
            flags(p, k)
            stand(p, loop("dalva", 100, k, 2.1), W * (-.1 + 1.1 * q), FLOOR)
        f = np.asarray(p).astype(np.float32)
        if ball:
            f = b.star(f, *ball)
        if i in (10, 11):
            for z, (x, y) in enumerate(((.25, .50), (.75, .44), (.5, .56), (.2, .42))):
                f = rocket(f, W * x, H * y, (k - (24 + 15 * z if i == 10 else 8 + 17 * z)))
        f = g.shoot(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), *cam, k, 400 + i, shake, lean)
        yield strip(b.dust(255 - f if neg else f, k), VERSES[i], k)


def has(who, move):
    try:
        return bool(moves(who, move)[0])
    except IndexError:
        return False


def refrain(n):
    """Everybody sings, she fights, and on the last line he goes down"""
    turns = (1400, 1300, 3300)
    for k in range(n):
        if WANT and k not in WANT:                                           # a preview draws only what it shows
            yield None
            continue
        t, p = k / BEAT, page_()
        flags(p, k, .43)
        if t < 12:
            j = int(t // 4)
            u = (k - j * 4 * BEAT) / (4 * BEAT)
            stand(p, loop("ryo", 0, k) if (t % 1) > .45 else pose("ryo", (5000, 5010)[int(t) % 2], 4), W * .72, FLOOR, True)
            stand(p, once_("dalva", turns[j], (u * (2 if j < 2 else .8)) % 1), W * .34, FLOOR)
        else:
            q = t - 12
            m, t0 = [z for z in ((0, 0), (1, 5030), (1.3, 5035), (1.75, 5050), (2.35, 5100), (2.8, 5110)) if z[0] <= q][-1][::-1]
            fly = np.clip((q - 1) / 1.35, 0, 1)
            stand(p, pose("ryo", m, (q - t0) * BEAT * 2.2), W * (.68 + .05 * fly), FLOOR - 330 * np.sin(np.pi * fly), True)
            stand(p, once_("dalva", 1600, min(.62, q * .5)) if q < 3 else once_("dalva", 190, (q - 3) / 4), W * .24, FLOOR)
        f = np.asarray(p).astype(np.float32)
        if 12.5 <= t < 13.2:
            f = b.star(f, W * (.44 + .5 * (t - 12.5)), FLOOR - 430, 240)
        for z in range(10):
            f = rocket(f, W * (.2, .8, .5, .3, .7)[z % 5], H * (.52, .56, .50, .58, .54)[z % 5], k - (13 * BEAT + z * 9))
        f = g.shoot(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), .5, .5, .97, k, 420, 2.4 if t % 1 < .3 else .9)
        if 13 <= t < 13.16:
            f = 255 - f
        lines = [(a, x) for a, x in REFRAIN]
        yield strip(b.dust(f, k), [x for _, x in lines], k, .03, [a for a, _ in lines])


def cover():
    """The booklet: title, a picture in a frame"""
    im = Image.new("L", (W, H), 244)
    p = page_()
    stand(p, pose("ryo", 0, 0), W * .76, FLOOR, True), stand(p, pose("dalva", 0, 0), W * .26, FLOOR)
    f = b.star(np.asarray(p).astype(np.float32), W * .5, H * .47, 300)
    p = Image.fromarray(f.astype(np.uint8)).crop((0, int(H * .30), W, int(H * .97))).resize((880, 1048), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle((60, 60, W - 60, H - 60), outline=10, width=14), d.rectangle((86, 86, W - 86, H - 86), outline=10, width=4)
    im.paste(0, (90, 610, 990, 1678)), im.paste(p, (100, 620))
    def line(t, y, most):
        s = 220
        while ImageFont.truetype(g.FONT, s).getlength(t) > most:
            s -= 2
        d.text((W / 2, y), t, font=ImageFont.truetype(g.FONT, s), fill=8, anchor="mm")
    line("A PELEJA DA GAÚCHA", 225, 860), line("COM O", 350, 170), line("HOMEM DA LUZ", 475, 800), line("LITERATURA DE CORDEL", 1762, 560)
    return im


old = b.shot


def shot(name, n):
    if name == "title":
        c = once("cover", cover)
        for k in range(n):
            yield b.dust(g.shoot(c, .5, .5, 1 - .0 * k, k, 390, .0) * min(1, .15 + k / 10), k)
    elif name == "refrain":
        yield from refrain(n)
    elif name == "end":
        for k in range(n):
            yield g.card(["FIM"], 420, k, 430) if k < BEAT * 3 else np.zeros((H, W), np.float32)
    elif name[0] == "v":
        yield from verse(int(name[1:]), n)
    else:
        yield from old(name, n)


b.shot = shot


def small(job):
    name, ks = job
    WANT.clear(), WANT.update(ks)
    out = []
    for k, f in enumerate(shot(name, dict(PLAN)[name] * BEAT)):
        if k in WANT:
            im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((213, 379), Image.LANCZOS)
            ImageDraw.Draw(im).text((4, 366), f"{name} {(AT[name] * BEAT + k) / FPS:.1f}", fill=128)
            out.append(im)
        if k >= max(ks):
            return out


def sheet(path, *only):
    from concurrent.futures import ProcessPoolExecutor
    want = [(n, [int(q * BEAT * z) for z in ((.6,) if n in ("title", "white", "end") else np.linspace(.06, .97, 9) if n == "refrain" else (.1, .3, .6, .9) if n in ("v6", "v8", "v10") else (.3, .55, .9))]) for n, q in PLAN if not only or n in only]
    with ProcessPoolExecutor(3) as pool:
        got = [f for some in pool.map(small, want) for f in some]
    page = Image.new("L", (9 * 214, -(-len(got) // 9) * 381), 90)
    for i, f in enumerate(got):
        page.paste(f, (i % 9 * 214, i // 9 * 381))
    page.save(path, quality=90)


def sound():
    n, rng = int(FRAMES / FPS * RATE), g.rng
    x, A = np.zeros((2, n)), AT

    def put(beat, v, vol=1.0, side=.5):
        i = int(beat * S * RATE)
        v = v[:max(0, n - i)]
        x[0, i:i + len(v)] += v * vol * (1 - side) * 1.4
        x[1, i:i + len(v)] += v * vol * side * 1.4

    def baiao(a, e, vol=1.0, full=True):
        for p in np.arange(a, e, 2):
            for at, low, h in ((0, 1, 1), (.75, 1, .8), (1, 0, .5), (1.5, 1, .55)):
                put(p + at, g.zabumba(low), h * vol)
            for q in range(8):
                put(p + q / 4, g.triangle(q % 4 == 2), .50 * vol, .75)
                if full:
                    put(p + q / 4 + abs(rng.normal(0, .008)), g.atabaque(50 if q % 3 else 45, q in (2, 5, 7)), (.7 if q in (0, 3, 6) else .35) * vol, .3)

    def sing(a, notes, vol, voice=g.rabeca, end=None):                       # seven syllables to a line, the last one long
        for i, m in enumerate(notes):
            d = .25 if i < len(notes) - 1 else (end or 1.2)
            put(a + i * .25, voice(m, d, vol), 1, .45)

    def blow(at, vol=1.0):
        put(at, g.zabumba(), 1.6 * vol), put(at, g.atabaque(41), 1.2 * vol), put(at, g.atabaque(50, True), .9 * vol)
        t = np.arange(int(.25 * RATE)) / RATE
        put(at, g.band(rng.normal(0, 1, len(t)), 200, 3500) * np.exp(-t * 26), .9 * vol)

    up, down_, high, home = (62, 66, 69, 69, 71, 69, 66), (69, 69, 68, 66, 64, 66, 64), (69, 72, 74, 72, 71, 69, 71), (71, 69, 68, 66, 64, 64, 62)
    # the cover: the singer tunes up and calls the people
    for at, m in ((.5, 51), (1.5, 53), (2.5, 51)):
        put(at, g.berimbau(m, 0, 1.3), .9)
    sing(3, up, 1.0), sing(6, home, 1.0), baiao(5, 9, .6, False)
    a = A["v0"]
    for i in range(10):
        at = a + 6 * i
        baiao(at, at + 6, (.55, .6, .7, .7, .7, .8, 1, .7, .8, .75)[i], i > 0)
        last = i % 3 == 2
        sing(at, (up, high, up)[i % 3], 1.0), sing(at + 3, home if last else down_, 1.0)
        for q in (0, 2):
            put(at + q, g.caxixi(1.3), .7)
    for at in (17 / BEAT, 3 + 17 / BEAT):                                    # his light
        put(A["v2"] + at, g.triangle(True), 1.2), put(A["v2"] + at, g.crowd(66, .8), 1.6)
    put(A["v5"] + 3, g.crowd(62, .5), 2.6), blow(A["v5"] + 3)
    for at in (.5, 1, 1.5, 3, 4.5, 5, 5.5):
        blow(A["v6"] + at, 1.0), put(A["v6"] + at, g.crowd(62 + int(at * 2), .4), 2.2)
    put(A["v7"] + .6, g.zabumba(), 1.8), put(A["v7"] + 1.2, g.crowd(57, 1.2), 1.6)
    for at in (2 + 12 / BEAT, 4 + 12 / BEAT):
        put(A["v8"] + at, g.triangle(True), 1.2), put(A["v8"] + at, g.crowd(66, .8), 1.6)
    c = A["throw"]
    for p in np.arange(c - 3, c + 1, .125):
        put(p, g.atabaque(47, p % .25 > 0), .22 + .16 * (p - c + 3), .4)
    for at in (14 / BEAT, 2 + 14 / BEAT, 4, 5):
        blow(c + at, 1.2), put(c + at, g.triangle(True), 1.4)
    put(c + 4, g.crowd(62, .9), 2.4), put(c + 5, g.crowd(62, 4), 2.4), put(c + 5, g.crowd(69, 4), 2.0)
    t = np.arange(int(4 * S * RATE)) / RATE
    put(c + 5, g.band(rng.normal(0, 1, len(t)), 90, 2800) * (t / t[-1]) ** 2.2, .9)
    d = A["v10"]
    blow(d + 1, 1.3), blow(d + 2.35, 1.0), put(d + 1, g.crowd(66, .8), 2.6)
    e = A["v11"]
    baiao(d + 1, e, .8), baiao(e, A["refrain"], 1.0), sing(d + 1, up, 1.0), sing(d + 4, home, 1.0), sing(e, high, 1.0), sing(e + 3, down_, 1.0)
    for z in range(4):                                                       # fireworks
        for at in (d + (24 + 15 * z) / BEAT, e + (8 + 17 * z) / BEAT):
            t = np.arange(int(.5 * RATE)) / RATE
            put(at, g.band(rng.normal(0, 1, len(t)), 120, 2400) * np.exp(-t * 11), .55, .2 + .2 * z)
    r = A["refrain"]                                                         # everybody
    baiao(r, r + 12, 1.1), baiao(r + 14, r + 20, 1.1)
    words = (((0, 62), (.5, 66), (1, 69), (1.5, 69), (2, 71), (2.5, 69)), ((0, 69), (.5, 72), (1, 71), (1.5, 69), (2, 68), (2.5, 66), (2.75, 69)), ((0, 74), (.5, 72), (1, 71), (1.5, 69), (2, 68), (2.5, 66)), ((0, 62),))
    for j, line in enumerate(words):
        for i, (at, m) in enumerate(line):
            long = (line[i + 1][0] - at) if i + 1 < len(line) else 1.3 if j < 3 else .45
            put(r + 4 * j + at, g.crowd(m, long), 3.0), put(r + 4 * j + at, g.crowd(m + (7 if j == 2 else 0), long), 1.4, .3), put(r + 4 * j + at, g.rabeca(m, long), .8)
    for at in (13, 14.35):
        blow(r + at, 1.3)
    sing(r + 15.5, up, 1.1), sing(r + 17.5, home, 1.1, end=2.2), put(r + 15.5, g.crowd(69, 1.8), 2), put(r + 17.5, g.crowd(62, 2.2), 2.4)
    for z in range(10):
        t = np.arange(int(.5 * RATE)) / RATE
        put(r + 13 + z * 9 / BEAT, g.band(rng.normal(0, 1, len(t)), 120, 2400) * np.exp(-t * 11), .45, .2 + .15 * (z % 5))
    put(A["end"], g.zabumba(), 1.8), put(A["end"], g.atabaque(38), 1.5), put(A["end"], g.triangle(True), 1.2), put(A["end"] + .75, g.zabumba(), 1.4)
    x = g.hall(x, .9, .22, 150, 4500)
    x = np.tanh(x * .85)
    x = x / np.abs(x).max() * .74
    with wave.open(str(b.JAQ), "rb") as f:
        v = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
        assert f.getframerate() == RATE and f.getnchannels() == 1
    first = np.nonzero(np.abs(v) > .1 * np.abs(v).max())[0][0]
    both = g.hall(np.stack([np.pad(v, (0, RATE))] * 2), 1.4, .3, 150, 5000)
    both = both / np.abs(both).max() * .76
    for at in (c + 14 / BEAT - .35, r + 12.55):                              # Jaq's whole take, both times
        i = max(0, int(at * S * RATE) - first)
        j = min(n, i + both.shape[1])
        x[:, i:j] *= np.interp(np.arange(j - i) / RATE, (0, .06, 1.1, 1.5), (1, .45, .45, 1))
        x[:, i:j] += both[:, :j - i]
        print("voice at", round(i / RATE, 2))
    t = np.arange(n) / RATE
    x += g.band(rng.normal(0, 1, n), 300, 5000) * .006 * (t > .3)
    x *= np.interp(t, (0, .2, n / RATE - .5, n / RATE), (0, 1, 1, 0))
    return (x / np.abs(x).max() * .84).astype(np.float32)


b.sound = sound
if __name__ == "__main__" and sys.argv[1:2] == ["try"]:
    sheet(*sys.argv[2:])
elif __name__ == "__main__":
    b.main(sys.argv[1:])
