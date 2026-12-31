"""Vésper: the story behind Pulp Fight in the manner of David Lynch, 1080 x 1920, about 3 minutes (Marco, 2026-12-30). Runs locally, no GPU.
A mass murder that never happened: see studio/characters/story.md. Curtains, red room, subtitles and cut-out figures are those of lynch.py.

Usage: python -X utf8 studio/scripts/vesper.py sheet <jpg> [scene...] | mix (sound only) | (nothing: the whole film)
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
L = import_module("lynch")
TW, TH, FPS, LF, ROOT = L.TW, L.TH, L.FPS, L.LF, L.ROOT
OUT = LF / "vesper/film"
ART, WIDE, OLD = L.RYO / "art", LF / "estela-art-wide", LF / "last-fare-lora-test-3"
PIC = {"toast": WIDE / "swap/toast/toast_00001_.png", "type": WIDE / "plain/typewriter/typewriter_00002_.png", "press": WIDE / "plain/presses/presses_00002_.png",
       "news": WIDE / "plain/newsroom/newsroom_00002_.png", "window": WIDE / "plain/window/window_00002_.png", "eyes": WIDE / "plain/eyes/eyes_00002_.png",
       "desk": OLD / "nolora/reporter/reporter_00001_.png", "paper": OLD / "nolora/newspaper/newspaper_00001_.png", "cell": OLD / "v2-1250/prison/prison_00001_.png",
       "letter": ART / "intro-letter.png", "list": ART / "intro-list.png", "seven": ART / "intro-seven.png", "title": ART / "title.png",
       "cab": LF / "last-fare-board-4/qwen/scene-cab-back/scene-cab-back_00001_.png", "poster": L.RYO / "refs/poster-emigration.jpg", "dock": ART / "ending-dock.png"}
SCENES = [("ship", 300), ("hold", 320), ("owner", 330), ("type", 250), ("press", 110), ("tip", 250), ("news", 280), ("paper", 100), ("cell", 150), ("window", 270),
          ("poster", 150), ("agent", 230), ("list", 300), ("seven", 280), ("room", 560), ("road", 270), ("end", 210), ("dark", 24)]
MELT = {"hold": 20, "owner": 24, "type": 14, "press": 6, "tip": 16, "news": 14, "paper": 1, "cell": 12, "window": 22, "poster": 18, "agent": 14, "list": 16, "seven": 12, "room": 20, "road": 18, "end": 24, "dark": 1}
LONG = dict(SCENES)
START = dict(zip(LONG, np.cumsum([0] + [n for _, n in SCENES]).tolist()))
LAST = sum(LONG.values())
KNOCKS = (96, 104, 112, 150, 158, 166, 206, 218, 236, 262)                     # on the ship; they grow tired
OUTS = [30 + int(232 * (i / 38) ** 1.45) for i in range(39)]                   # thirty-nine lights go out, more and more slowly
TYPED = ["ESTRELA VÉSPER", "", "Não houve navio.", "Não houve homens.", "A repórter mente."]
KEYS = np.cumsum(np.random.default_rng(3).choice([2, 3, 3, 4, 5], sum(map(len, TYPED)))) + 24
DIPS = (80, 160, 240, 340, 430)                                               # in the red room the lamp sinks, and somebody has moved
END_KNOCKS = (70, 78, 86, 120, 128, 136)
MEN = ((953, 1021), (1010, 1088), (1082, 1166), (1163, 1252), (1248, 1343), (1340, 1434), (1464, 1556))
SHOWN = (30, 62, 90, 114, 134, 150, 190)                                      # when each of the seven is there
ease, KEEP = L.ease, {}


def once(key, make):
    if key not in KEEP:
        KEEP[key] = make()
    return KEEP[key]


def pic(name):
    return once(name, lambda: np.asarray(Image.open(PIC[name]).convert("RGB")).astype(np.float32))


def cam(a, b, c, q):
    """From (x, y, width) b to c"""
    x, y, w = (s + (e - s) * q for s, e in zip(b, c))
    return L.tall(a, x, w, y)


def glow(x, y, size):
    return np.exp(-(((L.X - x) ** 2 + (L.Y - y) ** 2) / size ** 2))[..., None]


def star(x, y, size, power=1.0):
    dx, dy = np.abs(L.X - x), np.abs(L.Y - y)
    ray = np.exp(-dx / (size * .10) - dy / (size * .9)) + np.exp(-dy / (size * .10) - dx / (size * .9))
    return ((ray * 1.1 + np.exp(-np.hypot(dx, dy) / (size * .22))) * power)[..., None] * np.array([235, 240, 255], np.float32)


def ship(j, lit, up=0.0):
    """A black ship on a black sea, seen from the quay. No picture: a shape."""
    def hull():
        im = Image.new("L", (TW, TH))
        d = ImageDraw.Draw(im)
        d.polygon([(110, 905), (1080, 965), (1080, 1330), (290, 1330)], fill=255)
        d.rectangle((640, 720, 1080, 970), fill=255), d.rectangle((760, 560, 960, 730), fill=255), d.rectangle((800, 400, 890, 570), fill=255)
        d.line([(330, 930), (330, 470)], fill=255, width=9), d.line([(330, 500), (120, 905)], fill=255, width=3), d.line([(330, 500), (650, 730)], fill=255, width=3)
        return np.asarray(im.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)[..., None] / 255
    m = once("hull", hull)
    sky = np.array([10, 13, 30], np.float32) + 34 * np.clip((L.Y - 300) / 1000, 0, 1)[..., None] * np.array([.6, .75, 1.35])
    fog = (.5 + .5 * np.sin(L.X / 210 + j / 90 + 1.3 * np.sin(L.Y / 170 - j / 130)))[..., None] * np.exp(-((L.Y - 1130) / 260) ** 2)[..., None]
    a = sky + fog * np.array([16, 22, 34])
    a = a * (1 - m) + np.array([4, 5, 8]) * m
    sx, sy = 250, 330 - up
    a += star(sx, sy, 150 + 12 * np.sin(j / 9))
    hole = (760, 1150)
    a += lit * (glow(*hole, 26) * np.array([255, 190, 90]) * 1.6 + glow(*hole, 130) * np.array([120, 66, 20]))
    sea = 1330
    rows = np.arange(TH)
    back = np.clip((2 * sea - rows + 9 * np.sin(rows / 7.0 + j / 6) + 5 * np.sin(rows / 2.9 - j / 4)).astype(int), 0, TH - 1)
    shift = (8 * np.sin(rows / 11 + j / 7) * np.clip((rows - sea) / 120, 0, 2)).astype(int)
    low = a[back[sea:, None], (np.arange(TW)[None] + shift[sea:, None]) % TW]
    a[sea:] = low * .62 * (.75 + .25 * np.sin(rows[sea:, None, None] * .5 + j / 5))
    return a


def lights(j):
    """Forty lights in the hold. One stays."""
    r = np.random.default_rng(40)
    spots = [(170 + 185 * (i % 5) + r.uniform(-46, 46), 260 + 185 * (i // 5) + r.uniform(-44, 44)) for i in range(40)]
    order = [i for i in r.permutation(40) if i != 22] + [22]
    a = np.zeros((TH // 4, TW // 4, 3), np.float32) + np.array([5, 3, 4])
    y, x = np.mgrid[0:TH // 4, 0:TW // 4].astype(np.float32) * 4
    for n, i in enumerate(order):
        left = 1 if n == 39 else np.clip((OUTS[n] + 9 - j) / 9, 0, 1)
        if left > 0:
            px, py = spots[i]
            if n == 39:
                q = ease(np.clip((j - 268) / 52, 0, 1))
                px, py = px + (540 - px) * q, py + (900 - py) * q
            f = left * (.8 + .2 * np.sin(j / 2.7 + i * 2.1) * np.sin(j / 4.3 + i))
            d = (x - px) ** 2 + ((y - py) * np.where(y < py, .62, 1.25)) ** 2
            a += f * (np.exp(-d / 13 ** 2)[..., None] * np.array([255, 205, 120]) * 1.3 + np.exp(-d / 74 ** 2)[..., None] * np.array([92, 42, 14]))
    return np.asarray(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC)).astype(np.float32)


def typed(a, j):
    n, im = int((KEYS <= j).sum()), Image.new("L", (TW, TH))
    d, f = ImageDraw.Draw(im), once("courier", lambda: ImageFont.truetype("C:/Windows/Fonts/courbd.ttf", 66))
    for i, line in enumerate(TYPED):
        d.text((120, 1290 + 84 * i), line[:max(0, n)], font=f, fill=255)
        n -= len(line)
    m = np.asarray(im).astype(np.float32)[..., None] / 255
    shade = np.clip((L.Y - 1130) / 170, 0, 1)[..., None]
    return a * (1 - .86 * shade) * (1 - m) + np.array([236, 226, 204]) * m


def seven(j):
    """A dark quay. The light finds one man, and one more, and one more"""
    a = pic("seven")
    x, y = np.arange(a.shape[1], dtype=np.float32)[None, :, None], np.arange(a.shape[0], dtype=np.float32)[:, None, None]
    seen = np.zeros_like(x)
    for (x0, x1), at in zip(MEN, SHOWN):
        o = ease(np.clip((j - at) / 9, 0, 1))
        seen = np.maximum(seen, o * np.clip((x - x0 + 26) / 30, 0, 1) * np.clip((x1 + 26 - x) / 30, 0, 1))
    low = np.clip((y - 250) / 130, 0, 1)
    rise = ease(np.clip((j - 10) / 130, 0, 1))
    after = ease(np.clip((j - 190) / 30, 0, 1))
    dark = np.maximum(np.maximum(seen, after), .035)
    return a * (1 - low + low * dark) * (.42 + .58 * rise)


def folk(n):
    if n in ("velvet", "behind", "suit"):
        return L.people(n)
    def make():
        if n == "dalva":
            im = L.cut(L.ROOT / "studio/characters/nina/master-black-full.png", 10, 2)
            im.putalpha(im.getchannel("A").filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1)))
            return im
        src = L.people("suit") if n == "owner" else L.people("dance")[0][3][1]  # the owner has no face; the other Ryo has only an outline
        c = np.asarray(src).copy()
        c[..., :3] = (c[..., :3] * (.02 if n == "owner" else .04)).astype(np.uint8)
        return Image.fromarray(c)
    return once("folk " + n, make)


def red(j):
    """The red room. Nobody looks at anybody, and every time the lamp sinks the owner is nearer."""
    near = sum(j >= d for d in DIPS)
    t, dance = 70 + j / FPS, lambda: L.dancer((j * 1.0) % 240)
    v, b, s, d, o = (folk(n) for n in ("velvet", "behind", "suit", "dalva", "owner"))
    who = [((d, 540, 1640, 940, 1.0),),
           ((o, 860, 1215, 420, 1), (d, 330, 1650, 960, 1.0), (b, 780, 1560, 900, .95)),
           ((o, 760, 1250, 560, 1), (s, 250, 1500, 830, .9), (v, 800, 1700, 1000, 1.05), (d, 500, 1880, 1180, .9)),
           ((o, 300, 1420, 880, 1), (dance(), 560, 1760, 940, 1.0)),
           ((folk("shade"), 300 + 26 * np.sin(j / 17), 1540, 900, 1), (dance(), 730, 1800, 960, 1.0)),
           ((o, 540, 2700, 2350, 1),)][near]
    a = L.room(t, *who)
    if near == 4:                                                              # Evil Ryo: a shade with a red eye
        a += glow(500 + 26 * np.sin(j / 17), 1010, 9) * np.array([255, 30, 14]) * 1.6 * np.clip((j - 352) / 24, 0, 1)
    if near == 5:                                                              # a star where his face should be
        q = ease(np.clip((j - 446) / 60, 0, 1))
        a = a * (1 - .55 * q) + star(540, 640, 60 + 260 * q, q * 1.25)
    lines = ((250, 330, "— Quantos eram?"), (452, 545, "— Nenhum."))
    for go, stop, text in lines:
        a = L.subtitle(a, text, (j - go) / 8, (stop - j) / 8)
    return a * (1 - .94 * max(np.exp(-((j - x) / 4.8) ** 2) for x in DIPS))


def says(a, j, *lines):
    for go, stop, text in lines:
        a = L.subtitle(a, text, (j - go) / 8, (stop - j) / 8)
    return a


def scene(name, j):
    n = LONG[name]
    q = min(1, max(0, j / (n - 1)))
    if name == "ship":
        lit = 1 - .85 * max([np.exp(-((j - k - 2) / 3.2) ** 2) for k in KNOCKS])
        z = 1 + 11 * np.clip((j - 236) / 64, 0, 1) ** 2.6                       # into the porthole
        a = ship(j, lit)
        if z > 1:
            e = 1 - 1 / z
            w, h = TW / z, TH / z
            cx, cy = 540 + (760 - 540) * e * 1.0, 960 + (1150 - 960) * e * 1.0
            l, t = min(max(cx - w / 2, 0), TW - w), min(max(cy - h / 2, 0), TH - h)
            a = np.asarray(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC, box=(l, t, l + w, t + h))).astype(np.float32)
        a = says(a, j, (118, 214, "Isto nunca aconteceu."))
        o = np.clip((j - 30) / 24, 0, 1) * np.clip((100 - j) / 18, 0, 1)
        if o:
            def title():
                im = Image.new("L", (TW, TH))
                ImageDraw.Draw(im).text((TW / 2, 1560), "V É S P E R", font=ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 118), fill=255, anchor="mm")
                return np.asarray(im).astype(np.float32)[..., None] / 255
            m = once("title", title) * o
            a = a * (1 - m) + np.array([196, 30, 34]) * m
        return a * min(1, j / 30)
    if name == "hold":
        return says(lights(j), j, (276, 316, "Quarenta."))
    if name == "owner":                                                        # from the hole where his face should be to her eyes
        a = cam(pic("toast"), (.80, .40, .15), (.80, .42, .36), ease(min(1, j / 150))) if j < 150 else cam(pic("toast"), (.80, .42, .36), (.36, .32, .20), ease(np.clip((j - 150) / 130, 0, 1)))
        a = a * np.array([.92, .74, .78])
        if j < 150:
            o = np.clip((j - 40) / 30, 0, 1) * np.clip((130 - j) / 24, 0, 1)
            a += star(540, 800, 46 + 8 * np.sin(j / 5), .8 * o) * np.array([1, .8, .6])
        return says(a, j, (70, 146, "— Não aconteceu nada."), (232, 312, "— Então eu escrevo isso."))
    if name == "type":
        hit = max([0] + [np.exp(-(j - k) / 2.2) for k in KEYS if k <= j])
        a = cam(pic("type"), (.36, .38, .30), (.53, .22, .22), ease(q))
        return typed(a * np.array([1.0, .78, .70]) * (.80 + .20 * hit), j)
    if name == "press":
        a = cam(pic("press"), (.51, .36, .36), (.51, .16, .14), q ** 1.4)
        return a * np.array([1.0, .62, .58]) * (.86 + .14 * np.sin(j * 2 * np.pi / 14))
    if name == "tip":
        if j < 120:                                                            # somebody with Ryo's outline, all light: he isn't Ryo
            pose = once("master", lambda: L.people("dance")[0][0][1])
            c = np.zeros((TH, TW, 3), np.float32)
            al = np.zeros((TH, TW), np.float32)
            z = pose.resize((round(pose.width * 1.25), round(pose.height * 1.25)), Image.BICUBIC).getchannel("A")
            page = Image.new("L", (TW, TH))
            page.paste(z, (540 - z.width // 2, 1610 - round(z.height * .94)))
            al = np.asarray(page.filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
            door = np.clip((330 - np.abs(L.X - 540)) / 26, 0, 1)[..., None] * np.clip((L.Y - 330) / 26, 0, 1)[..., None] * np.clip((1620 - L.Y) / 10, 0, 1)[..., None]
            c += door * np.array([255, 246, 226]) * (.88 + .05 * np.sin(j / 6))
            c = c * (1 - al * .97) + al * np.array([14, 8, 8])
            spill = np.clip((L.Y - 1620) / 6, 0, 1) * np.exp(-((L.X - 540) / (330 + (L.Y - 1620).clip(0) * .9)) ** 4) * np.exp(-(L.Y - 1620).clip(0) / 190)
            c += spill[..., None] * np.array([150, 120, 92]) + np.array([9, 5, 7])
            return says(c, j, (34, 112, "Anos depois, uma carta."))
        a = cam(pic("desk"), (.40, .60, .22), (.60, .22, .24), ease((j - 120) / (n - 121)))
        a = L.grey(a, (255, 226, 190), (6, 2, 8))
        return says(a, j, (160, 238, "Ela escreveu a verdade.")) * min(1, (j - 119) / 5)
    if name == "news":                                                         # the smile that lasts too long
        a = cam(pic("news"), (.80, .30, .375), (.50, .15, .10), ease(np.clip(j / 200, 0, 1)))
        late = np.clip((j - 130) / 130, 0, 1)
        a = a * (1 - late * np.array([.0, .60, .60])) + late * np.array([14, 0, 0])
        if late:                                                               # her picture trembles, very little
            a = a[:, (np.arange(TW) + int(5 * late * np.sin(j * 1.9))) % TW]
        return says(a, j, (60, 140, "— Coitadinha."))
    if name == "paper":
        a = cam(pic("paper"), (.50, .45, .375), (.53, .30, .16), q ** .7)
        rows = np.arange(TH)
        s = (q * 26 * np.sin(rows / 23 + j / 3) + q * 12 * np.sin(rows / 7 - j / 2)).astype(int)      # the print crawls
        return L.grey(a[rows[:, None], (np.arange(TW)[None] + s[:, None]) % TW], (255, 236, 206), (4, 0, 4)) * (1.35 if j < 2 else 1)
    if name == "cell":
        a = cam(pic("cell"), (.56, .34, .30), (.80, .42, .24), ease(q))            # from her to her shadow
        return L.grey(a, (210, 224, 255), (3, 2, 12)) * (.75 + .25 * np.sin(j / 7) * np.sin(j / 17))
    if name == "window":
        go = ease(np.clip((j - 40) / 170, 0, 1))
        a = cam(pic("window"), (.40, .28, .30), (.76, .27, .25), go) * np.array([.86, .84, 1.06])
        late = np.clip((j - 170) / 90, 0, 1)
        if late:
            a = a * (1 - .3 * late) + star(540 + (.834 - .76) / .25 * TW * 1.0, 960 + (.14 - .27) * 1024 / (.25 * 1536) * TW, 120 + 330 * late, late)
        return says(a, j, (56, 140, "A estrela da tarde"), (160, 256, "é a estrela da manhã."))
    if name == "poster":
        a = np.asarray(once("tallposter", lambda: Image.open(PIC["poster"]).convert("RGB"))).astype(np.float32)
        a = cam(a, (.60, .55, .62), (.30, .20, .40), ease(q))
        a = a * np.array([1.0, .74, .66]) * (.62 + .10 * np.sin(j / 5) * np.sin(j / 13))
        return says(a, j, (40, 134, "Quem trouxe vocês?"))
    if name == "agent":                                                        # the family goes dark; he goes on reading
        gone = np.clip((j - 90) / 90, 0, 1)
        src = pic("letter")
        x = np.arange(src.shape[1])[None, :, None] / src.shape[1]
        dark = 1 - .97 * gone * np.clip((x - .485) / .05, 0, 1)
        a = cam(src * dark, (.56, .42, .3214), (.36, .22, .17), ease(np.clip((j - 40) / 180, 0, 1)))
        return says(a * np.array([1.0, .80, .76]), j, (24, 100, "— Eu trouxe."), (136, 216, "— Eu não sabia."))
    if name == "list":                                                         # he counts: the last name is his own
        a = cam(pic("list"), (.70, .74, .20), (.72, .60, .24), min(1, j / 120)) if j < 128 else cam(pic("list"), (.42, .36, .26), (.41, .32, .15), ease((j - 128) / (n - 129)))
        a = a * np.array([1.0, .80, .72]) * (1 if j < 128 or j > 133 else (j - 127) / 6)
        return says(a, j, (22, 66, "Trinta e oito."), (74, 118, "Trinta e nove."), (168, 196, "Quarenta…"), (200, 284, "Eu era um deles."))
    if name == "seven":
        a = cam(seven(j), (.70, .54, .3214), (.70, .52, .3214), 0) if j < 176 else cam(seven(j), (.70, .52, .3214), (.837, .40, .085), ease((j - 176) / (n - 177)))
        a = a * np.array([.92, .80, .92])
        if j > 214:                                                            # the seventh has eyes
            o = np.clip((j - 214) / 40, 0, 1)
            z = .3214 + (.085 - .3214) * ease((j - 176) / (n - 177))
            cx, cy = .70 + (.837 - .70) * ease((j - 176) / (n - 177)), .52 + (.40 - .52) * ease((j - 176) / (n - 177))
            s = TW / (z * 1792)
            for e in (-7, 7):
                a += glow(540 + (1500 + e - cx * 1792) * s, 960 + (404 - cy * 1024) * s, 2.6 * s) * np.array([255, 30, 14]) * o * 1.4
        return a
    if name == "room":
        return red(j)
    if name == "road":
        if j < 120:
            x = 34 + 89 * j / 119
            a = L.tall(L.frame("road", x), np.interp(x, (34, 48, 60, 72, 96, 123), (.16, .16, .26, .31, .35, .40)), .3164)
            return a * np.array([.80, .66, .82])
        p = (j - 120) / (n - 121)
        a = cam(pic("cab"), (.78, .34, .32), (.42, .38, .20), ease(np.clip((p - .22) / .6, 0, 1)))
        lamp = .72 + .28 * np.sin(j / 8.5)                                     # the street lamps go by
        return says(a * np.array([1.0, .74, .76]) * lamp, j, (140, 196, "— Para onde?"), (206, 262, "— Para o navio."))
    if name == "end":
        lit = 0 if j < 62 else 1 - .85 * max([0] + [np.exp(-((j - k - 2) / 3.2) ** 2) for k in END_KNOCKS])
        return says(ship(600 + j, lit), j, (150, 260, "Quarenta e um."))
    return np.zeros((TH, TW, 3), np.float32)


def picture(i):
    name = [n for n, a in START.items() if a <= i][-1]
    j = i - START[name]
    a, m = scene(name, j), MELT.get(name, 0)
    if j < m:
        before = SCENES[[n for n, _ in SCENES].index(name) - 1][0]
        o = (j + 1) / (m + 1)
        a = a * o + scene(before, LONG[before] + j) * (1 - o)
    a = a * L.EDGE * (1 + .05 * np.sin(i / 9.1) + .04 * np.sin(i / 3.7 + 1))
    if name != "dark":
        a = a + np.random.default_rng(i).normal(0, 5.5, (TH // 3, TW // 3, 1)).repeat(3, 0).repeat(3, 1)
    return a.clip(0, 255).astype(np.uint8)


def sound():
    """Made here, but for one voice: Ryo's "Quarenta... eu era um deles." The knocks on the ship are also Estela's keys, the presses and the last thing we hear."""
    fj, kub = import_module("film-join"), import_module("ryo-kubrick")
    R, n = fj.RATE, LAST * fj.RATE // FPS
    r, x, wet = np.random.default_rng(7), np.zeros((2, n)), np.zeros((2, n))
    sec = lambda name, j=0: (START[name] + j) / FPS
    T = np.arange(n) / R
    level = lambda *p: np.interp(T, [a for a, _ in p], [b for _, b in p])
    one = lambda a: a / np.abs(a).max()

    def put(at, w, g=1.0, side=.5, room=.0):
        w = np.atleast_2d(w)
        w = np.concatenate([w * (1 - side) * 1.4, w * side * 1.4]) if len(w) == 1 else w
        i = int(at * R)
        a, b = max(0, -i), min(w.shape[1], n - i)
        if b > a:
            x[:, i + a:i + b] += w[:, a:b] * g
            wet[:, i + a:i + b] += w[:, a:b] * g * room

    noise = lambda m, lo, hi: (lambda v: v / v.std())(kub.band(r.normal(0, 1, m), lo, hi))

    def knock(g=1.0, low=1.0):                                                # a fist on a steel plate, from inside
        t = np.arange(int(1.3 * R)) / R
        ring = sum(a * np.sin(2 * np.pi * f * low * t + f) * np.exp(-t * d) for f, a, d in ((74, 1, 9), (131, .7, 11), (217, .45, 9), (389, .22, 7), (641, .10, 8)))
        return (ring + noise(len(t), 90, 900) * np.exp(-t * 75) * .5) * np.minimum(1, t / .002) * g

    def pad(at, notes, secs, g, bend=0.0):
        m = int(secs * R)
        t = np.arange(m) / R
        out = np.zeros((2, m))
        for side in (0, 1):
            for note in notes:
                for d in (-.06, .05):
                    p = 2 * np.pi * np.cumsum(kub.hz(note + d * (1 if side else -1) - bend * (t / secs) ** 2 * (1 + (note % 3) * .5))) / R + r.uniform(0, 6)
                    out[side] += sum(np.sin(h * p) / h ** 1.9 for h in range(1, 6))
        put(at, out / len(notes) * np.sin(np.pi * np.linspace(0, 1, m)) ** .7, g, room=.7)

    def swell(secs, lo, hi):
        t = np.linspace(0, 1, int(secs * R))
        return noise(len(t), lo, hi) * t ** 3 * np.minimum(1, (1 - t) * 60)

    def bell(m, secs=2.6):
        t = np.arange(int(secs * R)) / R
        return (np.sin(2 * np.pi * kub.hz(m) * t) + .3 * np.sin(2 * np.pi * 4 * kub.hz(m) * t) * np.exp(-t * 9)) * np.exp(-t * 1.7) * (1 + .35 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / .004)

    def crackle(secs):
        m = int(secs * R)
        return kub.band((r.random(m) > .9985) * r.normal(0, 1, m), 900, 9000) * 14 * np.sin(np.pi * np.linspace(0, 1, m))

    end = sec("dark", -3)
    alive = level((0, 0), (3, 1), (end, 1), (end + .04, 0))
    marks = (("ship", 0, .9), ("ship", 290, 2.0), ("hold", 60, .8), ("hold", 300, .5), ("owner", 40, 1.3), ("owner", 300, .9), ("type", 200, .8), ("press", 100, 1.7), ("tip", 20, .5), ("tip", 240, .7), ("news", 120, .6), ("news", 270, 2.1), ("paper", 0, 1.5),
             ("cell", 20, .8), ("window", 60, .5), ("window", 250, 1.5), ("poster", 40, .9), ("agent", 100, .7), ("list", 60, .45), ("list", 200, .3), ("seven", 60, 1.1), ("seven", 260, 2.3), ("room", 20, .7), ("room", 440, 1.0), ("room", 545, 2.0), ("road", 40, .8), ("end", 40, .9), ("end", 200, 1.2))
    env = level(*((sec(a, b), g) for a, b, g in marks))
    x += np.stack([noise(n, 28, 95) for _ in (0, 1)]) * .050 * alive * env
    x += sum(np.sin(2 * np.pi * 60 * h * T + h) * g for h, g in ((1, 1), (2, .7), (3, .35), (5, .22))) * .020 * alive * env * (1 + .3 * np.sin(2 * np.pi * .37 * T))
    # the harbour: slow water, a horn far away
    for a, b in ((0, sec("hold", 10)), (sec("end", -20), end)):
        m = int((b - a) * R)
        t = np.arange(m) / R
        put(a, np.stack([noise(m, 180, 1100) * (.35 + .65 * np.sin(2 * np.pi * .13 * t + s) ** 2) for s in (0, 1.1)]) * np.minimum(1, t / 2) * np.clip((m / R - t) / .8, 0, 1), .022)
    t = np.arange(int(4.6 * R)) / R
    horn = sum(np.sin(2 * np.pi * 73.4 * h * t * (1 + .0006 * h)) / h ** 1.1 for h in range(1, 9)) * np.minimum(1, t / .5) * np.clip((4.6 - t) / 1.4, 0, 1)
    put(1.0, one(kub.band(horn, 50, 700)), .16, .3, 1.0)
    for i, k in enumerate(KNOCKS):
        put(sec("ship", k), knock(1 if i < 6 else .75, 1 - .012 * i), .34, .6, .6)
    put(sec("ship", 236), swell(2.7, 60, 1500), .10, room=.4)
    # the hold: each light goes with a breath, lower and lower
    for i, k in enumerate(OUTS):
        t = np.arange(int(.5 * R)) / R
        put(sec("hold", k), noise(len(t), 500, 2600) * np.exp(-t * 13) * np.minimum(1, t / .015), .030, .2 + .6 * r.random(), .8)
        if i % 3 == 0 or i > 32:
            put(sec("hold", k), knock(.55, .9 - .006 * i), .20, .5, .8)
    pad(sec("hold", 20), (38, 45, 50, 53), 11.5, .055, 2.0)
    put(sec("hold", 280), bell(62), .07, .5, .9)
    # the owner: the telephone, and a chord too sweet for what is said
    ring = lambda: (lambda t: sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1180, 1), (1420, .8), (2790, .35))) * (np.sin(2 * np.pi * 21 * t) > -.2) * np.minimum(1, t / .01) * np.clip((1.3 - t) / .25, 0, 1))(np.arange(int(1.3 * R)) / R)
    for j, g in ((4, 1), (52, .8)):
        put(sec("owner", j), kub.band(ring(), 700, 5000), .040 * g, .28, .7)
    pad(sec("owner", 60), (34, 46, 53, 57, 60), 5.4, .085), pad(sec("owner", 180), (31, 43, 50, 55, 58, 62), 6.0, .095, .7)
    for d, m in ((190, 74), (222, 70), (250, 69), (286, 62)):
        put(sec("owner", d), bell(m), .055, .6, .9)
    # the keys: the ship knocks back
    for i, k in enumerate(KEYS):
        t = np.arange(int(.09 * R)) / R
        put(sec("type", int(k)), noise(len(t), 1300, 7000) * np.exp(-t * 85), .085, .45 + .15 * r.random(), .15)
        if i % 4 == 0:
            put(sec("type", int(k)), knock(.6 + .4 * i / len(KEYS), .95), .16, .5, .5)
    for k in range(0, 110, 7):                                               # the presses: an engine
        put(sec("press", k), knock(.8, 1.15), .20, .4 + .2 * (k // 7 % 2), .2)
        t = np.arange(int(.12 * R)) / R
        put(sec("press", k + 3.5), noise(len(t), 700, 4000) * np.exp(-t * 40), .05, .5, .2)
    # the letter, the truth
    pad(sec("tip", 6), (45, 52, 57, 64), 5.4, .06)
    put(sec("tip", 34), bell(76, 3), .05, .5, 1.0), put(sec("tip", 70), bell(69, 3), .05, .5, 1.0)
    for k in range(126, 246, 5):
        t = np.arange(int(.08 * R)) / R
        put(sec("tip", k + r.integers(0, 3)), noise(len(t), 1500, 7000) * np.exp(-t * 90), .055, .5, .1)
    # she is so kind: a lullaby that melts
    pad(sec("news", 0), (38, 50, 57, 62, 66), 4.6, .10), pad(sec("news", 92), (36, 48, 55, 60, 64), 8.0, .13, 3.2)
    for d, m in ((16, 78), (34, 76), (52, 74), (82, 69), (104, 71), (126, 69), (156, 66), (190, 65)):
        put(sec("news", d), bell(m - 12), .060, .45, .9)
    put(sec("news", 150), swell(5.4, 60, 1100), .13)
    for k in range(6):                                                       # flashbulbs
        put(sec("paper", 4 + 16 * k), swell(.35, 1500, 9000)[::-1], .07, .2 + .12 * k, .4)
    t = np.arange(int(2.6 * R)) / R                                          # the door of the cell
    clang = sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t * d) for f, a, d in ((97, 1, 3), (241, .7, 3.6), (533, .5, 4.4), (887, .35, 6), (1490, .2, 8)))
    put(sec("cell", 1), one(clang + noise(len(t), 200, 5000) * np.exp(-t * 50) * .5), .34, .5, .8)
    for k in (70, 78, 86):
        put(sec("cell", k), knock(.7), .20, .7, .8)
    # one star
    pad(sec("window", 10), (33, 45, 52, 57, 61, 64), 6.2, .085), pad(sec("window", 140), (38, 50, 57, 62, 66, 69), 7.0, .105)
    for d, m in ((56, 81), (100, 76), (160, 78), (205, 86)):
        put(sec("window", d), bell(m - 12, 3.4), .060, .5, 1.0)
    # the poster: a cheerful tune from a bad gramophone
    m = int(5.6 * R)
    tune = np.zeros(m)
    for i, q in enumerate((62, 64, 66, 69, 69, 66, 69, 71, 69, 66, 64, 62, 64, 66)):
        w = one(np.atleast_2d(kub.pluck(q, .9, 7)).mean(0))
        a = int((.1 + i * .37) * R)
        tune[a:a + len(w)] += w[:len(tune[a:a + len(w)])]
    slow = np.cumsum(1 - .34 * np.linspace(0, 1, m) ** 2 + .012 * np.sin(np.arange(m) / R * 2 * np.pi * 1.3))
    put(sec("poster", 6), kub.band(np.interp(slow, np.arange(m), tune), 450, 2600), .17, .5, .3), put(sec("poster", 0), crackle(6.2), .05, .5)
    pad(sec("agent", 10), (38, 45, 53, 57), 8.8, .07, .9)
    for d, q in ((70, 65), (120, 64), (176, 57)):
        put(sec("agent", d), one(kub.pluck(q, 2.4, 6)), .10, .4, .8)
    # he counts
    for k in (20, 72):
        put(sec("list", k), knock(.6, .85), .22, .5, .8)
    s = fj.read(str(LF / "ryo-kurosawa/take/c8/s1.mp4"), 0)[1]
    t = np.arange(s.shape[1]) / R
    s = (s * np.clip(np.minimum(t - 1.12, 5.2 - t) / .06, 0, 1))[:, int(1.0 * R):int(5.25 * R)]
    put(sec("list", 162), one(s), .66, room=.10)
    # the seven: a heart that gains one beat each time
    for i, a in enumerate(SHOWN):
        put(sec("seven", a), kub.drum(26 + i)[0], .42 + .03 * i, .3 + .06 * i, .4)
    put(sec("seven", 176), swell(4.1, 50, 1800), .14, room=.3)
    pad(sec("seven", 150), (26, 27, 38, 44), 5.8, .10, -.8)
    # the red room: slow bass, brushes
    beat = 60 / 69
    line = [38, 45, 44, 41, 36, 43, 42, 39, 34, 41, 40, 37, 33, 40, 39, 37, 38, 45, 44, 41]
    melody = {1: 69, 2.66: 68, 4: 65, 5.66: 62, 8: 70, 8.66: 69, 10: 65, 12: 64, 13.66: 61, 15: 62}
    for i, q in enumerate(line):
        at = sec("room", 14) + i * beat
        if at < sec("room", 432):
            put(at, one(kub.pluck(q, 1.2, 5)), .28, .45, .15)
            for d, g in ((0, .5), (.66, 1)):
                t = np.arange(int(.25 * R)) / R
                put(at + d * beat, noise(len(t), 3500, 11000) * np.exp(-t * 22), .011 * g, .35, .3)
            if i % 2:
                t = np.arange(int(.16 * R)) / R
                put(at, noise(len(t), 1400, 5200) * np.exp(-t * 60), .06, .62, .9)
    for b, q in melody.items():
        put(sec("room", 14) + b * beat, bell(q), .075, .6, .8)
    for d in DIPS:
        put(sec("room", d - 9), crackle(.8), .10, .5, .4), put(sec("room", d), kub.drum(28)[0], .50, .5, .5)
    put(sec("room", 452), swell(4.4, 60, 2400), .15, room=.4), pad(sec("room", 436), (26, 38, 50, 56), 5.4, .11, -.5)
    # the taxi
    a, m = sec("road", -8), int(278 / FPS * R)
    t = np.arange(m) / R
    put(a, noise(m, 45, 210) * (.75 + .25 * np.sin(2 * np.pi * 12.5 * t)) * np.minimum(1, t / 1.2) * np.clip((m / R - t) / 1.0, 0, 1), .060, .45)
    pad(sec("road", 20), (38, 50, 57, 60, 64), 5.6, .075, .4), put(sec("road", 206), bell(57, 3), .07, .5, .9)
    # the ship again, and three knocks more
    put(sec("end", 0), one(kub.band(horn, 50, 700)), .13, .3, 1.0)
    for k in END_KNOCKS:
        put(sec("end", k), knock(1), .40, .6, .5)
    put(sec("end", 150), bell(62), .07, .5, .9), pad(sec("end", 130), (26, 38, 45, 50), 4.2, .07)
    x += kub.hall(wet, 2.8, 1.0) - wet
    x *= np.where(T > end + .04, 0, 1)
    put(end + .04, knock(1), .5)                                            # one last knock, in the dark
    print("loudest before the limit", round(float(np.abs(x).max()), 2), {a: round(float(np.sqrt((x[:, int(sec(a) * R):int((sec(a) + b / FPS) * R)] ** 2).mean())), 3) for a, b in SCENES})
    return (np.tanh(x * 1.15) / 1.1).astype(np.float32), R


PARTS = 16


def part(p):
    a, b = LAST * p // PARTS, LAST * (p + 1) // PARTS
    with av.open(str(OUT / f"part-{p}.mp4"), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "20", "preset": "fast", "threads": "2"})
        v.width, v.height, v.pix_fmt = TW, TH, "yuv420p"
        for i in range(a, b):
            f = av.VideoFrame.from_ndarray(picture(i), format="rgb24")
            f.pts = i - a
            c.mux(v.encode(f))
        c.mux(v.encode())
    return b - a


def main(draw):
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        made = [pool.submit(part, p) for p in range(PARTS)] if draw else []
        x, R = sound()
        assert sum(m.result() for m in made) == LAST * draw
    with av.open(str(OUT / "vesper.mp4"), "w", options={"movflags": "faststart"}) as c:
        parts = [av.open(str(OUT / f"part-{p}.mp4")) for p in range(PARTS)]
        v, s = c.add_stream_from_template(parts[0].streams.video[0]), c.add_stream("aac", rate=R)
        s.bit_rate = 160000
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
    print(f"{float(base):.1f} s, {(OUT / 'vesper.mp4').stat().st_size / 1e6:.1f} MB")


def small(i):
    return Image.fromarray(picture(i)).resize((135, 240), Image.LANCZOS)


def sheet(path, *only):
    want = [START[n] + int(d * q) for n, d in SCENES[:-1] if not only or n in only for q in ((.1, .5, .9) if d < 170 else (.06, .22, .38, .54, .70, .84, .97) if d < 500 else np.linspace(.04, .98, 13))]
    page = Image.new("RGB", (14 * 137, -(-len(want) // 14) * 245))
    with ProcessPoolExecutor(5) as pool:
        for a, (i, f) in enumerate(zip(want, pool.map(small, want, chunksize=4))):
            ImageDraw.Draw(f).text((3, 3), f"{i / FPS:.1f}", fill=(255, 255, 0))
            page.paste(f, (a % 14 * 137, a // 14 * 245))
    page.save(path, quality=92)


def big(path, *at):
    page = Image.new("RGB", (len(at) * 480, 854))
    for i, t in enumerate(at):
        page.paste(Image.fromarray(picture(int(float(t) * FPS))).resize((478, 850), Image.LANCZOS), (i * 480, 0))
    page.save(path, quality=92)


if __name__ == "__main__" and sys.argv[1:2] == ["big"]:
    big(*sys.argv[2:])
if __name__ == "__main__" and sys.argv[1:2] == ["sheet"]:
    print(LAST / FPS, "s")
    sheet(*sys.argv[2:])
if __name__ == "__main__" and sys.argv[1:] in ([], ["mix"]):
    main(sys.argv[1:] != ["mix"])
