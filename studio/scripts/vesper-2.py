"""Vésper in two shorter clips, and more surreal (Marco, 2026-12-30: "break down the first cut into two smaller clips, we can have repetition, and I want more surrealism"). No GPU.
a: "Nunca aconteceu" (the ship, the owner, Estela). b: "Quarenta" (Ryo, the seven, the red room).

Usage: python -X utf8 studio/scripts/vesper-2.py a|b [sheet <jpg> [scene...] | mix]     -> outputs/last-fare/vesper/film/vesper-<a|b>.mp4
The scenes are those of vesper.py with something wrong in them; its sound is cut along with them.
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
v = import_module("vesper")
L, TW, TH, FPS, once, ease = v.L, v.TW, v.TH, v.FPS, v.once, v.ease
# (scene, pictures, where its sound comes from: (scene of vesper.py, first picture, backwards?))
FILMS = {"a": [("ship", 300, ("ship", 0, 0)), ("hold", 320, ("hold", 0, 0)), ("owner", 330, ("owner", 0, 0)), ("type", 250, ("type", 0, 0)), ("news", 280, ("news", 0, 0)), ("paper", 100, ("paper", 0, 0)),
               ("cell", 150, ("cell", 0, 0)), ("window", 270, ("window", 0, 0)), ("eye", 168, ("end", 42, 0)), ("dark", 24, ("dark", 0, 0))],
         "b": [("relight", 170, ("hold", 60, 1)), ("tip", 118, ("tip", 0, 0)), ("poster", 150, ("poster", 0, 0)), ("agent", 230, ("agent", 0, 0)), ("list", 300, ("list", 0, 0)), ("seven", 280, ("seven", 0, 0)),
               ("rain", 190, ("window", 60, 1)), ("room", 560, ("room", 0, 0)), ("road", 270, ("road", 0, 0)), ("eye", 168, ("end", 42, 0)), ("dark", 24, ("dark", 0, 0))]}
FILM = next((a for a in sys.argv[1:2] if a in FILMS), "a")
MUTE = [False]                                                                 # no words yet: they are written after the picture has been bent
CUTS = {"dark", "paper"}                                                       # these come with a hard cut, the others melt


def subtitle(a, text, come, go):
    """As in lynch.py, but it can be read on white paper too"""
    o = min(1, max(0, come)) * min(1, max(0, go))
    if not o or not text or MUTE[0]:
        return a
    def make():
        m = Image.new("L", (TW, TH))
        ImageDraw.Draw(m).text((TW / 2, 1600), text, font=ImageFont.truetype("C:/Windows/Fonts/georgiai.ttf", 82), fill=255, anchor="mm")
        s = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16))
        return np.asarray(m).astype(np.float32)[..., None] / 255, np.clip(np.asarray(s).astype(np.float32)[..., None] / 255 * 1.9, 0, .9)
    m, s = once("text " + text, make)
    a = a * (1 - s * o)
    return a * (1 - m * o) + np.array([250, 226, 140]) * m * o


L.subtitle = subtitle


def flood(a, top, j):
    """The sea is in the room"""
    top = int(top)
    if top >= TH - 4:
        return a
    a, rows = a.copy(), np.arange(top, TH)
    deep = (rows - top) / 300
    back = np.clip(2 * top - rows + 10 * np.sin(rows / 9 + j / 5) + 5 * np.sin(rows / 3.1 - j / 4), 0, TH - 1).astype(int)
    side = (12 * np.sin(rows / 13 + j / 6) * np.clip(deep, .15, 1.4)).astype(int)
    low = a[back[:, None], (np.arange(TW)[None] + side[:, None]) % TW]
    under = a[rows[:, None], (np.arange(TW)[None] + side[:, None] // 2) % TW]
    mix = np.clip(.75 - .25 * deep, .4, .75)[:, None, None]
    a[top:] = (low * mix + under * (1 - mix)) * np.array([.42, .60, .74]) * (.86 + .14 * np.sin(rows / 4 + j / 5))[:, None, None]
    a[max(0, top - 2):top + 3] += np.array([70, 90, 100], np.float32)
    return a


def drip(a, q, j):
    """Paint that runs"""
    x = np.arange(TW)
    run = (q ** 1.6 * 520 * (.35 + .65 * (.5 + .5 * np.sin(x / 41 + 2 * np.sin(x / 97))) ** 2) * (1 + .1 * np.sin(j / 9 + x / 60)))[None]
    y = np.arange(TH)[:, None]
    return a[np.clip(y - run * (y / TH) ** .8, 0, TH - 1).astype(int), x[None]]


def hull(x, scale=1.0):
    """The ship as a shape, wherever it has no business to be"""
    def make():
        im = Image.new("L", (1500, 1000))
        d = ImageDraw.Draw(im)
        d.polygon([(10, 560), (1490, 600), (1400, 990), (190, 990)], fill=255), d.rectangle((700, 330, 1180, 610), fill=255), d.rectangle((840, 170, 1060, 340), fill=255), d.rectangle((890, 20, 980, 180), fill=255)
        d.line([(300, 590), (300, 120)], fill=255, width=10)
        return im
    im = once("shape", make)
    im = im.resize((int(1500 * scale), int(1000 * scale)), Image.BILINEAR)
    page = Image.new("L", (TW, TH))
    page.paste(im, (int(x), L.FLOOR + 14 - im.height))
    return np.asarray(page).astype(np.float32)[..., None] / 255


SAIL = [None]
plain = L.curtain


def curtain(t, h=L.FLOOR + 20):
    a = plain(t, h)
    if SAIL[0] is not None:
        kind, q, j = SAIL[0]
        if kind == "ship":                                                     # it sails past, behind them
            x = 1150 - 2500 * q
            a = a * (1 - .95 * hull(x, .95)[:h])
            for i in range(5):
                a += v.glow(x + (330 + 190 * i) * .95, L.FLOOR - 200, 13)[:h] * np.array([255, 190, 90]) * 1.5
        else:                                                                  # an eye in the folds
            e = once("bigeye", lambda: v.cam(v.pic("eyes"), (.53, .31, .20), (.53, .31, .20), 0))
            e = (e @ np.array([.3, .59, .11], np.float32))[..., None] / 255
            e = np.roll(e, -380, 0)[:h]
            lid = np.clip((np.sin(np.pi * q) * 420 - np.abs(L.Y[:h] - 575)) / 70, 0, 1)[..., None]
            a = a * (1 - .85 * lid) + lid * (a * e * 1.9 + e ** 2 * np.array([120, 20, 24]))
    return a


L.curtain = curtain


def eye(j, n):
    """The porthole looks back"""
    q = j / (n - 1)
    a = v.ship(600 + j, 0)
    grow = ease(np.clip((j - 20) / 96, 0, 1))
    r, x, y = 24 + 1010 * grow ** 2.2, 760 + (540 - 760) * grow, 1150 + (940 - 1150) * grow
    if FILM == "a":
        e = once("eye a", lambda: v.cam(v.pic("eyes"), (.53, .31, .16), (.53, .31, .16), 0))
    else:
        e = L.grey(L.tall(L.frame("eye", 20 + 80 * q), .27, .20, .56), (255, 224, 190), (8, 2, 4))
    small = max(.10, min(1, r / 520))                                           # the whole eye fits in the hole at first
    if small < 1:
        w, h = max(2, round(TW * small)), max(2, round(TH * small))
        s = np.asarray(Image.fromarray(e.clip(0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32)
        page = np.zeros_like(a)
        x0, y0 = int(x - w / 2), int(y - h / 2)
        cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(TW, x0 + w), min(TH, y0 + h)
        page[cy0:cy1, cx0:cx1] = s[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
        e = page
    d = np.hypot(L.X - x, L.Y - y)
    m = np.clip((r - d) / 5, 0, 1)[..., None]
    ring = np.exp(-((d - r * 1.05) / (4 + r * .035)) ** 2)[..., None]
    a = a * (1 - m) + e * m * np.array([1.05, .86, .74]) + ring * np.array([120, 84, 44])
    shut = ease(np.clip((j - 146) / 12, 0, 1))                                   # and closes
    a *= np.clip(((1 - shut) * 1000 - np.abs(L.Y - 960)) / 60, 0, 1)[..., None]
    return v.says(a, j, (92, 142, "Isto nunca aconteceu." if FILM == "a" else "Quarenta e um."))


def rain(j, n):
    """Men in hats come down like rain; forty lights go up"""
    a = v.ship(j + 200, .25) * 1.25
    men, r = once("men", lambda: import_module("ryo-glauber").puppets()), np.random.default_rng(77)
    im, edge = Image.new("L", (TW, TH)), Image.new("L", (TW, TH))
    for i in range(26):
        z = r.uniform(.28, 1.0)
        m = once(f"man {i}", lambda: men[i % 7].resize((max(1, int(men[i % 7].width * z)), int(470 * z)), Image.LANCZOS))
        x, y = int(r.uniform(-60, TW - 60)), int((r.uniform(0, 2600) + j * (3 + 7 * z)) % 2600 - 560)
        edge.paste(255, (x, y), m), im.paste(0, (x, y), m.filter(ImageFilter.MaxFilter(5))), im.paste(255, (x, y), m)
    s = np.asarray(im).astype(np.float32)[..., None] / 255
    rim = np.asarray(im.filter(ImageFilter.MaxFilter(7))).astype(np.float32)[..., None] / 255 - s
    a = a * (1 - s) + s * np.array([5, 6, 10]) + rim * np.array([72, 92, 140])
    for i in range(40):
        x, y = r.uniform(80, TW - 80) + 24 * np.sin(j / 19 + i), 1500 + r.uniform(0, 900) - j * r.uniform(5, 11)
        if -50 < y < 1500:
            a += v.glow(x, y, 8) * np.array([255, 205, 120]) + v.glow(x, y, 44) * np.array([70, 34, 12])
    return a


def bare(make, *a):
    MUTE[0] = True
    f = make(*a)
    MUTE[0] = False
    return f


def scene(name, j, n):
    q = min(1, max(0, j / (n - 1)))
    if name == "hold":                                                         # one light is an eye, for a moment
        return v.scene(name, j)
    if name == "relight":                                                      # time runs backwards: they are all alive again
        return v.lights(300 - 1.65 * j) if j < 176 else v.lights(10)
    if name == "owner":                                                        # his head is the hold
        a = v.scene(name, j)
        def inside():
            src = v.pic("toast")
            m = ((src.max(-1) < 30) * 255).astype(np.uint8)
            h, w = m.shape
            yy, xx = np.mgrid[0:h, 0:w]
            m[(xx < .665 * w) | (xx > .90 * w) | (yy < .19 * h) | (yy > .60 * h)] = 0
            m = Image.fromarray(m).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(4))
            return np.repeat(np.asarray(m).astype(np.float32)[..., None], 3, 2)
        src = once("inside", inside)
        m = v.cam(src, (.80, .40, .15), (.80, .42, .36), ease(min(1, j / 150))) if j < 150 else v.cam(src, (.80, .42, .36), (.36, .32, .20), ease(np.clip((j - 150) / 130, 0, 1)))
        if m.max() > 8:
            lamps = v.lights(24 + 1.25 * j)
            lamps = np.asarray(Image.fromarray(lamps.clip(0, 255).astype(np.uint8)).resize((760, 1351), Image.LANCZOS)).astype(np.float32)
            page = np.zeros_like(a)
            page[160:1511, 160:920] = lamps
            a = a + page * m / 255 * 1.25 * np.clip(j / 30, 0, 1)
        return a
    if name == "type":                                                         # with every line the sea rises
        a = v.scene(name, j)
        k = int((v.KEYS <= j).sum()) / len(v.KEYS)
        text = a[1270:1700].copy()
        a = flood(a, 1290 - 640 * ease(k), j)
        return np.concatenate([a[:1270], np.maximum(a[1270:1700], np.where(text.min(-1, keepdims=True) > 90, text, 0)), a[1700:]])
    if name == "news":                                                         # at last only the smile is left, and the star
        a = v.scene(name, j)
        gone = ease(np.clip((j - 196) / 44, 0, 1))
        if gone:
            keep = np.exp(-((((L.X - 545) / 255) ** 2 + ((L.Y - 1330) / 120) ** 2) ** 2)) + np.exp(-((((L.X - 165) / 105) ** 2 + ((L.Y - 1170) / 150) ** 2) ** 2))
            a = a * (1 - gone * (1 - np.clip(keep, 0, 1)))[..., None]
        return a
    if name == "paper":
        return drip(v.scene(name, j), q, j)
    if name == "cell":                                                         # the room turns over, and she stays where she is
        a = flood(v.scene(name, j), 1800 - 700 * ease(q), j)
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((TW * 13 // 10, TH * 13 // 10), Image.BILINEAR).rotate(-32 * ease(q), Image.BICUBIC)
        w, h = im.size
        return np.asarray(im.crop(((w - TW) // 2, (h - TH) // 2, (w - TW) // 2 + TW, (h - TH) // 2 + TH))).astype(np.float32)
    if name == "window":                                                       # the town hangs from the sky
        a = bare(v.scene, name, j)
        o = ease(np.clip((j - 120) / 60, 0, 1))
        if o:
            turned = a[::-1] * np.array([.8, .9, 1.1])
            top = np.clip((700 * o - L.Y) / 220, 0, 1)[..., None]
            a = a * (1 - top) + turned * top
        return v.says(a, j, (56, 140, "A estrela da tarde"), (160, 256, "é a estrela da manhã."))
    if name == "tip":
        a = bare(v.scene, name, j)                                                   # the light from the door is the sea
        return v.says(flood(a, 1640, j), j, (34, 112, "Anos depois, uma carta."))
    if name == "poster":
        return v.says(drip(bare(v.scene, name, j), max(0, q * 1.25 - .25), j), j, (40, 134, "Quem trouxe vocês?"))
    if name == "agent":                                                        # they go, and their places fill with lights
        a = bare(v.scene, name, j)
        return v.says(flood(a, 1960 - 760 * ease(q), j), j, (24, 100, "— Eu trouxe."), (136, 216, "— Eu não sabia."))
    if name == "list":
        a = bare(v.scene, name, j)
        if j < 128:                                                            # the names crawl off the paper
            s = np.clip(j / 110, 0, 1) ** 2
            y, x = np.arange(TH)[:, None], np.arange(TW)[None]
            return v.says(a[np.clip(y + 26 * s * np.sin(x / 17 + j / 5), 0, TH - 1).astype(int), np.clip(x + 34 * s * np.sin(y / 21 - j / 4), 0, TW - 1).astype(int)], j, (22, 66, "Trinta e oito."), (74, 118, "Trinta e nove."))
        o = ease(np.clip((j - 196) / 26, 0, 1))
        if not o:
            return v.says(a, j, (168, 196, "Quarenta…"))
        face = v.cam(v.pic("list"), (.42, .36, .26), (.41, .32, .15), ease((j - 128) / (n - 129))) * np.array([1.0, .80, .72])
        band = face[430:1070]
        g = (band @ np.array([.3, .59, .11], np.float32))[..., None]
        master = np.clip(30 + g * 1.5, 0, 255) * np.array([.98, 1.0, 1.02])       # one is all light, one is himself, one is dark
        evil = g ** 1.25 * .20 * np.array([1.5, .25, .22])
        three = np.concatenate([master, band, evil[:, ::-1]])
        cut = [int(640 * o), TH - int(640 * o)]
        out = a.copy()
        out[:cut[0]], out[cut[1]:] = three[640 - cut[0]:640], three[1280:1280 + TH - cut[1]]
        if o == 1:
            out[640:1280] = three[640:1280]
        for y in cut:
            out[max(0, y - 5):y + 5] = 0
        return v.says(out, j, (200, 284, "Eu era um deles."))
    if name == "room":
        near = sum(j >= d for d in v.DIPS)
        lo, hi = ((0,) + v.DIPS)[near], (v.DIPS + (n,))[near]
        SAIL[0] = ("eye", (j - lo) / (hi - lo), j) if near == 1 else ("ship", (j - v.DIPS[2]) / (v.DIPS[4] - v.DIPS[2]), j) if near in (3, 4) else None
        a = bare(v.red, j)
        SAIL[0] = None
        if near == 2:                                                          # the same three hang from the ceiling
            up = a[::-1]
            m = np.clip((760 - L.Y) / 160, 0, 1)[..., None]
            a = a * (1 - m) + np.roll(up, -400, 0) * m
        if near in (3, 4):
            a = flood(a, 1840 - 90 * (near == 4) - .2 * (j - v.DIPS[2]), j)
        return v.says(a, j, (250, 330, "— Quantos eram?"), (452, 545, "— Nenhum."))
    if name == "road":                                                         # the taxi drives on the sea
        a = bare(v.scene, name, j)
        if j < 120:
            return flood(a, 1330, j)
        return v.says(flood(a, 1990 - 5.2 * (j - 120), j), j, (140, 196, "— Para onde?"), (206, 262, "— Para o navio."))
    if name == "seven":
        a = v.scene(name, j)
        o = ease(np.clip((j - 226) / 50, 0, 1))                                  # the seventh grows a second head of light
        return a * (1 - .5 * o) + v.star(540, 960 - 60 * o, 60 + 420 * o, o * .9) * np.array([1, .25, .2])
    if name == "eye":
        return eye(j, n)
    if name == "rain":
        return rain(j, n)
    return v.scene(name, j)


def plan():
    s = FILMS[FILM]
    return s, np.cumsum([0] + [n for _, n, _ in s]).tolist()


def picture(i):
    s, at = plan()
    k = max(k for k in range(len(s)) if at[k] <= i)
    name, n, _ = s[k]
    j = i - at[k]
    a = scene(name, j, n)
    if k and j < 14 and name not in CUTS:
        o = (j + 1) / 15
        b, m, _ = s[k - 1]
        a = a * o + scene(b, m + j, m) * (1 - o)
    a = a * L.EDGE * (1 + .05 * np.sin(i / 9.1) + .04 * np.sin(i / 3.7 + 1))
    if name != "dark":
        a = a + np.random.default_rng(i).normal(0, 5.0, (TH // 3, TW // 3, 1)).repeat(3, 0).repeat(3, 1)
    return a.clip(0, 255).astype(np.uint8)


def small(i):
    return Image.fromarray(picture(i)).resize((159, 282), Image.LANCZOS)


def sheet(path, *only):
    s, at = plan()
    want = [a + int(n * q) for (name, n, _), a in zip(s, at) if name != "dark" and (not only or name in only) for q in (np.linspace(.04, .97, 12) if n > 500 else (.12, .4, .65, .82, .96) if n > 165 else (.2, .6, .95))]
    page = Image.new("RGB", (12 * 160, -(-len(want) // 12) * 284))
    with ProcessPoolExecutor(5) as pool:
        for k, (i, f) in enumerate(zip(want, pool.map(small, want, chunksize=3))):
            ImageDraw.Draw(f).text((3, 3), f"{i / FPS:.1f}", fill=(255, 255, 0))
            page.paste(f, (k % 12 * 160, k // 12 * 284))
    page.save(path, quality=92)


def sound():
    x, R = v.sound()
    s, at = plan()
    out = np.zeros((2, at[-1] * R // FPS))
    soft = 14 * R // FPS
    for k, (name, n, (src, first, back)) in enumerate(s):
        a, m = (v.START[src] + first) * R // FPS, n * R // FPS + (0 if k == len(s) - 1 or s[k + 1][0] in CUTS else soft)
        w = x[:, a:a + m].astype(np.float64).copy()
        if back:
            w = w[:, ::-1].copy()
        w = np.pad(w, ((0, 0), (0, m - w.shape[1])))
        if k and name not in CUTS:
            w[:, :soft] *= np.sin(np.linspace(0, np.pi / 2, soft))
        if m > n * R // FPS:
            w[:, -soft:] *= np.cos(np.linspace(0, np.pi / 2, soft))
        i = at[k] * R // FPS
        w = w[:, :out.shape[1] - i]
        out[:, i:i + w.shape[1]] += w
    print(FILM, out.shape[1] / R, "s, peak", round(float(np.abs(out).max()), 2))
    return (out / max(1, np.abs(out).max() / .85)).astype(np.float32), R


PARTS = 10


def part(p):
    n = plan()[1][-1]
    a, b = n * p // PARTS, n * (p + 1) // PARTS
    with av.open(str(v.OUT / f"{FILM}-{p}.mp4"), "w") as c:
        o = c.add_stream("libx264", rate=FPS, options={"crf": "20", "preset": "fast", "threads": "2"})
        o.width, o.height, o.pix_fmt = TW, TH, "yuv420p"
        for i in range(a, b):
            f = av.VideoFrame.from_ndarray(picture(i), format="rgb24")
            f.pts = i - a
            c.mux(o.encode(f))
        c.mux(o.encode())
    return b - a


def main(draw):
    path = v.OUT / f"vesper-{FILM}.mp4"
    with ProcessPoolExecutor(5) as pool:
        made = [pool.submit(part, p) for p in range(PARTS)] if draw else []
        x, R = sound()
        assert sum(m.result() for m in made) == plan()[1][-1] * draw
    with av.open(str(path), "w", options={"movflags": "faststart"}) as c:
        parts = [av.open(str(v.OUT / f"{FILM}-{p}.mp4")) for p in range(PARTS)]
        o, s = c.add_stream_from_template(parts[0].streams.video[0]), c.add_stream("aac", rate=R)
        s.bit_rate = 192000
        packets, base = [], Fraction(0)
        for p in parts:
            st = p.streams.video[0]
            mine = [q for q in p.demux(st) if q.dts is not None]
            for q in mine:
                q.pts, q.dts = q.pts + int(base / st.time_base), q.dts + int(base / st.time_base)
                packets.append((float(q.dts * st.time_base), o, q))
            base += Fraction(len(mine), FPS)
        for i in range(0, x.shape[1], 1024):
            f = av.AudioFrame.from_ndarray(np.ascontiguousarray(x[:, i:i + 1024]), format="fltp", layout="stereo")
            f.sample_rate, f.pts = R, i
            packets += [(float(q.pts * q.time_base), s, q) for q in s.encode(f)]
        packets += [(float(q.pts * q.time_base), s, q) for q in s.encode(None)]
        for _, st, q in sorted(packets, key=lambda e: e[0]):
            q.stream = st
            c.mux(q)
    print(f"{path.name}: {float(base):.1f} s, {path.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    sheet(*sys.argv[3:]) if sys.argv[2:3] == ["sheet"] else main(sys.argv[2:3] != ["mix"])
