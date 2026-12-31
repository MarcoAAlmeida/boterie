"""A David Lynch cut from the material we have, 1080 x 1920 (Marco, 2026-12-30: "for the wonkiness, can you make a cut with the material that you got for David Lynch?"). Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/lynch.py sheet <jpg> | sound | mix | (nothing: the whole film)
Nothing here copies a picture or a tune of his films: the red room is drawn in code, the music is made here.
"""
import json
import re
import sys
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
k = import_module("ryo-kurosawa")
TW, TH, FPS = 1080, 1920, 24
ROOT, LF = k.ROOT, k.LF
RYO, ESTELA = ROOT / "studio/characters/ryo", ROOT / "studio/characters/estela"
FLOOR = 1130                                                                # where the curtain ends and the floor begins


def cut(path, tol, grey=.3):
    """A figure cut out of its painted ground: the ground from the border inwards, then everything grey (shadows, gaps) below the shoulders, then all that doesn't hang on to the figure"""
    im = Image.open(path).convert("RGB")
    im.thumbnail((1200, 1500), Image.LANCZOS)
    soft, mark, (w, h) = im.filter(ImageFilter.GaussianBlur(2)), (255, 0, 255), im.size
    for x, y in [(x, 0) for x in range(0, w, 24)] + [(s, y) for y in range(0, h, 24) for s in (0, w - 1)] + [(x, h - 1) for x in range(0, w, 24)]:
        if soft.getpixel((x, y)) != mark and min(soft.getpixel((x, y))) > 95:
            ImageDraw.floodfill(soft, (x, y), mark, thresh=tol * 3)
    b, rgb = np.asarray(soft).astype(int), np.asarray(im.filter(ImageFilter.GaussianBlur(1))).astype(float)
    top, low = rgb.max(-1), rgb.min(-1)
    m = (np.abs(b - np.array(mark)).sum(-1) > 6) & ~((top > 50) & (top - low < .22 * top) & (np.arange(h)[:, None] > grey * h))
    g = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    seed = next((x, h // 2) for x in range(w // 3, w) if g.getpixel((x, h // 2)) == 255)
    ImageDraw.floodfill(g, seed, 128)
    g = g.point(lambda v: 255 * (v == 128)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MedianFilter(3))
    box = g.getbbox()
    im.putalpha(g.filter(ImageFilter.GaussianBlur(1)))
    return im.crop(box)


def floor():
    """The zigzag floor, in perspective"""
    y, x = np.mgrid[FLOOR:TH, 0:TW].astype(np.float32)
    deep = 260 / (y - FLOOR + 26)
    u, v = (x - TW / 2) * deep / 210, deep * 3.1
    tri = np.abs((u % 1) - .5) * 2
    s = np.sin(2 * np.pi * (v * 1.0 + tri * .55))
    g = 1 / (1 + np.exp(-s * np.clip(14 / (deep + .3), 1.5, 30)))
    light = np.clip(.25 + .85 * (y - FLOOR) / (TH - FLOOR), 0, 1) * np.exp(-((x - TW / 2) / 620) ** 2)
    return (np.array([20, 9, 10]) + g[..., None] * np.array([205, 182, 150])) * light[..., None]


def curtain(t, h=FLOOR + 20):
    """Red curtains that breathe"""
    w, hh = TW // 2, h // 2
    y, x = np.mgrid[0:hh, 0:w].astype(np.float32) / w
    s = x * 46 + 1.1 * np.sin(x * 9 + 1) + .5 * np.sin(y * 3.1 + t * .55 + x * 7) * (.3 + y) + .35 * np.sin(t * .37 + x * 21)
    f = .5 + .5 * np.sin(s)
    f = f ** 1.5 * .8 + .2 * (.5 + .5 * np.sin(s * 2.3 + 1.7))
    light = np.exp(-(((x - .5) / .5) ** 2 + ((y - .62) / .75) ** 2)) * 1.05 + .06
    c = np.stack([18 + 205 * f, 3 + 16 * f ** 2.4, 6 + 20 * f ** 2], -1) * light[..., None]
    return np.asarray(Image.fromarray(c.clip(0, 255).astype(np.uint8)).resize((TW, h), Image.BICUBIC)).astype(np.float32)


GROUND = None


def room(t, *people):
    """people: (picture with alpha, middle x, foot y, height, light)"""
    global GROUND
    GROUND = floor() if GROUND is None else GROUND
    a = np.zeros((TH, TW, 3), np.float32)
    a[:FLOOR + 20] = curtain(t)
    a[FLOOR:] = GROUND
    page = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    for im, x, foot, high, light in people:
        s = im.resize((max(1, round(im.width * high / im.height)), round(high)), Image.LANCZOS)
        al = s.getchannel("A")
        left, top = round(x - s.width / 2), round(foot - high)
        sh = al.resize((s.width, max(1, s.height // 8))).filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .75))
        page.paste((6, 2, 2), (left + 18, round(foot) - sh.height // 2), sh)
        p = np.asarray(s.convert("RGB")).astype(np.float32) * light * np.array([1.08, .84, .76])
        edge = np.linspace(1.15, .75, p.shape[0])[:, None, None]
        page.paste(Image.fromarray((p * edge).clip(0, 255).astype(np.uint8)), (left, top), al)
    return np.asarray(page).astype(np.float32)


def act(n):
    """One of Ryo's moves in the game: [(tick, picture on a common ground)], its length"""
    air = (k.GAME / "Ryo/Ryo.air").read_text("latin-1")
    b = [b for b in re.split(r"\[Begin Action ", air, flags=re.I) if b.startswith(f"{n}]")][0]
    rows = [tuple(int(v) for v in l.split(",")[:5]) for l in b.splitlines() if re.match(r"\s*\d+\s*,", l)]
    info, out, t = json.loads((LF / "ryo-build/frames.json").read_text()), [], 0
    for g, i, _, _, d in rows:
        im, e = Image.open(LF / f"ryo-build/best/{g}-{i}.png").convert("RGBA"), info[f"{g}-{i}"]
        z = 6.2 / e["scale"]
        im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
        page = Image.new("RGBA", (1400, 1000))
        page.paste(im, (round(700 - e["axis"][0] * z), round(940 - e["axis"][1] * z)))
        out.append((t, page))
        t += max(1, d)
    return out, t



# (scene, pictures). Each scene melts into the next.
SCENES = [("road", 150), ("door", 120), ("dance", 240), ("asks", 130), ("eye", 120), ("faces", 220), ("stage", 150), ("flip", 180), ("back", 150), ("home", 104), ("nada", 66), ("dark", 26)]
MELT = {"door": 16, "dance": 14, "asks": 6, "eye": 14, "faces": 18, "stage": 22, "flip": 1, "back": 4, "home": 16, "nada": 1, "dark": 1}
START = dict(zip([n for n, _ in SCENES], np.cumsum([0] + [n for _, n in SCENES]).tolist()))
LAST = sum(n for _, n in SCENES)
DIPS = (70, 140, 205)                                                       # in "dance": the lamp sinks, and the man in the suit is nearer
CLIPS = {"road": LF / "ryo-film/take/c1", "door": LF / "ryo-film/take/c3", "asks": LF / "ryo-kurosawa/take/n1", "eye": LF / "ryo-kurosawa/take/n2", "faces": LF / "ryo-kurosawa/take/c4",
         "flip": LF / "ryo-kurosawa/take/c7", "back": LF / "ryo-kurosawa/take/n5", "home": LF / "ryo-film/take/c1", "nada": LF / "ryo-kurosawa/take/c2"}
ease = lambda q: q * q * (3 - 2 * q)
KEEP = {}


def pictures(scene):
    if scene not in KEEP:
        with av.open(str(CLIPS[scene] / "s1.mp4")) as c:
            KEEP[scene] = [f.to_ndarray(format="rgb24") for f in c.decode(video=0)]
    return KEEP[scene]


def frame(scene, x):
    """A picture between two pictures: slow motion that floats"""
    v = pictures(scene)
    x = min(max(x, 0), len(v) - 1.001)
    i = int(x)
    return v[i] * np.float32(1 - x + i) + v[i + 1] * np.float32(x - i)


def tall(a, x, w, y=.5):
    """The part of a wide picture round (x, y), w wide, on the whole tall screen"""
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    pw = min(w * im.width, im.height * TW / TH)
    ph = pw * TH / TW
    l, t = min(max(x * im.width - pw / 2, 0), im.width - pw), min(max(y * im.height - ph / 2, 0), im.height - ph)
    return np.asarray(im.resize((TW, TH), Image.BICUBIC, box=(l, t, l + pw, t + ph))).astype(np.float32)


def grey(a, light, dark=(4, 2, 10)):
    """Black and white in two colours"""
    g = (a @ np.array([.3, .59, .11], np.float32))[..., None] / 255
    return np.array(dark, np.float32) + g * np.array(light, np.float32)


def people(n):
    if n not in KEEP:
        KEEP[n] = {"suit": lambda: cut(RYO / "picks-2/suit.png", 34, 2), "velvet": lambda: cut(ESTELA / "picks-5/A3.4-evening.png", 10), "behind": lambda: cut(ESTELA / "picks-5/C4.2-back.png", 10),
                   "dance": lambda: act(1000)}[n]()
    return KEEP[n]


def dancer(j):
    """He throws his Hadouken forwards, backwards and nearly not at all"""
    rows, long = people("dance")
    t = np.interp(j, (0, 26, 60, 74, 100, 118, 150, 170, 200, 214, 240), (0, .42, .10, .10, .75, .55, .98, .70, .75, .2, .9)) * long
    return [im for a, im in rows if a <= t][-1]


def scene(name, j):
    n = dict(SCENES)[name]
    q = min(1, max(0, j / (n - 1)))
    if name == "road":
        a = tall(frame(name, 34 + 89 * q), np.interp(34 + 89 * q, (34, 48, 60, 72, 96, 123), (.16, .16, .26, .31, .35, .40)), .3164)
        return a * np.array([.80, .72, .82]) * min(1, j / 40)
    if name == "door":
        x = 118 * q ** 1.15
        a = tall(frame(name, x), np.interp(q, (0, .35, .8, 1), (.16, .20, .70, .69)), .3164)
        return a * np.array([.92, .80, .92]) + 255 * max(0, (j - n + 14) / 26) ** 1.5
    if name == "dance":
        near = sum(j >= d for d in DIPS)
        x, foot, high, light = ((560, 1215, 330, .62), (760, 1330, 560, .72), (270, 1500, 900, .8), (560, 2560, 2250, .75))[near]
        slide = 540 + 150 * np.sin(j / 31) - 40 * np.sin(j / 11)
        him, man = (dancer(j), slide, 1800, 960, 1.0), (people("suit"), x, foot, high, light)
        a = room(j / FPS, *((him, man) if near == 3 else (man, him)))
        return a * (1 - .93 * max(np.exp(-((j - d) / 4.5) ** 2) for d in DIPS))
    if name == "asks":
        return subtitle(grey(tall(frame(name, 112 - 92 * q), .56, .3164 - .03 * q), (255, 96, 74), (14, 0, 4)), "Sente raiva?", (j - 34) / 8, (n - 12 - j) / 8)
    if name == "eye":
        x = 12 + 107 * ease(q)
        return grey(tall(frame(name, x), np.interp(q, (0, .45, .75, 1), (.26, .27, .73, .74)), .27 - .04 * q, .60), (255, 214, 196), (10, 0, 6)) * (1 - .35 * q * (.5 + .5 * np.sin(j / 5)))
    if name == "faces":
        return faces(j, q)
    if name == "stage":
        t = 20 + j / FPS
        a = room(t, (people("velvet"), 540 + 5 * np.sin(j / 19), 1660, 1080 + 60 * q, 1.12))
        Y, X = np.mgrid[0:TH, 0:TW].astype(np.float32)
        spot = np.exp(-(((X - 540) / 330) ** 2 + ((Y - 1060) / 720) ** 2) ** 1.6)
        return subtitle(a * (.16 + 1.0 * spot[..., None]), "Quarenta\u2026 eu era um deles." if j > 0 else "", (j - 30) / 8, (n - 14 - j) / 8)
    if name == "flip":
        if j >= 116:                                                         # the one who has turned round
            z = 1 + .0016 * (j - 116)
            return room(40 + j / FPS, (people("behind"), 540, 1690 + 220 * (z - 1), 1180 * z, 1.0)) * min(1, (j - 115) / 5)
        x = np.interp(j, (0, 34, 58, 80, 94, 106, 116), (18, 47, 21, 47, 27, 47, 38))
        a = grey(tall(frame(name, x), np.interp(x, (18, 27, 36, 47), (.43, .52, .56, .575)), .3164), (210, 232, 255), (4, 0, 14))
        return a + a[:, ::-1] * .10
    if name == "back":
        a = tall(frame(name, 123 * (1 - ease(q)) ** .9), .5, 1)
        g = a @ np.array([.3, .59, .11], np.float32)
        keep = np.clip((a[..., 2] - a[..., 0] - 26) / 40, 0, 1)[..., None]
        keep = np.maximum(keep, np.clip((g - 205) / 30, 0, 1)[..., None])       # the heart of the ball stays white
        return (g[..., None] * np.array([1.0, .80, .84])) * (1 - keep) + a * keep
    if name == "home":
        x = 123 - 89 * q
        a = tall(frame(name, x), np.interp(x, (34, 48, 60, 72, 96, 123), (.16, .16, .26, .31, .35, .40)), .3164)
        return a * np.array([1.0, .52, .56]) * (1 - .3 * q)
    if name == "nada":
        x = 88 + max(0, j - 16) if j < 50 else 122
        a = grey(tall(frame(name, x), .335, .3164 - .0006 * j, .4), (150, 190, 255), (2, 2, 14))
        return subtitle(a, "Nada.", (j - 22) / 5, 1)
    return np.zeros((TH, TW, 3), np.float32)


def faces(j, q):
    """Dalva's face becomes half Estela's, then all of it, and Estela goes on smiling. Eyes and mouths of the two pictures lie on each other."""
    z = 1.74 * (1 + .30 * ease(q))
    cx, cy = 716, 400
    d = frame("faces", 60 + min(16, j * .4))
    if "smile" not in KEEP:
        e = Image.open(ESTELA / "face-smile-a.png").convert("RGB")
        KEEP["smile"] = e
    def lay(im, s, mx, my, px, py):                                         # the point (mx, my) of im on the screen point (px, py), s times as big
        return np.asarray(im.transform((TW, TH), Image.AFFINE, (1 / s, 0, mx - px / s, 0, 1 / s, my - py / s), Image.BICUBIC)).astype(np.float32)
    px, py = 540, 900 - 170 * ease(q)
    grow = np.interp(j, (0, 40), (.62, 1))                                  # the clip still comes nearer in its first pictures
    dalva = lay(Image.fromarray(d.clip(0, 255).astype(np.uint8)), z, 716, 315, px, py)
    dalva = grey(dalva, (225, 235, 255), (4, 0, 12))
    y = np.arange(TH, dtype=np.float32)[:, None, None]
    up, down = py - 315 * z, py + (768 - 315) * z
    dalva *= np.clip((y - up) / 170, 0, 1) * np.clip((down - y) / 170, 0, 1)
    estela = lay(KEEP["smile"], z * 1.9, 414, 420, px, py) * np.array([1.05, .86, .82])
    x = np.arange(TW, dtype=np.float32)[None, :, None]
    seam = np.interp(j, (44, 84, 112, 150), (1260, 548, 532, -190)) + 14 * np.sin(y / 90 + j / 13)
    m = np.clip((x - seam) / 46 + .5, 0, 1)
    a = dalva * (1 - m) + estela * m
    late = np.clip((j - 140) / 80, 0, 1)
    return a * (1 - late * np.array([.10, .62, .60], np.float32)) + late * np.array([10, 0, 0])


def subtitle(a, text, come, go):
    o = min(1, max(0, come)) * min(1, max(0, go))
    if not o or not text:
        return a
    m = Image.new("L", (TW, TH))
    f = ImageFont.truetype("C:/Windows/Fonts/georgiai.ttf", 82)
    ImageDraw.Draw(m).text((TW / 2, 1600), text, font=f, fill=255, anchor="mm")
    shade = np.asarray(m.filter(ImageFilter.GaussianBlur(9))).astype(np.float32)[..., None] / 255
    a = a * (1 - np.clip(shade * 1.6, 0, .8) * o)
    m = np.asarray(m).astype(np.float32)[..., None] / 255 * o
    return a * (1 - m) + np.array([250, 226, 140]) * m


Y, X = np.mgrid[0:TH, 0:TW].astype(np.float32)
EDGE = (1 - .62 * np.clip(np.hypot((X - TW / 2) / 760, (Y - TH / 2) / 1180), 0, 1.2) ** 2.6)[..., None]


def picture(i):
    """Picture i of the film. The lamp breathes slowly; nothing flashes faster than twice a second."""
    name = [n for n, a in START.items() if a <= i][-1]
    j = i - START[name]
    a, m = scene(name, j), MELT.get(name, 0)
    if j < m:
        before = SCENES[[n for n, _ in SCENES].index(name) - 1][0]
        o = (j + 1) / (m + 1)
        a = a * o + scene(before, dict(SCENES)[before] + j) * (1 - o)
    r = np.random.default_rng(i)
    a = a * EDGE * (1 + .05 * np.sin(i / 9.1) + .04 * np.sin(i / 3.7 + 1))
    a = a + (r.normal(0, 7.5, (TH // 3, TW // 3, 1)).repeat(3, 0).repeat(3, 1) if name != "dark" else 0)
    return a.clip(0, 255).astype(np.uint8)


def sheet(path):
    want = [START[n] + int(d * q) for n, d in SCENES[:-1] for q in ((.1, .5, .9) if d < 110 else (.05, .2, .35, .5, .65, .8, .95))]
    from concurrent.futures import ProcessPoolExecutor
    page = Image.new("RGB", (14 * 137, -(-len(want) // 14) * 245))
    with ProcessPoolExecutor(3) as pool:
        for a, (i, f) in enumerate(zip(want, pool.map(small, want, chunksize=6))):
            ImageDraw.Draw(f).text((3, 3), f"{i / FPS:.1f}", fill=(255, 255, 0))
            page.paste(f, (a % 14 * 137, a // 14 * 245))
    page.save(path, quality=92)


def small(i):
    return Image.fromarray(picture(i)).resize((135, 240), Image.LANCZOS)


def sound():
    """All of it is made here, but for four voices: Ryo's question (backwards), his "Quarenta" out of Estela's closed mouth, Jaq's whole Hadouken (backwards) and Dalva's "Nada." """
    import wave
    fj, kub = import_module("film-join"), import_module("ryo-kubrick")
    R, n = fj.RATE, LAST * fj.RATE // FPS
    r, x, wet = np.random.default_rng(4), np.zeros((2, n)), np.zeros((2, n))
    sec = lambda name, j=0: (START[name] + j) / FPS
    T = np.arange(n) / R
    level = lambda *p: np.interp(T, [a for a, _ in p], [b for _, b in p])

    def put(at, w, g=1.0, side=.5, room=.0):
        w = np.atleast_2d(w)
        w = np.concatenate([w * (1 - side) * 1.4, w * side * 1.4]) if len(w) == 1 else w
        i = int(at * R)
        a, b = max(0, -i), min(w.shape[1], n - i)
        if b > a:
            x[:, i + a:i + b] += w[:, a:b] * g
            wet[:, i + a:i + b] += w[:, a:b] * g * room

    noise = lambda m, lo, hi: (lambda v: v / v.std())(kub.band(r.normal(0, 1, m), lo, hi))
    one = lambda a: a / np.abs(a).max()
    end = sec("nada", 52)
    alive = level((0, 0), (2, 1), (end, 1), (end + .04, 0))
    # the room: wind in a pipe, and the mains
    drone = np.stack([noise(n, 28, 95) for _ in (0, 1)])
    x += drone * .055 * alive * level((0, .6), (sec("door", 100), 1.5), (sec("dance", 20), .7), (sec("asks"), 1.1), (sec("eye", 110), 1.9), (sec("faces", 90), .7), (sec("faces", 215), 2.0), (sec("stage", 24), .35), (sec("flip"), .8), (sec("flip", 115), 1.8), (sec("flip", 124), .5), (sec("back"), 1.6), (sec("home"), .9), (sec("nada"), .5))
    hum = sum(np.sin(2 * np.pi * 60 * h * T + h) * g for h, g in ((1, 1), (2, .7), (3, .35), (5, .22), (7, .12)))
    x += hum * .030 * alive * (1 + .3 * np.sin(2 * np.pi * .37 * T)) * level((0, .5), (sec("dance"), .8), (sec("asks"), 1.6), (sec("eye", 110), 2.6), (sec("faces", 60), .8), (sec("faces", 200), 1.8), (sec("stage", 30), .6), (sec("flip"), 1.6), (sec("flip", 120), .7), (sec("home"), .8), (sec("nada"), 1.2))
    # the taxi, and its way back
    for a, b in ((0, sec("door", 20)), (sec("back", 130), sec("nada"))):
        m = int((b - a) * R)
        t = np.arange(m) / R
        put(a, noise(m, 45, 210) * (.75 + .25 * np.sin(2 * np.pi * 12.5 * t)) * np.sin(np.pi * np.linspace(0, 1, m)) ** .8, .05, .4)

    def crackle(secs, g):
        m = int(secs * R)
        spark = (r.random(m) > .9985) * r.normal(0, 1, m)
        return kub.band(spark, 900, 9000) * 14 * g * np.sin(np.pi * np.linspace(0, 1, m))

    def swell(secs, lo, hi):                                                # a sound that runs backwards: it grows and is cut
        m = int(secs * R)
        t = np.linspace(0, 1, m)
        return noise(m, lo, hi) * t ** 3 * np.minimum(1, (1 - t) * 60)

    put(sec("door", 60), swell(2.6, 90, 2600), .13, room=.5)                 # the light bursts
    # the dance: a slow bass, two fingers, brushes. The tune is ours.
    beat = 60 / 76
    go, stop = sec("dance", 4), sec("asks", -2)
    line = [38, 41, 44, 45, 43, 41, 39, 37, 38, 45, 44, 41, 40, 39, 38, 26]
    tune = {2: 69, 3.66: 68, 5: 65, 6.66: 62, 9: 69, 9.66: 72, 10.66: 71, 12: 68, 13.66: 63}
    for i, m in enumerate(line):
        at = go + i * beat
        if at > stop - .2:
            break
        put(at, one(kub.pluck(m, 1.1, 5)), .30, room=.15)
        if i % 2:
            t = np.arange(int(.16 * R)) / R
            put(at, noise(len(t), 1400, 5200) * np.exp(-t * 60), .075, .62, .9)
        for d, g in ((0, .5), (.66, 1)):
            t = np.arange(int(.25 * R)) / R
            put(at + d * beat, noise(len(t), 3500, 11000) * np.exp(-t * 22), .012 * g, .35, .3)
    for b, m in tune.items():
        if go + b * beat < stop - .5:
            t = np.arange(int(2.0 * R)) / R
            f = kub.hz(m)
            v = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 9)) * np.exp(-t * 1.9) * (1 + .35 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / .004)
            put(go + b * beat, v, .085, .6, .8)
    for d in DIPS:                                                          # the lamp sinks
        put(sec("dance", d - 9), crackle(.8, 1), .10, .5, .4), put(sec("dance", d), kub.drum(28)[0], .55, .5, .5)

    def voice(c, a, b):
        s = fj.read(str(LF / f"ryo-kurosawa/take/{c}/s1.mp4"), 0)[1]
        t = np.arange(s.shape[1]) / R
        return s * np.clip(np.minimum(t - a, b - t) / .06, 0, 1)

    # he asks backwards, his lips too
    s, m = voice("n1", 1.5, 4.6)[:, int(20 / 24 * R):int(112 / 24 * R)][:, ::-1], int(130 / 24 * R)
    s = np.stack([np.interp(np.linspace(0, s.shape[1] - 1, m), np.arange(s.shape[1]), c) for c in s])
    put(sec("asks"), one(s), .62, room=.0)
    put(sec("asks", -7), one(kub.hall(np.pad(one(s)[:, ::-1], ((0, 0), (0, R))), 2.4, 2.0))[:, ::-1], .16)       # the echo comes before the word
    # her eye, wide open: electricity
    put(sec("eye", 10), crackle(4.6, 1), .07, .35, .3), put(sec("eye", 30), crackle(3.6, 1), .06, .7, .3)
    m = int(4.8 * R)
    put(sec("eye", 4), np.sin(2 * np.pi * np.cumsum(np.linspace(400, 1750, m) + 14 * np.sin(np.arange(m) / R * 38)) / R) * np.linspace(0, 1, m) ** 2.5 * np.minimum(1, np.arange(m)[::-1] / 900), .035, .5, .8)

    def pad(at, notes, secs, g, bend=0.0):                                    # a warm, slow chord; bend: it sinks out of tune
        m = int(secs * R)
        t = np.arange(m) / R
        out = np.zeros((2, m))
        for side in (0, 1):
            for note in notes:
                for d in (-.06, .05):
                    f = kub.hz(note + d * (1 if side else -1) - bend * (t / secs) ** 2 * (1 + (note % 3) * .5))
                    p = 2 * np.pi * np.cumsum(f) / R + r.uniform(0, 6)
                    out[side] += sum(np.sin(h * p) / h ** 1.9 for h in range(1, 6))
        put(at, out / len(notes) * np.sin(np.pi * np.linspace(0, 1, m)) ** .7, g, room=.7)

    # the faces: something lovely, until the smile has lasted too long
    pad(sec("faces", 2), (38, 50, 57, 62, 65), 3.6, .11), pad(sec("faces", 60), (34, 50, 58, 62, 65), 3.4, .12), pad(sec("faces", 112), (31, 50, 55, 59, 64, 66), 5.2, .15, 2.6)
    for i, (m, d) in enumerate(((74, 0), (72, 1.0), (69, 1.9), (70, 3.1), (69, 4.0), (62, 5.0))):
        put(sec("faces", 14) + d, one(kub.pluck(m - 12, 2.4, 7)) * (1 + .5 * np.sin(2 * np.pi * 5.5 * np.arange(int(2.4 * R)) / R)), .085, .42, .9)
    put(sec("faces", 150), swell(3.4, 60, 900), .13)
    # she doesn't open her mouth; it is his voice
    s = voice("c8", 1.12, 5.2)[:, int(1.0 * R):int(5.2 * R)]
    put(sec("stage", 30), one(s), .60, room=.22)
    pad(sec("stage", 60), (26, 38, 45, 53), 4.6, .07)
    # the back flip
    for j, g in ((0, 1), (34, .8), (58, .9), (80, .8), (94, .9), (106, 1)):
        put(sec("flip", j) - .55, swell(.55, 200, 5000), .10 * g, .5, .3), put(sec("flip", j), kub.drum(30 + j // 30)[0][:int(1.0 * R)] * np.linspace(1, 0, int(1.0 * R)), .5 * g, .5, .2), put(sec("flip", j), crackle(.5, 1), .07, .3 + .4 * (j % 4 > 1), .2)
    pad(sec("flip", 118), (37, 49, 50, 56), 2.9, .11, -.6)
    # the Hadouken, backwards: Jaq's take, whole
    m = int(5.6 * R)
    t = np.linspace(0, 1, m)
    put(sec("back"), noise(m, 60, 1500) * (1 - t) ** 1.4 * np.minimum(1, t * 40), .13, .5, .3)
    with wave.open(str(k.JAQ)) as w:
        shout = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    shout = kub.hall(np.stack([np.pad(shout, (0, R))] * 2), 1.4, .5)[:, ::-1]
    put(sec("back", 128) - shout.shape[1] / R, one(shout), .60)
    pad(sec("home", -4), (38, 50, 57, 62, 64), 6.2, .10, 1.2)
    s = voice("c2", 3.75, 5.1)
    put(sec("nada") - 72 / FPS, one(s), .62)
    x += kub.hall(wet, 2.8, 1.0) - wet
    t = np.arange(int(.05 * R)) / R
    x *= np.where(T > end + .04, 0, 1)
    put(end + .04, noise(len(t), 900, 6000) * np.exp(-t * 160), .10)         # the switch
    print("loudest before the limit", round(float(np.abs(x).max()), 2), "per scene", {a: round(float(np.sqrt((x[:, int(sec(a) * R):int((sec(a) + b / FPS) * R)] ** 2).mean())), 3) for a, b in SCENES})
    return (np.tanh(x * 1.15) / 1.1).astype(np.float32), R


PARTS = 6


def part(p):
    a, b = LAST * p // PARTS, LAST * (p + 1) // PARTS
    path = OUT / f"part-{p}.mp4"
    with av.open(str(path), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "19", "preset": "fast", "threads": "2"})
        v.width, v.height, v.pix_fmt = TW, TH, "yuv420p"
        for i in range(a, b):
            f = av.VideoFrame.from_ndarray(picture(i), format="rgb24")
            f.pts = i - a
            c.mux(v.encode(f))
        c.mux(v.encode())
    return b - a


OUT = LF / "lynch/film"


def main(draw=True):
    from concurrent.futures import ProcessPoolExecutor
    from fractions import Fraction
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:                                     # "mix": only the sound again
        made = [pool.submit(part, p) for p in range(PARTS)] if draw else []
        x, R = sound()
        assert sum(m.result() for m in made) == LAST * draw
    with av.open(str(OUT / "lynch.mp4"), "w", options={"movflags": "faststart"}) as c:
        parts = [av.open(str(OUT / f"part-{p}.mp4")) for p in range(PARTS)]
        v, s = c.add_stream_from_template(parts[0].streams.video[0]), c.add_stream("aac", rate=R)
        s.bit_rate = 192000
        packets, base = [], Fraction(0)
        for p in parts:
            st = p.streams.video[0]
            mine = [q for q in p.demux(st) if q.dts is not None]
            for q in mine:
                q.pts, q.dts = q.pts + int(base / st.time_base), q.dts + int(base / st.time_base)
                packets.append((float(q.dts * st.time_base), v, q))
            base += Fraction(len(mine), FPS)
        for i in range(0, x.shape[1], 1024):
            f = av.AudioFrame.from_ndarray(np.ascontiguousarray(x[:, i:i + 1024]), format="fltp", layout="stereo")
            f.sample_rate, f.pts = R, i
            packets += [(float(q.pts * q.time_base), s, q) for q in s.encode(f)]
        packets += [(float(q.pts * q.time_base), s, q) for q in s.encode(None)]
        for _, st, q in sorted(packets, key=lambda e: e[0]):
            q.stream = st
            c.mux(q)
    print(f"{float(base):.1f} s, {(OUT / 'lynch.mp4').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    sheet(sys.argv[2]) if sys.argv[1:2] == ["sheet"] else sound() if sys.argv[1:2] == ["sound"] else main(sys.argv[1:2] != ["mix"])
