"""The opening of issue 2 in the manner of Glauber Rocha and the Cinema Novo (Marco, 2026-12-29): black and white, camera in the hand, whites burnt by the sun, jump cuts, words like blows,
a cordel woodcut, berimbau and drums, and Ryo running to the sea. No GPU, no voices.

Usage: python -X utf8 studio/scripts/ryo-glauber.py [--sound] [--only=run] [--try]    -> outputs/last-fare/ryo-film/film/glauber.mp4 and glauber.wav;  --try: one sheet of pictures, glauber.jpg
Every cut falls on a beat (13 frames, 110.8 a minute). The music is written for this film and made by numpy.
"""
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from importlib import import_module

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

tar = import_module("ryo-tarkovsky")
band, hall, clip, still = tar.band, tar.hall, tar.clip, tar.still
W, H, FPS, RATE, OUT = tar.W, tar.H, tar.FPS, tar.RATE, tar.OUT
POSES = OUT.parents[1] / "ryo-all-cut/words"
BEAT = 13
PLAN = [("black", 4), ("sun", 8), ("title", 8), ("dock", 8), ("card1", 2), ("family", 6), ("list", 4), ("card2", 2), ("seven", 6), ("count", 7), ("kata", 10), ("nape", 4), ("her", 4), *((f"fight{i}", 2) for i in range(7)),
        ("throw", 9), ("white", 3), ("him", 8), ("sly", 4), ("run", 22), ("sea", 7), ("end", 6)]
AT, _b = {}, 0
for _n, _k in PLAN:
    AT[_n] = _b
    _b += _k
AT["fight"] = AT["fight0"]
BEATS = _b
FRAMES = BEATS * BEAT


# ---------------------------------------------------------------- pictures
def wobble(k, seed, size=1.0):
    """The hand that holds the camera: sideways, up and down, and leaning (degrees)"""
    t = k / FPS
    r = np.random.default_rng(seed).uniform(0, 6.3, 9)
    f = lambda a, b, c, i: np.sin(a * t + r[i]) * .5 + np.sin(b * t + r[i + 1]) * .32 + np.sin(c * t + r[i + 2]) * .18
    return size * .011 * f(2.1, 5.3, 11.7, 0), size * .011 * f(2.6, 6.1, 13.1, 3), size * 1.5 * f(1.7, 4.3, 9.1, 6)


def shoot(im, x, y, w, k, seed, shake=1.0, lean=0.0):
    """Point the camera at (x, y) with a frame w wide (parts of the picture)"""
    dx, dy, a = wobble(k, seed, shake)
    a = np.radians(a + lean)
    x, y = x + dx * w * 1.5, y + dy * w * 1.5
    s = w * im.width / W
    c, d = np.cos(a) * s, np.sin(a) * s
    m = max(abs(c) * W / 2 + abs(d) * H / 2, 1) / im.width, (abs(d) * W / 2 + abs(c) * H / 2) / im.height
    x = min(1 - m[0], max(m[0], x)) if m[0] < .5 else .5
    y = min(1 - m[1], max(m[1], y)) if m[1] < .5 else .5
    cx, cy = x * im.width, y * im.height
    return np.asarray(im.transform((W, H), Image.AFFINE, (c, -d, cx - c * W / 2 + d * H / 2, d, c, cy - d * W / 2 - c * H / 2), Image.BICUBIC)).astype(np.float32)


def grey(im):
    return im.convert("L", (.36, .52, .12, 0)) if im.mode == "RGB" else im


def exposure(im, high=88):
    return 228 / max(30, np.percentile(np.asarray(im), high))


def burn(g, gain, k):
    """Hard black and white, far too much sun"""
    x = np.clip(g * gain / 255, 0, 1.6) ** .92
    x = np.where(x < 1, x * x * (3 - 2 * x) * .55 + x * .45, 1 + (x - 1) * .4)
    small = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    x = x + .3 * (np.asarray(small.resize((W, H), Image.BICUBIC)).astype(np.float32) / 255) ** 2
    r = np.random.default_rng(k)
    x = x * r.uniform(.95, 1.04) + r.normal(0, .06, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
    return np.clip(x, 0, 1) * 255


FONT = "C:/Windows/Fonts/impact.ttf"


def words(lines, size, k=0, seed=1, y=.5, x=.5):
    """A mask of heavy letters, never quite in the same place"""
    im = Image.new("L", (W, H))
    d, font = ImageDraw.Draw(im), ImageFont.truetype(FONT, size)
    r = np.random.default_rng(seed * 100 + k // 3)
    step = size * 1.08
    for i, t in enumerate(lines):
        d.text((W * x + r.integers(-3, 4), H * y + (i - (len(lines) - 1) / 2) * step + r.integers(-3, 4)), t, font=font, fill=255, anchor="mm")
    return np.asarray(im).astype(np.float32) / 255


def say(f, lines, size, k, seed, y=.5, x=.5):
    w = words(lines, size, k, seed, y, x)
    edge = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).resize((W // 2, H // 2)).filter(ImageFilter.MaxFilter(9)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    return f * (1 - edge) + 4 * (edge - w).clip(0) + 252 * w


def card(lines, size, k, seed):
    g = words(lines, size, k, seed) * 245
    r = np.random.default_rng(k)
    return np.clip(g + r.normal(6, 9, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1), 0, 255)


def woodcut(im, x, y, w, level=62):
    """As if cut in wood for the cover of a cordel: only black and white, with the marks of the knife"""
    g = Image.fromarray(shoot(im.filter(ImageFilter.GaussianBlur(1.6)), x, y, w, 0, 0, 0).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    a = np.asarray(g).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    marks = 13 * np.sin((yy + 9 * np.sin(xx / 70)) * .62) * (np.sin(xx * .021 + yy * .013) > -.2)
    b = Image.fromarray(((a + marks > level) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    return np.asarray(b).astype(np.float32)


def runner():
    out = []
    for n in range(53, 59):
        im = Image.open(POSES / f"frame-{n}/words_00001_.png").convert("RGB")
        a = np.asarray(im).astype(int)
        m = Image.fromarray(((np.abs(a - 200).max(-1) > 16) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(.8))
        out.append((grey(im), m))
    return out


def jump(name, cuts, k, speed=1.0, frames=None):
    """Jump cuts: a list of first frames, one for each stretch of beats"""
    i = min(len(cuts) - 1, k // (len_ := BEAT * 2))
    return frames[min(len(frames) - 1, int(cuts[i] + (k - i * len_) * speed))], i


NUMBERS = "UM DOIS TRÊS QUATRO CINCO SEIS SETE".split()
MEN = (.478, .54, .604, .68, .757, .838, .913)


def shot(name, n):
    G = lambda f: Image.fromarray(f).convert("L", (.36, .52, .12, 0)) if isinstance(f, np.ndarray) else grey(f)
    if name == "black":
        for k in range(n):
            yield np.zeros((H, W), np.float32)
    elif name == "sun":                     # the moon in the window, burnt until it is the sun
        im = G(still("warehouse"))
        e0 = exposure(im)
        for k in range(n):
            e = k / n
            yield burn(shoot(im, .425 + .09 * e, .27 + .2 * e, .13 * (6.2 ** e), k, 1, 1.2), e0 * (.95 + 3 * max(0, 1 - k / 14)), k)
    elif name == "title":
        im = G(still("ending-dock"))
        a = woodcut(im, .5, .5, .96)
        b = woodcut(im, .68, .5, .6)
        w1 = words(["OS SETE E A LUZ"], 150, 0, 3, .16)
        w2 = words(["NO PORTO DA NOITE"], 96, 0, 4, .9)
        for k in range(n):
            f = (a if k < n // 2 else b).copy()
            for w, top, bottom, at in ((w1, .045, .275, BEAT), (w2, .82, .98, BEAT * 3)):
                if k >= at:
                    f[int(top * H):int(bottom * H)] = 246 * (1 - w[int(top * H):int(bottom * H)])
            yield np.clip(f + np.random.default_rng(k).normal(0, 7, (H, W)), 0, 255)
    elif name == "dock":
        fr = clip("c1/s1")
        views = ((.4, .5, .8), (.42, .62, .42), (.75, .5, .4), (.5, .5, .95))
        gain = exposure(G(fr[110]), 90)
        for k in range(n):
            f, i = jump(name, (30, 62, 84, 100), k, 1.1, fr)
            yield burn(shoot(G(f), *views[i], k, 10 + i, 1.4), gain * 1.1, k)
    elif name in ("card1", "card2"):
        for k in range(n):
            yield card(["QUARENTA", "NOMES"] if name == "card1" else ["SETE", "HOMENS"], 290, k, 5 if name == "card1" else 6)
    elif name == "family":
        im = G(still("intro-letter"))
        views = ((.57, .47, .34), (.7, .36, .3), (.33, .24, .26))
        for k in range(n):
            i = k // (BEAT * 2)
            x, y, w = views[i]
            yield burn(shoot(im, x, y + .02 * np.sin(k / 9), w * (1 - .003 * (k % 26)), k, 20 + i, 1.6), exposure(im, 86) * 1.1, k)
    elif name == "list":                    # the camera reads
        im = G(still("intro-list"))
        for k in range(n):
            e = k / n
            yield burn(shoot(im, .68 + .1 * np.sin(k / 5), .52 + .36 * e, .27, k, 30, 1.8, -13), exposure(im, 90) * 1.05, k)
    elif name == "seven":
        im = G(still("intro-seven"))
        for k in range(n):
            e = k / n
            far = k < BEAT * 3
            yield burn(shoot(im, .3 if far else .69, .42 if far else .5, (.62 - .1 * e) if far else (.5 - .2 * e), k, 40 + far, 1.7), exposure(im, 86) * 1.15, k)
    elif name == "count":                   # one beat, one man
        im = G(still("ending-dock"))
        for k in range(n):
            i, j = k // BEAT, k % BEAT
            f = burn(shoot(im, MEN[i], .46, .19 - .0035 * j, k, 50 + i, 1.6, (-1) ** i * 3), 2.7, k)
            yield say(f, [NUMBERS[i]], 210 + 22 * i, k, 60 + i, .8)
    elif name == "kata":
        a, b = clip("c4/s1"), clip("c4b/s1")
        fr = a + b
        views = ((.5, .55, .7), (.47, .6, .36), (.5, .52, .5), (.44, .5, .33), (.5, .55, .62))
        gain = exposure(G(a[60]), 88)
        for k in range(n):
            f, i = jump(name, (6, 52, 98, 170, 200), k, 1.7, fr)
            yield burn(shoot(G(f), *views[i], k, 70 + i, 2.2, 6 * np.sin(k / 23)), gain * 1.1, k)
    elif name == "nape":
        fr = clip("c3/s2")
        for k in range(n):
            f = burn(shoot(G(fr[min(123, 24 + int(k * 1.9))]), .42 + .12 * k / n, .5, .72, k, 80, 1.6), 2.3, k)
            if k >= BEAT * 2:
                f = say(f, ["QUE LUZ", "É ESSA?"] if k >= BEAT * 3 else ["QUE LUZ"], 250, k, 81)
            yield f
    elif name == "her":
        fr = clip("c7/s2")
        for k in range(n):
            i = k // (BEAT * 2)
            yield burn(shoot(G(fr[(44, 60)[i] + k % 26]), .5, (.27, .24)[i], (.34, .2)[i], k, 90 + i, 1.5), 1.75, k)
    elif name.startswith("fight"):
        yield from fight(int(name[5:]))
    elif name == "throw":                   # the same blow again and again
        fr, face = clip("c5/s1"), clip("c5b/s1")
        cuts = ((0, 3, .45, .52, .9), (3, 2, .52, .5, .55), (5, 2, .4, .45, .4), (7, 1, .6, .45, .5), (8, 1, .47, .45, .34))
        for k in range(n):
            j = [c for c in cuts if c[0] * BEAT <= k][-1]
            p = k - j[0] * BEAT
            half = j[1] * BEAT * .42
            if j[0] == 5 and p < BEAT:
                g = G(face[92 + p])
                f = burn(shoot(g, .52, .4, .5, k, 99, 2), 1.7, k)
            else:
                f = burn(shoot(G(fr[int(86 + p / half * 11) if p < half else min(123, int(97 + (p - half) * .8))]), *j[2:], k, 100 + j[0], 2.4, (-1) ** j[0] * 4), 1.5, k)
            hit = p - half
            if 0 <= hit < 3:
                f = 255 - f                                      # negative, for an instant (never a strobe: more than three flashes a second can harm)
            if hit >= 3 and j[0] < 5:
                f = say(f, ["LUZ"], 330 + 90 * (j[0] > 0), k, 110 + j[0])
            yield f
    elif name == "white":
        for k in range(n):
            yield np.full((H, W), 250, np.float32) + np.random.default_rng(k).normal(0, 4, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
    elif name == "him":                     # the camera walks round him; he does not move
        im = G(still("opening-9-end-still"))
        for k in range(n):
            t = k / n
            f = burn(shoot(im, .47 + .13 * np.sin(t * 7), .38 + .06 * np.cos(t * 9), .5 - .14 * t, k, 120, 2.4, 9 * np.sin(t * 5)), 1.75, k)
            lines = [(6, ["CONTA."], 400), (5, ["DA SUA"], 300), (4, ["NÃO É"], 300)]
            for at, line, size in lines:
                if k >= at * BEAT:
                    f = say(f, line, size, k, 121 + at, .74)
                    break
            yield f
    elif name == "sly":
        im = G(still("opening-4b-sly"))
        for k in range(n):
            i = k // (BEAT * 2)
            yield burn(shoot(im, .5, (.27, .23)[i], (.36, .17)[i], k, 130 + i, 1.5), 1.9, k)
    elif name in ("run", "sea"):
        yield from run(name, n)
    elif name == "end":
        for k in range(n):
            if k < BEAT * 4:
                yield 255 - card(["O PORTO", "VAI VIRAR LUZ"] if k >= BEAT * 2 else ["O PORTO"], 230, k, 140)
            else:
                yield np.zeros((H, W), np.float32)


# seven blows, from the game's own moves: drawings, which of them lands, how high he jumps
BLOWS = [([11, 462, 463, 464, 464, 465, 178, 179], 3, 0), ([152, 153, 154, 155, 156, 157, 158, 159, 160], 4, 0), ([252, 253, 254, 255, 256, 257, 258], 3, 0), ([185, 186, 187, 188, 189, 190], 2, 0),
         ([198, 199, 200, 421, 422, 423, 424, 425, 426, 421, 422, 203, 204], 5, 10), ([180, 181, 182, 183, 184, 12], 3, 0), ([410, 411, 412, 413, 413, 413, 413], 2, -40)]


def fighter(n, frames, tall):
    """One of his drawings as a woodcut: (black and white picture, mask, where his feet stand)"""
    folder = POSES / f"frame-{n}"
    im = Image.open(folder / ("words_00002_.png" if n in (464, 397) else "words_00001_.png")).convert("RGB") if (folder / "words_00001_.png").exists() else Image.open(sorted(folder.glob("*.png"))[0]).convert("RGB")
    d = frames[str(n)]
    q = tall / (95 * d["scale"])                      # Ryu's fighter is about 95 pixels tall
    a = np.asarray(im).astype(int)
    m = Image.fromarray(((np.abs(a - 200).max(-1) > 16) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    size = (int(im.width * q), int(im.height * q))
    g = np.asarray(grey(im).filter(ImageFilter.GaussianBlur(.8)).resize(size, Image.LANCZOS)).astype(np.float32)
    m = m.resize(size, Image.LANCZOS)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    cut = ((g + 16 * np.sin((yy + xx * .5) * .75) > 122) * 255).astype(np.uint8)
    solid = np.asarray(m) > 128
    outer = m.filter(ImageFilter.MaxFilter(13))
    return Image.fromarray(np.where(solid, cut, 0).astype(np.uint8)), outer, (d["axis"][0] * q, d["axis"][1] * q)


def puppets():
    """The seven, cut out like paper: the two men who walk in front, mirrored in turn"""
    im, out = grey(still("ending-dock")), []
    for box, chest in (((1204, 318, 1362, 748), (1280, 470)), ((1450, 338, 1597, 722), (1525, 490))):
        a = np.asarray(im.crop(box).filter(ImageFilter.GaussianBlur(1))) < 36
        keep = Image.fromarray((a * 255).astype(np.uint8)).copy()
        ImageDraw.floodfill(keep, (chest[0] - box[0], chest[1] - box[1]), 128)
        m = Image.fromarray(((np.asarray(keep) == 128) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
        m = m.crop(m.getbbox())
        out.append(m.resize((int(m.width * 470 / m.height), 470), Image.LANCZOS))
    return [out[b % 2] if b % 4 < 2 else out[b % 2].transpose(Image.FLIP_LEFT_RIGHT) for b in range(7)]

SKY = []


def night(k, dark):
    """The port as a cordel woodcut: a crescent moon, stars, carved waves, the boards of the quay. (No sun with rays: behind him it would be the war flag.)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    horizon, quay = H * .56, H * .87
    if SKY:
        f = SKY[0]
    else:
        f = np.where(np.sin(yy * .42 + 3 * np.sin(xx * .006 + 1)) * np.sin(xx * .019 + yy * .05) > .62, 255, 0)       # the sky: marks of the knife
        r = np.random.default_rng(9)
        for _ in range(26):
            x, y, z = r.uniform(0, W), r.uniform(0, H * .5), r.uniform(7, 17)
            f = np.where(np.abs(xx - x) + np.abs(yy - y) + 3 * np.minimum(np.abs(xx - x), np.abs(yy - y)) < z, 255, f)
        disc = np.hypot(xx - W * .5, yy - H * .24) < 104
        bite = np.hypot(xx - W * .5 - 46, yy - H * .24 + 18) < 92
        f = np.where(np.hypot(xx - W * .5, yy - H * .24) < 122, 0, f)
        f = np.where(disc & ~bite, 255, f)
        SKY.append(f)
    row = np.floor((yy - horizon) / 30)
    wave_ = np.abs(np.sin((xx + k * (2 + row) * (1 - 2 * (row % 2)) + row * 47) * .031)) * 17
    sea = ((yy - horizon) % 30 > wave_ + 2) & ((yy - horizon) % 30 < wave_ + 11)
    f = np.where(yy > horizon, np.where(sea, 255, 0), f)
    board = (np.abs((yy - quay) % 26) > 3) & (np.abs((xx + np.floor((yy - quay) / 26) * 130) % 310) > 4)
    f = np.where(yy > quay, np.where(board, 255, 0), f)
    return (255 - f if dark else f).astype(np.float32)

def fight(b):
    import json
    frames = json.loads((OUT.parents[1] / "ryo-guides/ryo-all/frames.json").read_text("utf8"))
    men = puppets()
    floor = int(H * .9)
    ids, land, jumps = BLOWS[b]
    poses = {i: fighter(i, frames, 455) for i in set(ids)}
    left = b % 2 == 1                                          # they come from both sides
    long = BEAT * 2
    hit = BEAT                                                 # the blow lands on the second beat
    for j in range(long):
        k = b * long + j
        i = int(j / hit * land) if j < hit else min(len(ids) - 1, land + int((j - hit) / (long - hit) * (len(ids) - land)))
        im, m, (ax, ay) = poses[ids[i]]
        page = Image.fromarray(night(k, b % 2 == 1).astype(np.uint8))
        up = jumps * np.sin(np.pi * np.clip((j - 5) / (long - 6), 0, 1)) if jumps < 100 else jumps * np.clip((j - hit + 3) / 9, 0, 1) ** .7
        # the man in the hat: walks in, then flies off turning
        man = men[b]
        if j < hit:
            mx, my, turn = W * (.86 - .26 * j / hit), floor - 470 + 6 * abs(np.sin(j * .7)), 0
        else:
            t = (j - hit) / (long - hit)
            mx, my, turn = W * (.6 + .57 * t), floor - 470 - 420 * t + 330 * t * t, -150 * t
        mask = man.rotate(turn, expand=True, resample=Image.BICUBIC) if turn else man
        pos = (int(mx - mask.width / 2), int(my + 235 - mask.height / 2))
        rim = Image.new("L", (W, H))
        rim.paste(mask, pos, mask)
        page.paste(255, (0, 0), rim.filter(ImageFilter.MaxFilter(11))), page.paste(0, (0, 0), rim)
        at = (int(W * .4 - ax), int(floor - ay - up))
        page.paste(0, at, m)
        page.paste(im, at, m)
        if left:
            page = page.transpose(Image.FLIP_LEFT_RIGHT)
        shake = 3.2 if hit <= j < hit + 6 else .8
        f = shoot(page, .5, .5, .95 - (.1 if j >= hit else 0), k, 160 + b, shake, (3 if j >= hit else 0) * (-1) ** b)
        if hit <= j < hit + 2:
            f = 255 - f
        if j >= hit:
            f = say(f, [NUMBERS[6 - b]], 225, k, 170 + b, .2, .28 if left else .72)
        yield np.clip(f + np.random.default_rng(k).normal(0, 9, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1), 0, 255)


def run(name, n):
    """He runs along the sea; the camera runs beside him, then past him, until there is only the sea"""
    sea = grey(still("title")).crop((int(.47 * 1792), int(.22 * 1024), 1792, 1024))
    s = H * .86 / sea.height
    sea = sea.resize((int(sea.width * s), int(H * .86)), Image.LANCZOS)
    strip = Image.new("L", (sea.width * 2, sea.height))
    strip.paste(sea, (0, 0)), strip.paste(sea.transpose(Image.FLIP_LEFT_RIGHT), (sea.width, 0))
    a = np.asarray(strip).astype(np.float32)
    ground = grey(still("opening-1-start")).crop((560, 800, 1792, 1024)).resize((1848, int(H * .3)), Image.LANCZOS)
    g2 = Image.new("L", (ground.width * 2, ground.height))
    g2.paste(ground, (0, 0)), g2.paste(ground.transpose(Image.FLIP_LEFT_RIGHT), (ground.width, 0))
    b = np.asarray(g2).astype(np.float32)
    blur = lambda q, px: q if px < 2 else np.stack([q[:, (np.arange(W) + d) % W] for d in np.linspace(0, px, 6).astype(int)]).mean(0) if False else q
    men = runner()
    total = dict(PLAN)["run"] * BEAT
    for k0 in range(n):
        k = k0 if name == "run" else total + k0
        lift = 0 if name == "run" else (k0 / n) ** 1.3                       # the ground sinks and the sea rises
        near = 0 if name == "run" else min(1, k0 / (n * .55))
        f = np.zeros((H, W), np.float32)
        x = int(k * 9)
        cols = np.stack([(np.arange(W) + x + d) % a.shape[1] for d in (0, 3, 6)])
        up = int(lift * H * .3)
        top = a[:, cols].mean(1) if False else (a[:, cols[0]] + a[:, cols[1]] + a[:, cols[2]]) / 3
        f[:a.shape[0]] = top
        if up:
            f = np.concatenate([f[up:], np.repeat(f[a.shape[0] - 1:a.shape[0]], up, 0)])
            wave_ = (np.arange(W)[None] + (7 * np.sin(np.arange(H)[:, None] * .16 + k * .25)).astype(int)) % W
            low = f[int(H * .42):].copy()
            m = np.arange(H - int(H * .42)) % max(1, a.shape[0] - up - int(H * .42) - 4)
            f[int(H * .42):] = low[m][np.arange(len(m))[:, None], wave_[:len(m)]]
        f = f * 2.6 + 26
        edge = int(H * .74 + lift * H * 1.1)
        if edge < H:
            rows = np.arange(H - edge)
            gx = int(k * 34)
            q = sum(b[np.minimum(rows, b.shape[0] - 1)][:, (np.arange(W) + gx + d) % b.shape[1]] for d in (0, 8, 16, 24)) / 4
            f[edge:] = q * 2.0 + 60
            f[edge:edge + 3] = 20
        big = int((560, 860, 470)[0 if k < BEAT * 8 else 1 if k < BEAT * 14 else 2])
        if name == "run" or near < 1:
            im, m = men[(k // 3) % 6]
            y = H * .985 - big * .87 if big < 700 else H * .93 - big * .72
            px = W * (.34 + .05 * np.sin(k / 31)) - big / 2 - near * W * .9
            im2, m2 = im.resize((big, big), Image.LANCZOS), m.resize((big, big), Image.LANCZOS)
            page, mask = Image.new("L", (W, H)), Image.new("L", (W, H))
            page.paste(im2, (int(px), int(y + lift * H))), mask.paste(m2, (int(px), int(y + lift * H)))
            mm = np.asarray(mask).astype(np.float32) / 255
            rim = np.asarray(mask.filter(ImageFilter.MaxFilter(7))).astype(np.float32) / 255
            him = np.asarray(page).astype(np.float32)
            f = f * (1 - rim) + 10 * rim                         # a dark edge, or his white clothes vanish into the ground
            f = f * (1 - mm) + 215 * (him / 255) ** 1.7 * mm
        f = shoot(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), .5, .5, .93, k, 150, 2.0)
        light = 1.05 + (0 if name == "run" else 2.6 * (k0 / n) ** 2)
        out = burn(f, light, k)
        if name == "sea":
            e = np.clip((k0 / n - .72) / .28, 0, 1)
            out = out * (1 - e) + 252 * e
        yield out


def draw(job):
    name, beats = job
    n = beats * BEAT
    path = OUT / f"glauber-{name}.mp4"
    with av.open(str(path), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "26", "preset": "medium", "bf": "0", "threads": "2"})
        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
        k = -1
        for k, f in enumerate(shot(name, n)):
            if k % 47 == 11 and name not in ("black", "white"):           # a scratch in the film, now and then
                f = f.copy()
                x = np.random.default_rng(k).integers(90, W - 90)
                f[:, x:x + 2] = 240
            p = av.VideoFrame.from_ndarray(np.ascontiguousarray(np.repeat(np.clip(f, 0, 255).astype(np.uint8)[..., None], 3, 2)), format="rgb24")
            p.pts, p.time_base = k, Fraction(1, FPS)
            c.mux(v.encode(p))
        c.mux(v.encode())
    assert k + 1 == n, (name, k + 1, n)


def trial(job):
    name, beats = job
    n = beats * BEAT
    many = {"throw": 4, "run": 3, "sea": 3, "count": 3}.get(name, 1 if name in ("black", "white", "card1", "card2") else 2)
    want, out = {int(n * (q + .62) / many) for q in range(many)}, []
    for k, f in enumerate(shot(name, n)):
        if k in want:
            out.append(np.asarray(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((318, 182))))
        if k >= max(want):
            return out


def sheet():
    page, i = Image.new("L", (1920, 1932)), 0
    with ProcessPoolExecutor(7) as pool:
        for f in [f for some in pool.map(trial, PLAN) for f in some]:
            page.paste(Image.fromarray(f), (i % 6 * 320, i // 6 * 184))
            i += 1
    page.crop((0, 0, 1920, (i + 5) // 6 * 184)).save(OUT / "glauber.jpg", quality=90)


# ---------------------------------------------------------------- sound
rng = np.random.default_rng(1964)
S = BEAT / FPS
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def berimbau(m, buzz=0.0, long=1.1):
    t = np.arange(int(long * RATE)) / RATE
    f = hz(m) * (1 + .012 * np.exp(-t * 40))
    ph = 2 * np.pi * np.cumsum(f) / RATE
    s = sum(a * np.sin(ph * r) * np.exp(-t * d) for r, a, d in ((1, 1, 3.6), (2, .75, 4.5), (3, .5, 6), (4.02, .4, 7), (5.05, .3, 9), (6.1, .22, 11), (8.2, .15, 14)))
    s = s * (1 + .35 * np.sin(2 * np.pi * 4.5 * t) * np.exp(-t * 2))                  # the gourd against the belly
    click = band(rng.normal(0, 1, len(t)), 1800, 6000) * np.exp(-t * 130) * .8
    if buzz:
        s = s * np.exp(-t * 16) * .5 + band(np.sign(np.sin(ph * 2)), 1500, 5500) * np.exp(-t * 19) * buzz
    return s * .4 + click


def caxixi(g=1.0):
    t = np.arange(int(.13 * RATE)) / RATE
    return band(rng.normal(0, 1, len(t)), 3500, 9500) * np.sin(np.pi * t / .13) ** 2 * .5 * g


def zabumba(low=True):
    t = np.arange(int(.7 * RATE)) / RATE
    if not low:
        return band(rng.normal(0, 1, len(t)), 700, 3000) * np.exp(-t * 60) * .9
    return np.sin(2 * np.pi * (52 * t + 1.7 * (1 - np.exp(-t * 28)))) * np.exp(-t * 6.5) * 1.3


def atabaque(m=50, slap=False):
    t = np.arange(int(.45 * RATE)) / RATE
    s = sum(a * np.sin(2 * np.pi * hz(m) * r * t + 1.2 * np.exp(-t * 60)) * np.exp(-t * d) for r, a, d in ((1, 1, 13), (1.59, .5, 17), (2.14, .35, 22), (2.65, .2, 26)))
    return (s * (.35 if slap else 1) + band(rng.normal(0, 1, len(t)), 900 if slap else 250, 5000 if slap else 1500) * np.exp(-t * (55 if slap else 90)) * (1.1 if slap else .5)) * .7


def triangle(open_):
    t = np.arange(int((.5 if open_ else .07) * RATE)) / RATE
    return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((4180, 1), (6730, .7), (9310, .5), (11900, .3))) * np.exp(-t * (7 if open_ else 60)) * .22


def rabeca(m, beats, g=1.0):
    """A country fiddle: raw, a little out of tune, two strings at once"""
    n = int(beats * S * RATE)
    t = np.arange(n) / RATE
    out = 0
    for q, a, d in ((m, 1, .06), (m, .6, -.09), (50 if m > 60 else 45, .33, .05)):
        ph = 2 * np.pi * np.cumsum(hz(q + d - .5 * np.exp(-t * 30) + .1 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t * 4 - .4, 0, 1))) / RATE
        out = out + a * sum(np.sin(k * ph) / k ** .75 for k in range(1, 16) if hz(q) * k < 9000)
    bow = band(rng.normal(0, 1, n), 1500, 6000) * .25
    e = np.clip(t / .03, 0, 1) * np.clip((n / RATE - t) / .04, 0, 1)
    return band(out + bow, 260, 5200) * e * .11 * g


def crowd(m, beats, g=1.0):
    """Men singing 'o' in the street, far off"""
    n = int(beats * S * RATE)
    t = np.arange(n) / RATE
    out = 0
    for v in range(12):
        ph = 2 * np.pi * np.cumsum(hz(m - (12 if v % 3 else 0) + rng.normal(0, .13) - .8 * np.exp(-t * rng.uniform(9, 16)) + .12 * np.sin(2 * np.pi * rng.uniform(4.6, 6) * t))) / RATE
        out = out + sum(np.sin(k * ph + v) * np.exp(-((hz(m) * k - 480) / 420) ** 2) for k in range(1, 9))
    return out * np.clip(t / .07, 0, 1) * np.clip((n / RATE - t) / .12, 0, 1) * .05 * g


def sound():
    n = int(FRAMES / FPS * RATE)
    x = np.zeros((2, n))

    def put(beat, s, g=1.0, side=.5):
        i = int(beat * S * RATE)
        s = s[:max(0, n - i)]
        x[0, i:i + len(s)] += s * g * (1 - side) * 1.4
        x[1, i:i + len(s)] += s * g * side * 1.4

    def toque(a, b, g=1.0):                         # two beats: tch tch DONG ding
        for p in np.arange(a, b, 2):
            for at, s in ((0, berimbau(53, .5, .3)), (.25, berimbau(53, .5, .3)), (.5, berimbau(51)), (1, berimbau(53)), (1.5, berimbau(51, 0, .5))):
                if p + at < b:
                    put(p + at, s, .8 * g, .42), put(p + at, caxixi(), .5 * g, .6)

    def baiao(a, b, g=1.0, full=True):              # the zabumba's three blows, and the triangle
        for p in np.arange(a, b, 2):
            for at, low, h in ((0, 1, 1), (.75, 1, .8), (1, 0, .5), (1.5, 1, .55)):
                put(p + at, zabumba(low), h * g, .5)
            for q in range(8):
                put(p + q / 4, triangle(q % 4 == 2), .55 * g, .75)
                if full:
                    put(p + q / 4 + rng.normal(0, .008), atabaque(50 if q % 3 else 45, q in (2, 5, 7)), (.75 if q in (0, 3, 6) else .4) * g, .3)

    # his own tune, in the mode of the northeast (raised fourth, lowered seventh)
    tune = [(0, 62, .5), (.5, 66, .5), (1, 69, 1), (2, 72, .5), (2.5, 71, .5), (3, 69, 1), (4, 68, .5), (4.5, 69, .5), (5, 71, .5), (5.5, 69, .5), (6, 66, 2)]
    reply = [(0, 74, 1), (1, 72, .5), (1.5, 71, .5), (2, 69, 1), (3, 68, .5), (3.5, 66, .5), (4, 64, .5), (4.5, 66, .5), (5, 68, .5), (5.5, 64, .5), (6, 62, 2)]

    def play(a, notes, g, voice=rabeca, end=None):
        for at, m, d in notes:
            if end is None or a + at < end:
                put(a + at, voice(m, min(d, (end or 1e9) - a - at), g), 1, .45)

    A = AT
    put(1, berimbau(51, 0, 2.4), 1), put(2.5, berimbau(53, 0, 2.2), .9)
    toque(A["sun"], A["card1"], .9)
    play(A["title"], tune, 1.0)
    baiao(A["dock"], A["card1"], .55, False)
    play(A["dock"], reply, .9)
    for c in ("card1", "card2"):
        put(A[c], zabumba(), 1.5), put(A[c], atabaque(43), 1.2), put(A[c] + .5, atabaque(43, True), 1)
        put(A[c] + 1, caxixi(1.4), .8)
    play(A["family"], [(0, 69, 1.5), (1.5, 68, .5), (2, 66, 1), (3, 64, 1), (4, 66, 2), (6, 62, 1.5), (7.5, 64, .5), (8, 66, 2)], .9)
    toque(A["family"], A["card2"], .5)
    for p in np.arange(A["seven"], A["count"], .5):       # nerves
        put(p, atabaque(45), .3 + .5 * (p - A["seven"]) / 6, .35)
    put(A["seven"], crowd(50, 6), 2.2)
    for i in range(7):
        b = A["count"] + i
        put(b, zabumba(), 1.4), put(b, atabaque(43 + i), 1.1), put(b, crowd(50 + (0, 2, 4, 6, 7, 9, 10)[i], .9), 2.6)
        for q in range(1, 1 + i // 2):
            put(b + q / 4 + .25, atabaque(52, True), .6, .3)
    a, b = A["kata"], A["throw"]
    baiao(a, b, .85), toque(a, b, .75)
    play(a, tune, 1.0), play(a + 8, reply, 1.05), play(a + 16, tune, 1.05, end=b), play(a + 24, reply, 1.1, end=b)
    for i in range(7):                                     # each blow, on the second beat of its two
        h = A["fight"] + i * 2 + 1
        put(h, zabumba(), 1.8), put(h, atabaque(40), 1.4), put(h, atabaque(52, True), 1.2), put(h, crowd((62, 64, 66, 68, 69, 72, 74)[i], .9), 2.8)
        t = np.arange(int(.25 * RATE)) / RATE
        put(h, band(rng.normal(0, 1, len(t)), 200, 3500) * np.exp(-t * 26), .9)
    for p in np.arange(b - 2, b, .125):                    # a roll into the blow
        put(p, atabaque(47, p % .25 > 0), .35 + .4 * (p - b + 2), .4)
    for at, d in ((0, 3), (3, 2), (5, 2), (7, 1), (8, 1)):
        hit = A["throw"] + at + d * .42
        put(hit, zabumba(), 2.0), put(hit, atabaque(38), 1.7), put(hit, crowd(62, d * .55), 3.4), put(hit, crowd(66, d * .55), 2.6), put(hit, triangle(True), 1.6)
        t = np.arange(int(d * S * .6 * RATE)) / RATE
        put(hit, band(rng.normal(0, 1, len(t)), 60, 2600) * np.exp(-t * 5), .8)
        for q in np.arange(0, d * .42, .125):
            put(A["throw"] + at + q, atabaque(50, True), .5, .3)
    end_silence = A["white"]
    # after the light: nothing. Then the bow alone
    for at, m in ((0, 51), (1.5, 53), (3, 51)):
        put(A["him"] + at, berimbau(m, 0, 1.6), .8)
    for at in (4, 5, 6):
        put(A["him"] + at, zabumba(), 1.7), put(A["him"] + at, atabaque(41), 1.3), put(A["him"] + at, atabaque(48, True), 1)
    toque(A["sly"], A["run"], .9)
    a, b = A["run"], A["end"]
    baiao(a, b, 1.0), toque(a, b, .8)
    for i, (notes, g) in enumerate(((tune, 1.0), (reply, 1.0), (tune, 1.1), (reply, 1.1))):
        play(a + 8 * i, notes, g, end=b)
        if i:
            play(a + 8 * i, [(p, m, d) for p, m, d in notes], 1.5 + .5 * i, crowd, b)
    for at in (0, 2):
        put(A["end"] + at, zabumba(), 2), put(A["end"] + at, atabaque(38), 1.6), put(A["end"] + at, triangle(True), 1.2)
    put(A["end"] + 2, crowd(62, 1.8), 3), put(A["end"] + 2, crowd(69, 1.8), 2.4)
    put(A["end"] + 4, berimbau(51, 0, 1.6), 1)
    x = hall(x, .9, .22, 150, 4500)
    i, j = int(end_silence * S * RATE), int(A["him"] * S * RATE)
    x[:, i:j] *= np.interp(np.arange(j - i), (0, .05 * RATE), (1, 0))
    x = np.tanh(x * .85)
    t = np.arange(n) / RATE
    x += band(rng.normal(0, 1, n), 300, 5000) * .008 * (t > .3)                      # an old optical sound track
    x *= np.interp(t, (0, .2, n / RATE - .5, n / RATE), (0, 1, 1, 0))
    return (x / np.abs(x).max() * .78).astype(np.float32)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if "--try" in sys.argv:
        return sheet()
    s = sound()
    with wave.open(str(OUT / "glauber.wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((s.T * 32767).astype("<i2").tobytes())
    print("sound", round(s.shape[1] / RATE, 2), {k: round(v * S, 1) for k, v in AT.items()}, [round(100 * float(np.sqrt((s[:, i:i + 3 * RATE] ** 2).mean()))) for i in range(0, s.shape[1], 3 * RATE)])
    if "--sound" in sys.argv:
        return
    only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]
    with ProcessPoolExecutor(7) as pool:
        list(pool.map(draw, sorted((p for p in PLAN if not only or p[0] in only[0]), key=lambda p: -p[1])))
    with av.open(str(OUT / "glauber.mp4"), "w", options={"movflags": "faststart"}) as c:
        out, base, a = None, 0, None
        for name, _ in PLAN:
            with av.open(str(OUT / f"glauber-{name}.mp4")) as i:
                v = i.streams.video[0]
                if out is None:
                    out = c.add_stream_from_template(v)
                    a = c.add_stream("aac", rate=RATE, layout="stereo")
                    a.bit_rate = 224000
                tick, k = Fraction(1, FPS) / v.time_base, 0
                for p in i.demux(v):
                    if p.dts is None:
                        continue
                    p.pts, p.dts, p.stream = int(p.pts + base * tick), int(p.dts + base * tick), out
                    c.mux(p)
                    k += 1
                base += k
        for i in range(0, s.shape[1], 1024):
            p = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[:, i:i + 1024]), format="fltp", layout="stereo")
            p.sample_rate, p.pts, p.time_base = RATE, i, Fraction(1, RATE)
            c.mux(a.encode(p))
        c.mux(a.encode())
    print("frames", base, "of", FRAMES, f"{(OUT / 'glauber.mp4').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
