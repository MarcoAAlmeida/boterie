"""The opening of issue 2 once more, in the manner of Andrei Tarkovsky (Marco, 2026-12-29): long takes, brown monochrome until the light brings colour, water, rain indoors. No GPU, no voices.

Usage: python -X utf8 studio/scripts/ryo-tarkovsky.py [--sound]     -> outputs/last-fare/ryo-film/film/tarkovsky.mp4 and tarkovsky.wav
Each shot is drawn by a process of its own, all at once. The sound (drops, rain, wind, a far train, a slow organ chorale written for this film) is made by numpy.
"""
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from importlib import import_module

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ryo = import_module("ryo-film")
W, H, FPS, RATE = 1344, 768, 24, 48000
TAKES, ART, OUT = ryo.OUT / "take", ryo.ART, ryo.OUT / "film"
# shot: seconds
PLAN = [("dock", 15), ("water", 17), ("kata", 21), ("nape", 14), ("light", 4), ("light2", 4), ("her", 15), ("him", 15), ("snow", 20)]
AT, _t = {}, 0
for _n, _s in PLAN:
    AT[_n] = _t
    _t += _s
TOTAL = _t


# ---------------------------------------------------------------- pictures
def clip(name, a=0, b=None):
    with av.open(str(TAKES / f"{name}.mp4")) as c:
        return [f.to_ndarray(format="rgb24") for f in c.decode(video=0)][a:b]


def slow(frames, n):
    """n pictures out of fewer: neighbours melt into each other"""
    for k in range(n):
        p = k * (len(frames) - 1) / (n - 1)
        i, m = int(p), p % 1
        a = frames[i].astype(np.float32)
        yield a if m < .02 else a * (1 - m) + frames[min(i + 1, len(frames) - 1)].astype(np.float32) * m


def still(name):
    return Image.open(ART / f"{name}.png").convert("RGB")


def drift(im, a, b, n):
    """(left, top, width) from a to b, all in parts of the picture; starts and stops as gently as a heavy camera on rails"""
    for k in range(n):
        e = k / (n - 1)
        e = e * .75 + .25 * e * e * (3 - 2 * e)
        x, y, w = (p + (q - p) * e for p, q in zip(a, b))
        yield np.asarray(im.resize((W, H), Image.BICUBIC, box=(x * im.width, y * im.height, (x + w) * im.width, (y + w) * im.height))).astype(np.float32)


def brown(f, colour=0.0):
    """0: brown monochrome, 1: the painting's own colours, a little faded"""
    g = f @ np.array([.35, .5, .15], np.float32)
    g = 255 * (g / 255) ** 1.08
    mono = np.stack([g * 1.02, g * .84, g * .6], -1)
    if colour <= 0:
        return mono
    return mono * (1 - colour) + (f * .85 + g[..., None] * .15) * colour


class Drops:
    """Rain (long and quick) or snow (round and slow), in three depths"""

    def __init__(self, kind, count, seed):
        r = np.random.default_rng(seed)
        self.kind = kind
        self.x, self.y, self.z = r.random(count) * W, r.random(count) * H, r.choice([.45, .7, 1], count, p=[.5, .32, .18])
        self.p = r.random(count) * 6.28

    def __call__(self, f, k, strength=1.0):
        im = Image.new("L", (W, H))
        d = ImageDraw.Draw(im)
        for x, y, z, p in zip(self.x, self.y, self.z, self.p):
            if self.kind == "rain":
                y = (y + k * 52 * z) % (H + 90) - 45
                d.line((x, y, x - 2 * z, y + 46 * z), fill=int(105 * z), width=1 if z < 1 else 2)
            else:
                y = (y + k * 2.3 * z) % (H + 20) - 10
                x = (x + 16 * np.sin(p + k * .022) - k * .35 * z) % W
                r = 3.1 * z
                d.ellipse((x - r, y - r, x + r, y + r), fill=int(230 * z))
        a = np.asarray(im).astype(np.float32)[..., None] / 255 * strength
        return f * (1 - a) + a * np.array([225, 222, 210], np.float32)


def flooded(f, k, line):
    """Everything below the line is still water: the room upside down in it, trembling"""
    top = int(line * H)
    n = H - top
    d = np.arange(n, dtype=np.float32)
    depth = d / n
    wave_ = (np.sin(d * .55 / (.25 + depth) - k * .1) + .6 * np.sin(d * .21 / (.3 + depth) + k * .063)) * (1 + 5 * depth)
    src = np.clip(top - d * .95 + wave_ * .7, 0, H - 1).astype(int)
    shift = (wave_ * 1.3).astype(int)
    out = f.copy()
    cols = (np.arange(W)[None] + shift[:, None]) % W
    mirror = f[src[:, None], cols]
    shine = (.72 - .25 * depth)[:, None, None]
    out[top:] = mirror * shine + f[top:] * (.2 + .06 * depth[:, None, None]) + 5
    edge = np.clip(1 - d / 5, 0, 1)[:, None, None] * 22
    out[top:] += edge
    return out


def ring(f, k, born, x, y):
    """A drop falls into the water"""
    age = (k - born) / FPS
    if not 0 <= age < 3:
        return f
    yy, xx = np.ogrid[0:H, 0:W]
    r = np.sqrt(((xx - x * W) / 1.0) ** 2 + ((yy - y * H) / .27) ** 2)
    a = sum(np.exp(-((r - age * 95 + g) / 5) ** 2) * s for g, s in ((0, 1), (17, .6), (33, .35))) * (1 - age / 3) ** 1.3
    return f + (a * 70)[..., None].astype(np.float32)


def words(f, text, a):
    if a <= 0:
        return f
    font = ImageFont.truetype("C:/Windows/Fonts/georgiai.ttf", 36)
    im = Image.new("L", (W, H))
    ImageDraw.Draw(im).text((W / 2, H * .9), text, font=font, fill=255, anchor="mm", stroke_width=0)
    m = np.asarray(im).astype(np.float32)[..., None] / 255 * a
    dark = np.asarray(im.resize((W // 8, H // 8)).resize((W, H), Image.BICUBIC)).astype(np.float32)[..., None] / 255 * a
    return f * (1 - np.clip(dark * 1.6, 0, .55)) * (1 - m) + 238 * m


def cutout():
    """Ryo alone, taken out of the kata picture: where it differs from the empty hall"""
    a, b = np.asarray(still("opening-3a")).astype(np.float32), np.asarray(still("warehouse")).astype(np.float32)
    h, w = a.shape[:2]
    d = np.abs(a - b).max(-1)
    d[:, :int(.44 * w)] = d[:, int(.655 * w):] = 0
    d[:int(.6 * h)] = d[int(.905 * h):] = 0
    m = Image.fromarray(((d > 26) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(27)).filter(ImageFilter.MinFilter(29)).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(1.2))
    im = still("opening-3a")
    im.putalpha(m)
    return im


def layer(im, x, y, w):
    q = np.asarray(im.resize((W, H), Image.BICUBIC, box=(x * im.width, y * im.height, (x + w) * im.width, (y + w) * im.height))).astype(np.float32)
    return q[..., :3], q[..., 3:] / 255


def fade(t, start, stop, soft=.8):
    return float(np.clip(min((t - start) / soft, (stop - t) / soft), 0, 1))


DROPS = {"water": [(2.2, .3, .86), (6.1, .67, .8), (9.4, .45, .93), (12.7, .2, .82), (14.9, .74, .9)], "snow": [(4.3, .42, .88), (10.8, .63, .83)]}


# what he sees in the light: from, until (seconds), picture, where the camera starts and ends (left, top, width), how much of its own colour
MEMORIES = [
    (.9, 2.0, "ending-desk", (.2, .1, .8), (.34, .24, .62), .1),            # the portrait on his desk
    (1.75, 2.85, "intro-letter", (.38, .14, .6), (.45, .25, .46), .1),      # a father, a mother, a child
    (2.6, 3.5, "intro-list", (.3, .1, .7), (.44, .26, .54), .1),            # the names
    (3.25, 4.35, "intro-seven", (.1, .0, .9), (.42, .14, .54), .1),         # the seven, under the lamp
    (4.1, 5.35, "ending-dock", (.0, .0, 1.0), (.24, .18, .74), .3),         # the seven, coming
    (5.1, 5.9, "super-eyes-brown", (.0, .0, 1.0), (.1, .08, .84), .8),
]
SOFT, THROW, END = .25, 5.65, 8


def memory(f, k):
    """Old film: black and white, out of focus towards the edges, glowing, and never quite still"""
    g = f @ np.array([.3, .59, .11], np.float32)
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
    small = im.resize((W // 4, H // 4), Image.BILINEAR)
    near = np.asarray(im.filter(ImageFilter.GaussianBlur(2.6))).astype(np.float32)
    far = np.asarray(small.filter(ImageFilter.GaussianBlur(3.2)).resize((W, H), Image.BICUBIC)).astype(np.float32)
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    m = np.clip((x ** 2 + y ** 2) * 1.15 - .12, 0, 1)
    g = near * (1 - m) + far * m + .22 * far                       # the glow round everything bright
    g = 262 * np.tanh((g / 215) ** 1.15)                            # whites bend instead of burning out
    r = np.random.default_rng(k // 2)
    g = (g * .92 + 14) * r.uniform(.93, 1.05) + r.normal(0, 11, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
    return np.repeat(np.clip(g, 0, 255)[..., None], 3, 2).astype(np.float32)


def light(first, n):
    c5, rain, ash = clip("c5/s1", 60), Drops("rain", 380, 6), Drops("snow", 170, 7)
    pics = {}
    for m in MEMORIES:
        pics[m[2]] = still(m[2])

    def film(p):
        i, m = int(p), p % 1
        a = c5[min(i, len(c5) - 1)].astype(np.float32)
        return a if m < .02 else a * (1 - m) + c5[min(i + 1, len(c5) - 1)] * m

    def look(name, a, b, e):
        im = pics[name]
        x, y, w = (p + (q - p) * e for p, q in zip(a, b))
        return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x * im.width, y * im.height, min(1, x + w) * im.width, min(1, y + w) * im.height))).astype(np.float32)

    for k in range(first, first + n):
        s = k / FPS
        f = brown(film(14 + s * 14), .95) if s < 1.6 else np.zeros((H, W, 3), np.float32)
        for a, b, name, p, q, c in MEMORIES:
            if not a <= s < b:
                continue
            g = look(name, p, q, (s - a) / (b - a))
            g = brown(g, c) if name == "super-eyes-brown" else memory(g, k)
            up = min(1, (s - a) / SOFT)
            # the new picture opens first where the old one is brightest: out of the light
            lum = f.max(-1, keepdims=True) / 255
            m = np.clip(up * 2 - 1 + lum * .9 * (up > 0) * min(1, up * 3), 0, 1) if up < 1 else 1.0
            f = f * (1 - m) + g * m
        if s < THROW:
            wet = float(np.clip((s - 3.25) / .25, 0, 1) * np.clip((5.3 - s) / .2, 0, 1))
            if wet:
                f = rain(f, k, .5 * wet)
            f = ash(f, k, .5 * (1 - wet)) if s > 1.1 else f
        else:
            t = (s - THROW) / (END - THROW)
            g = brown(film(33 + t * 27), .95)
            lum = np.clip((g[..., 2:] - 120) / 110, 0, 1)
            # the seven are still there, inside the blast, and fade in it
            seven = memory(look("ending-dock", (.3, .22, .66), (.42, .26, .5), t), k)
            g = g * (1 - lum * .75 * max(0, 1 - t * 1.25)) + seven * lum * .75 * max(0, 1 - t * 1.25)
            up = min(1, (s - THROW) / SOFT)
            e = np.clip((t - .8) / .2, 0, 1)
            f = (f * (1 - up) + g * up) * (1 - e) + np.array([236, 240, 238]) * e
        yield f


def shot(name, n):
    t = lambda k: k / FPS
    if name == "dock":                      # the taxi comes, as if through years of rain
        rain = Drops("rain", 420, 1)
        for k, f in enumerate(slow(clip("c1/s1"), n)):
            yield rain(brown(f), k, .55) * min(1, k / (4 * FPS)) ** 1.4
    elif name == "water":                   # one long glide along the empty, flooded hall
        for k, f in enumerate(drift(still("warehouse"), (.02, .13, .62), (.36, .13, .62), n)):
            f = flooded(brown(f), k, .74)
            for at, x, y in DROPS["water"]:
                f = ring(f, k, at * FPS, x, y)
            yield f
    elif name == "kata":                    # he moves; it rains inside
        rain = Drops("rain", 300, 2)
        a, b = clip("c4/s1"), clip("c4b/s1")
        n1, mix = int(n * .5), 30
        first, second = slow(a, n1 + mix), slow(b, n - n1)
        for k in range(n):
            if k < n1:
                f = next(first)
            elif k < n1 + mix:
                m = (k - n1) / mix
                f = next(first) * (1 - m) + next(second) * m
            else:
                f = next(second)
            yield rain(brown(f), k, .5 * np.clip((k - 40) / 120, 0, 1))
    elif name == "nape":                    # seen from behind, as all his travellers are; the light brings the colour
        rain = Drops("rain", 380, 3)
        for k, f in enumerate(slow(clip("c3/s2"), n)):
            c = float(np.clip((k / n - .3) / .55, 0, 1)) ** 1.2
            yield rain(brown(f, c), k, .5)
    elif name.startswith("light"):          # the throw, and all his life inside it (Marco's idea)
        yield from light(round((AT[name] - AT["light"]) * FPS), n)
    elif name == "her":
        for k, f in enumerate(slow(clip("c7/s2"), n)):
            e = 1 - np.clip(k / 40, 0, 1)
            yield words(brown(f, .8) * (1 - e) + np.array([236, 240, 238]) * e, "Bah, que luz é essa nas tuas mãos?", fade(t(k), 6, 11))
    elif name == "him":                     # the camera passes over his face like a hand
        snow = Drops("snow", 60, 4)
        for k, f in enumerate(drift(still("opening-9-end-still"), (.02, .3, .5), (.24, .12, .52), n)):
            yield words(snow(brown(f, .72), k, .6 * np.clip((k - 150) / 120, 0, 1)), "Não é da sua conta.", fade(t(k), 8.5, 12.5))
    elif name == "snow":                    # the room again, its floor a lake, and snow falls under the roof
        snow = Drops("snow", 330, 5)
        him, a, b = cutout(), (.27, .43, .5), (.0, .0, 1.0)
        for k, f in enumerate(drift(still("warehouse"), a, b, n)):
            e = k / (n - 1)
            e = e * .75 + .25 * e * e * (3 - 2 * e)
            x, y, w = (p + (q - p) * e for p, q in zip(a, b))
            c = .72 * (1 - k / n) ** .8
            f = flooded(brown(f, c), k, (.79 - y) / w)
            for at, rx, ry in DROPS["snow"]:
                f = ring(f, k, at * FPS, rx, ry)
            body, m = layer(him, x, y, w)
            body = brown(body, c)
            feet = int((.9 - y) / w * H)
            rows = np.arange(feet, H)
            src = np.clip(2 * feet - rows - 4, 0, H - 1)
            cols = (np.arange(W)[None] + (2.2 * np.sin(rows * .5 - k * .1)).astype(int)[:, None]) % W
            rm = m[src[:, None], cols] * .6
            f[feet:] = f[feet:] * (1 - rm) + body[src[:, None], cols] * .75 * rm
            f = f * (1 - m) + body * m
            yield snow(f, k + 400, .85) * min(1, (n - 1 - k) / (4.5 * FPS)) ** 1.3


def draw(job):
    name, secs = job
    n = secs * FPS
    path = OUT / f"tarkovsky-{name}.mp4"
    grain = [np.random.default_rng(i).normal(0, 3.2, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) for i in range(5)]
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
    dark = np.clip(1.06 - .3 * (xx ** 2 + yy ** 2) ** 1.1, 0, 1)[..., None].astype(np.float32)
    with av.open(str(path), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "23", "preset": "fast", "bf": "0", "threads": "2"})
        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
        k = -1
        for k, f in enumerate(shot(name, n)):
            f = np.clip(f * dark + grain[(k // 2) % 5], 0, 255).astype(np.uint8)
            p = av.VideoFrame.from_ndarray(np.ascontiguousarray(f), format="rgb24")
            p.pts, p.time_base = k, Fraction(1, FPS)
            c.mux(v.encode(p))
        c.mux(v.encode())
    assert k + 1 == n, (name, k + 1, n)
    return path


# ---------------------------------------------------------------- sound
rng = np.random.default_rng(1979)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def band(x, low, high):
    s, f = np.fft.rfft(x), np.fft.rfftfreq(x.shape[-1], 1 / RATE)
    return np.fft.irfft(s / (1 + (f / high) ** 4) * (f / low) ** 2 / (1 + (f / low) ** 2), x.shape[-1])


def curve(points, n):
    return np.interp(np.arange(n) / RATE, *zip(*points))


def pipe(m, secs, stops):
    """An organ pipe: steady, a little breath at the start, slow to speak"""
    n = int((secs + .25) * RATE)
    t = np.arange(n) / RATE
    s = sum(g * np.sin(2 * np.pi * hz(m) * r * (1 + d) * t + p) for r, g, d, p in stops)
    e = np.clip(t / .11, 0, 1) * np.clip((n / RATE - t) / .25, 0, 1)
    return (s + band(rng.normal(0, 1, n), 400, 1600) * .05 * np.exp(-t * 9)) * e


FLUTE = [(1, 1, 0, 0), (2, .22, .0006, 1), (3, .08, 0, 2)]
SOLO = [(1, 1, 0, 0), (2, .45, .0008, 1), (3, .4, -.0005, 2), (4, .16, 0, 1), (5, .14, 0, 3)]
FOOT = [(1, 1, 0, 0), (.5, .7, 0, 1), (2, .2, 0, 2)]


def drop(m, secs=.5):
    t = np.arange(int(secs * RATE)) / RATE
    f = hz(m) * (1 + .55 * np.clip(t / .05, 0, 1))
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 17) * np.clip(t / .003, 0, 1)


def hall(x, secs, wet, low=120, high=3000):
    n = int(secs * RATE)
    size = 2 ** int(np.ceil(np.log2(x.shape[1] + n)))
    out = []
    for c in x:
        r = band(rng.normal(0, 1, n), low, high) * np.exp(-np.arange(n) / RATE * 6.9 / secs)
        r /= np.sqrt((r ** 2).sum())
        out.append(np.fft.irfft(np.fft.rfft(c, size) * np.fft.rfft(r, size), size)[:x.shape[1]])
    return x + wet * np.stack(out)


def sound():
    n = TOTAL * RATE
    air, wet, organ = np.zeros((2, n)), np.zeros((2, n)), np.zeros((2, n))
    noise = lambda: rng.normal(0, 1, n)

    def put(track, at, s, g=1.0, side=.5):
        i = int(at * RATE)
        s = s[:max(0, n - i)]
        track[0, i:i + len(s)] += g * (1 - side) * 1.4 * s
        track[1, i:i + len(s)] += g * side * 1.4 * s

    k = AT["kata"]
    out_rain = curve([(0, 0), (4, 1), (AT["water"] - .4, 1), (AT["water"] + .4, .16), (k, .16), (k + 6, .5), (AT["nape"] - .3, .5), (AT["nape"] + .3, 1), (AT["light"], .8), (AT["light"] + 1, .1), (AT["light"] + 3.1, .1), (AT["light"] + 3.4, 1), (AT["light"] + 5.2, 1), (AT["light"] + 5.6, 0), (TOTAL, 0)], n)
    for c in (0, 1):
        air[c] += band(noise(), 700, 7000) * out_rain * .055 + band(noise(), 90, 500) * out_rain * .05
    gust = curve([(i * 3.1, rng.uniform(.25, 1)) for i in range(int(TOTAL / 3.1) + 2)], n) * curve([(0, .4), (AT["light"], .5), (AT["her"], 1), (AT["snow"], .8), (TOTAL - 5, .7), (TOTAL, 0)], n)
    w = band(noise(), 160, 480) * gust * .16
    air += np.stack([w, np.roll(w, 900)])
    # drops, in the empty hall and far away afterwards
    for name, list_ in DROPS.items():
        for at, x, _ in list_:
            put(wet, AT[name] + at, drop(rng.uniform(76, 82)), .6, x)
    for at in np.arange(AT["water"] + 1, AT["nape"], 1.9) + rng.uniform(-.6, .6, len(np.arange(AT["water"] + 1, AT["nape"], 1.9))):
        put(wet, at, drop(rng.uniform(80, 90), .3), rng.uniform(.08, .24), rng.uniform(.1, .9))
    # a train, somewhere, that is never seen
    for at, g in ((AT["dock"] + 6, .5), (AT["nape"] + 2, .8)):
        for j in range(9):
            for beat in (0, .17):
                put(wet, at + j * .92 + beat, band(rng.normal(0, 1, int(.3 * RATE)), 50, 260) * np.exp(-np.arange(int(.3 * RATE)) / RATE * 20), g * np.sin(np.pi * (j + 1) / 10) * .9, .2 + j * .07)
    # his breath, his feet in the water
    for at in np.arange(k + 2, AT["nape"] - 2, 4.4):
        for off, lo, hi, long in ((0, 420, 2200, 1.5), (1.9, 260, 1200, 1.8)):
            m = int(long * RATE)
            put(air, at + off, band(rng.normal(0, 1, m), lo, hi) * np.sin(np.pi * np.linspace(0, 1, m)) ** 1.7, .1)
    # the light: not a blast but a tone, like a wet finger on glass
    a = AT["nape"] + 4
    long = AT["her"] + 3 - a
    m = int(long * RATE)
    t = np.arange(m) / RATE
    glass = sum(np.sin(2 * np.pi * hz(p) * t + 1.5 * np.sin(2 * np.pi * (.13 + .03 * j) * t)) * (.6 + .4 * np.sin(2 * np.pi * (.21 + .05 * j) * t + j)) / (1 + .5 * j) for j, p in enumerate((62, 69, 74, 81, 88)))
    put(wet, a, glass * np.interp(t, (0, long * .75, long - 4, long), (0, 1, 1, 0)) ** 1.5, .13)
    # the organ: a chorale of our own, D minor: in full over the memories, then quietly from his answer to the end
    q = .95
    tune = [(0, 69, 1), (1, 74, 2), (3, 72, 1), (4, 70, 1), (5, 69, 1), (6, 67, 1), (7, 69, 3), (10, 65, 1), (11, 67, 1), (12, 69, 1), (13, 70, 2), (15, 69, 1), (16, 67, 1), (17, 65, 1), (18, 64, 2), (20, 69, 1),
            (21, 74, 2), (23, 76, 1), (24, 77, 2), (26, 76, 1), (27, 74, 1), (28, 73, 1), (29, 74, 5)]
    chords = [(1, 38, (57, 62, 65), 2), (3, 41, (57, 60, 65), 1), (4, 43, (55, 58, 62), 2), (6, 40, (55, 58, 61), 1), (7, 41, (53, 57, 62), 2), (9, 38, (53, 57, 62), 1), (10, 46, (53, 58, 62), 2), (12, 45, (52, 57, 61), 1),
              (13, 43, (55, 58, 62), 2), (15, 41, (53, 57, 62), 1), (16, 40, (55, 58, 61), 1), (17, 38, (53, 57, 62), 1), (18, 45, (52, 57, 61), 3), (21, 46, (53, 58, 62), 2), (23, 45, (52, 57, 61), 1), (24, 38, (53, 57, 62), 2),
              (26, 43, (55, 58, 62), 1), (27, 45, (53, 57, 62), 1), (28, 45, (52, 55, 61), 1), (29, 38, (54, 57, 62), 5)]
    start = AT["snow"] + 20 - 34 * q
    # first in full voice, over the memories
    q2 = .55                    # only its last phrase: the final chord (beat 29) falls on the throw
    big = AT["light"] + THROW - 29 * q2
    grow = lambda at: .3 + .95 * (at / 34) ** 1.25
    for at, m_, d in tune[13:]:
        put(organ, big + at * q2, pipe(m_, d * q2 * .98, SOLO) + .55 * pipe(m_ + 12, d * q2 * .98, FLUTE) * (at > 9) + .4 * pipe(m_ + 19, d * q2 * .98, FLUTE) * (at > 20), .2 * grow(at), .55)
    for at, low, mid, d in chords[13:]:
        put(organ, big + at * q2, pipe(low, d * q2, FOOT) + .5 * pipe(low - 12, d * q2, FOOT) * (at > 9), .26 * grow(at))
        for j, m_ in enumerate(mid):
            put(organ, big + at * q2, pipe(m_, d * q2, SOLO), .075 * grow(at), .3 + .14 * j)
        for s in range(d * 4):                       # and quicker figures above, as the memories crowd in
            if at > 9:
                put(organ, big + (at + s / 4) * q2, pipe(mid[(0, 1, 2, 1)[s % 4]] + 12, q2 * .25, FLUTE), .085 * grow(at), .7)
    for at, m_, d in tune:
        put(organ, start + at * q, pipe(m_, d * q * .97, SOLO), .17, .56)
    for at, low, mid, d in chords:
        put(organ, start + at * q, pipe(low, d * q, FOOT), .2)
        for s in range(d * 2):                       # the inner voices keep walking in small steps
            for j, m_ in enumerate(mid):
                if (s + j) % 3 != 2 or d == 5:
                    put(organ, start + (at + s / 2) * q, pipe(m_, q * .5, FLUTE), .07, .3 + .14 * j)
    organ *= curve([(0, 1), (AT["her"], 1), (AT["her"] + 1.2, 0), (start - .1, 0), (start, .6), (AT["snow"], .85), (AT["snow"] + 8, 1), (TOTAL - 2.5, 1), (TOTAL, .0)], n)
    x = air + hall(wet, 4.5, .9) + hall(organ, 4.0, .5) * .8
    x *= curve([(0, 1), (TOTAL - 1.5, 1), (TOTAL, 0)], n)
    return np.tanh(x / np.abs(x).max() * .95).astype(np.float32)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = sound()
    with wave.open(str(OUT / "tarkovsky.wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((s.T * 32767).astype("<i2").tobytes())
    print("sound", s.shape[1] / RATE, AT, [round(100 * float(np.sqrt((s[:, i:i + 4 * RATE] ** 2).mean())), 1) for i in range(0, s.shape[1], 4 * RATE)])
    if "--sound" in sys.argv:
        return
    with ProcessPoolExecutor(8) as pool:
        only = [a[7:] for a in sys.argv if a.startswith("--only=")]       # --only=light: the other shots are taken as they were drawn before
        list(pool.map(draw, [p for p in PLAN if not only or p[0].startswith(only[0])]))
    parts = [OUT / f"tarkovsky-{name}.mp4" for name, _ in PLAN]
    with av.open(str(OUT / "tarkovsky.mp4"), "w", options={"movflags": "faststart"}) as c:
        out, base = None, 0
        a = None
        for path in parts:
            with av.open(str(path)) as i:
                v = i.streams.video[0]
                if out is None:
                    out = c.add_stream_from_template(v)
                    a = c.add_stream("aac", rate=RATE, layout="stereo")
                    a.bit_rate = 224000
                tick = Fraction(1, FPS) / v.time_base
                k = 0
                for p in i.demux(v):
                    if p.dts is None:
                        continue
                    p.pts, p.dts = int(p.pts + base * tick), int(p.dts + base * tick)
                    p.stream = out
                    c.mux(p)
                    k += 1
                base += k
        for i in range(0, s.shape[1], 1024):
            p = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[:, i:i + 1024]), format="fltp", layout="stereo")
            p.sample_rate, p.pts, p.time_base = RATE, i, Fraction(1, RATE)
            c.mux(a.encode(p))
        c.mux(a.encode())
    print("frames", base, "of", TOTAL * FPS, f"{(OUT / 'tarkovsky.mp4').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
