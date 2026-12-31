"""The recorded fight of Bootleg Dalva and Ryo in the manner of Andrei Tarkovsky, 1920 x 816, 50 seconds (Marco, 2026-12-31). Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/fight-tarkovsky.py sheet <jpg> | clean <jpg> <frame>... | mix (sound only) | (nothing: the whole film)
Rain, brown until the light brings colour, long dissolves, water: those of ryo-tarkovsky.py. The wide picture leaves out the life bars; the game's words
are covered with the alley's own artwork, placed by the saved camera. The blows are heard where the saved lives drop.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
T = import_module("ryo-tarkovsky")
W, H, FPS, RATE = 1920, 816, 24, 48000
T.W, T.H = W, H
ROOT = Path(__file__).resolve().parents[2]
FIGHT = ROOT / "studio/outputs/pulp-fight/recorded-3/original/bootleg-ryo-2.mp4"
OUT = ROOT / "studio/outputs/pulp-fight/recorded-3/tarkovsky"
TRACK = json.loads(FIGHT.with_suffix(".json").read_text())
ROWS, TOP = np.array(TRACK["rows"]), 232
row = lambda n: ROWS[min(max(int(n) - TRACK["start"], 0), len(ROWS) - 1)]


# ---------------------------------------------------------------- the fight without the game's words
def frames(first, last):
    """The recording's pictures first..last-1, without the life bars"""
    with av.open(str(FIGHT)) as c:
        v = c.streams.video[0]
        v.thread_type = "AUTO"
        c.seek(int(max(0, first / 60 - .1) / v.time_base), stream=v)
        for f in c.decode(v):
            n = round(float(f.pts * v.time_base) * 60)
            if n >= last:
                return
            if n >= first:
                yield n, f.to_ndarray(format="rgb24")[TOP:TOP + H]


class Alley:
    """The empty alley as the game's camera sees it"""

    def __init__(self):
        self.art = np.asarray(import_module("bootleg-build").picture("stage-alley").convert("RGB").resize((2400, 2400), Image.LANCZOS)).astype(np.int16)
        self.y = None

    def cut(self, x, y):
        return self.art[y:y + H, x:x + W]

    def miss(self, f, x, y):
        if not (0 <= x <= 2400 - W and 0 <= y <= 2400 - H):
            return 1e9
        return float(np.median(np.abs(f[8::24, 8::24].astype(np.int16) - self.cut(x, y)[8::24, 8::24]).sum(-1)))

    def __call__(self, n, f):
        x = int(np.clip(round((row(n)[8] * 3 + 160) * 1.5), 0, 480))
        ys = range(self.y - 24, self.y + 25, 2) if self.y is not None else range(600, 1500, 3)
        y = min(ys, key=lambda y: self.miss(f, x, y))
        best = min(((self.miss(f, a, b), a, b) for a in range(x - 4, x + 5) for b in range(y - 3, y + 4)))
        self.y = best[2] if best[0] < 60 else None
        return self.cut(best[1], best[2]), best


HITS = ((52, 50, 392, 306), (1540, 50, 1920, 306))  # sides divide by 4
LINES = ((0, 334, 432, 426), (1500, 334, 1920, 426))


def spread(m, n):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(n))) > 127


def melt(a, m):
    """What is under the mask flows in from around it"""
    h, w = m.shape
    k = 1 - m.astype(np.float32)
    out, seen = np.zeros(a.shape, np.float32), np.zeros((h, w), np.float32)
    for s in (4, 8, 16, 32, 64):
        size = (max(1, w // s), max(1, h // s))
        small = lambda x: np.asarray(Image.fromarray(x).resize(size, Image.BOX).resize((w, h), Image.BICUBIC))
        d = np.clip(small(k), 0, 1)
        c = np.stack([small(a[..., i].astype(np.float32) * k) for i in range(3)], -1) / np.maximum(d, .05)[..., None]
        take = np.clip(d * 5 - .3, 0, 1) * (1 - seen)
        out += np.clip(c, 0, 255) * take[..., None]
        seen += take
    out /= np.maximum(seen, .01)[..., None]
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[..., None] / 255
    soft = np.maximum(soft, m[..., None])
    soft = soft * np.clip(seen * 4, 0, 1)[..., None]
    return a * (1 - soft) + out * soft


# box, and the pictures of the recording in which words lie there over somebody
OVER = (((92, 64, 312, 300), ((750, 906), (1625, 1755))), ((1600, 64, 1880, 300), ((1030, 1245), (1960, 2140))),
        (LINES[0], ((610, 785), (1625, 1765), (1890, 2140))), (LINES[1], ((375, 625), (680, 790), (1030, 1300), (1430, 1505), (1890, 2140))))


def shrink(m, n):
    return ~spread(~m, n)


def letters(out, n):
    """The words that lie over a fighter or over fire: found by their colours"""
    for (x0, y0, x1, y1), when in OVER:
        if not any(a <= n < b for a, b in when):
            continue
        a = out[y0:y1, x0:x1].astype(np.int16)
        lo, hi = a.min(-1), a.max(-1)
        m = (hi > 118) & (hi - lo < 16)
        if y0 > 300:
            m |= (a[..., 2] - a[..., 0] > 70) & (a[..., 1] > 130) | (a[..., 0] > 150) & (a[..., 1] > 125) & (a[..., 2] < 90)
            m |= (a[..., 0] > 110) & (a[..., 1] < 60) & (a[..., 2] < 70)  # DANGER
        elif x0 < 900:
            m[:80] |= (a[:80, :, 0] > 170) & (a[:80, :, 0] - a[:80, :, 2] > 30) & (a[:80, :, 1] > 130)
        m &= ~spread(shrink(m, 27), 31)  # strokes are thin: whatever is broad is cloth or fire
        m = spread(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))) > 127, 13)
        if m.mean() > .01:
            out[y0:y1, x0:x1] = melt(out[y0:y1, x0:x1], m)
    return out


def clean(f, plate, good, n):
    out = f.copy()
    if not good:
        return letters(out, n)
    for x0, y0, x1, y1 in HITS + LINES:
        a, p = f[y0:y1, x0:x1], plate[y0:y1, x0:x1]
        off = np.abs(a.astype(np.int16) - p).max(-1) > 42
        off = np.asarray(Image.fromarray((off * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127  # rain is thin
        h, w = off.shape
        small = off.reshape(h // 4, 4, w // 4, 4).mean((1, 3)) > .4
        seed = np.zeros_like(small)  # what reaches in from outside is a fighter or fire; what floats alone is a word
        seed[0], seed[-1] = small[0], small[-1]
        if x0 > 0 and y1 < 330:
            seed[:, 0] |= small[:, 0]
        if x1 < W and y1 < 330 or x0 > 0 and y0 > 330:
            seed[:, 0] |= small[:, 0]
        if x1 < W:
            seed[:, -1] |= small[:, -1]
        for _ in range(200):
            more = spread(seed, 3) & small
            if (more == seed).all():
                break
            seed = more
        body = spread(seed, 3).repeat(4, 0).repeat(4, 1)
        word = np.asarray(Image.fromarray(((off & ~body) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
        word = np.where(body, 0, word)[..., None]
        out[y0:y1, x0:x1] = a * (1 - word) + p * word
    return letters(out, n)


# ---------------------------------------------------------------- the film
# name: from and to in the recording (its pictures, 60 a second), seconds in the film, colour at the start and at the end
D = .8  # seconds two shots melt into each other
SHOTS = [("rain", 42, 158, 7.6, 0, 0), ("fire", 286, 345, 2.8, 0, 0), ("dance", 372, 590, 5.0, 0, 0), ("kicks", 640, 905, 5.6, 0, 0),
         ("eye", 1032, 1076, 2.0, 0, 0), ("flight", 1098, 1215, 8.2, 0, .85), ("rest", 1335, 1500, 4.0, .85, .8), ("hers", 1536, 1750, 5.0, .8, .6),
         ("last", 1890, 2131, 6.6, .6, .1), ("over", 2238, 2334, 4.6, .1, 0), ("work", 0, 0, 6.6, 0, .55)]
TOTAL = 50.0
_t, AT = 0, {}
for _s in SHOTS:
    AT[_s[0]] = _t
    _t += _s[3] - D
assert abs(_t + D - TOTAL) < .001, _t + D
# where time runs unevenly: (part of the shot, part of the recording)
PACE = {"flight": ((0, 0), (.12, .14), (.82, .58), (1, 1)), "last": ((0, 0), (.6, .78), (1, 1)), "eye": ((0, 0), (1, 1))}


def source(name, s):
    """Which picture of the recording is seen s seconds into a shot"""
    _, a, b, secs, _, _ = next(x for x in SHOTS if x[0] == name)
    return a + (b - 1 - a) * np.interp(s / secs, *zip(*PACE.get(name, ((0, 0), (1, 1)))))


def lens(name, n):
    """Middle and width of what a heavy camera on rails sees: it drifts towards the two of them, and never hurries"""
    _, a, b, secs, _, _ = next(x for x in SHOTS if x[0] == name)
    k = np.linspace(0, 1, n)
    e = k * .7 + .3 * k * k * (3 - 2 * k)
    two = np.array([(row(source(name, s))[0] + row(source(name, s))[4]) / 2 for s in np.linspace(0, secs, n)])
    line = np.polyval(np.polyfit(k, two, 1), k) * W
    w = {"rain": (1900, 1560), "eye": (1500, 1180), "flight": (1900, 1700), "over": (1860, 1690)}.get(name, (1880, 1720))
    w = w[0] + (w[1] - w[0]) * e
    if name == "eye":
        line = np.full(n, 640.)
    if name == "flight":
        line = 760 + 420 * e
    return np.clip(line, w / 2, W - w / 2), w


def fight(name):
    """The pictures of one shot, 24 a second, before light and colour"""
    _, a, b, secs, _, _ = next(x for x in SHOTS if x[0] == name)
    n = round(secs * FPS)
    alley, stream, kept = Alley(), frames(a, b), {}
    xs, ws = lens(name, n)

    def get(i):
        while i not in kept:
            j, f = next(stream)
            p, best = alley(j, f)
            kept[j] = clean(f, p, best[0] < 60, j).astype(np.uint8)
            for old in [q for q in kept if q < j - 8]:
                del kept[old]
        return kept[i].astype(np.float32)
    for k in range(n):
        p, q = source(name, k / FPS), source(name, min(secs, (k + 1) / FPS))
        if q - p < 1.6:  # slower than life: neighbours melt into each other
            i, m = int(p), p % 1
            f = get(i) if m < .03 or i + 1 > b - 1 else get(i) * (1 - m) + get(i + 1) * m
        else:  # the shutter stays open
            f = np.mean([get(i) for i in range(int(p), max(int(p) + 1, int(q)))], 0)
        w = ws[k]
        h = w * H / W
        y = (H - h) * {"eye": .5, "rain": .3, "flight": 0, "over": .25}.get(name, .72)
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC, box=(xs[k] - w / 2, y, xs[k] + w / 2, y + h))
        yield np.asarray(im).astype(np.float32)


def thought():
    """The balloon, in Russian of course"""
    k, w, h = 2, 800, 420
    im = Image.new("RGBA", (w * k, h * k))
    d = ImageDraw.Draw(im)
    puffs = [(430 + 290 * np.cos(t), 135 + 62 * np.sin(t), 60 + 8 * np.cos(3 * t)) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]
    for grow, fill in ((6, (14, 12, 9)), (0, (236, 230, 212))):
        for x, y, r in puffs + [(165, 270, 27), (105, 318, 18), (62, 352, 11)]:
            d.ellipse([v * k for v in (x - r - grow, y - r * .92 - grow, x + r + grow, y + r * .92 + grow)], fill=fill)
        d.ellipse([v * k for v in (150 - grow, 68 - grow, 710 + grow, 202 + grow)], fill=fill)
    d.text((430 * k, 135 * k), "плохой день на работе...", fill=(20, 17, 13), font=ImageFont.truetype("C:/Windows/Fonts/comicbd.ttf", 46 * k), anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


def work(secs):
    """She gets up. The camera rises from her hand in the water to her face"""
    n = round(secs * FPS)
    pic = import_module("bootleg-build").picture("continue").convert("RGB").resize((W, W), Image.LANCZOS)
    cloud = thought()
    tall = Image.new("RGB", (W, W + 260))
    tall.paste(pic, (0, 0))
    for k in range(n):
        e = np.clip((k / FPS - .5) / 2.8, 0, 1)
        e = e * e * (3 - 2 * e)
        y = 1200 + (215 - 1200) * e
        w = 1920 - 130 * e
        h = w * H / W
        f = np.asarray(tall.resize((W, H), Image.BICUBIC, box=(20 * e, y, 20 * e + w, y + h))).astype(np.float32)
        line = (1690 - y) / h
        if line < .97:
            f = T.flooded(f, k, line)
            for at, x, yy in ((.7, .27, .86), (1.7, .6, .9)):
                f = T.ring(f, k, at * FPS, x, yy)
        s = k / FPS - 3.3
        if s > 0:
            z = float(np.interp(s, (0, .5), (.9, 1)))
            a = float(np.clip(s / .45, 0, 1))
            c = cloud.resize((round(cloud.width * z), round(cloud.height * z)), Image.BICUBIC)
            q = np.asarray(c).astype(np.float32)
            x, y = 985, 60 + round(420 * (1 - z))
            m = q[..., 3:] / 255 * a
            f[y:y + q.shape[0], x:x + q.shape[1]] = f[y:y + q.shape[0], x:x + q.shape[1]] * (1 - m) + q[..., :3] * m
        yield f


def film_brown(f, c):
    """Brown until the light brings colour; what burns glows, and does not cut"""
    g = f @ np.array([.35, .45, .2], np.float32)
    g = 258 * np.tanh((g / 232) ** 1.12)
    mono = np.stack([g * 1.0, g * .85, g * .63], -1)
    if c > 0:
        grey = f.mean(-1, keepdims=True)
        own = (f * .62 + grey * .38) * np.array([.98, .96, .84], np.float32) * .92
        mono = mono * (1 - c) + own * c
    im = Image.fromarray(np.clip(mono, 0, 255).astype(np.uint8))
    glow = im.resize((W // 8, H // 8), Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
    glow = np.asarray(glow).astype(np.float32)
    return mono * .86 + np.clip(glow - 70, 0, 255) * .38 + 6


def mist(k, x):
    """Two veils of mist over the wet street, going different ways"""
    return x[0][:, (np.arange(W) + int(k * 1.7)) % x[0].shape[1]] * .5 + x[1][:, (np.arange(W) - int(k * 1.1)) % x[1].shape[1]] * .5


def veils():
    r, out = np.random.default_rng(32), []
    for _ in range(2):
        a = np.zeros((H, 2560), np.float32)
        for s, g in ((10, 1), (20, .5), (40, .25)):
            q = r.random((s // 2 + 1, s)).astype(np.float32)
            q = np.concatenate([q, q[:, :1]], 1)
            a += np.asarray(Image.fromarray(q).resize((2560, H), Image.BICUBIC)) * g
        a = np.clip((a - a.mean()) / a.std() * .3 + .4, 0, 1)
        out.append(a * np.interp(np.arange(H) / H, (0, .45, .85, 1), (.1, .3, 1, .8))[:, None].astype(np.float32))
    return out


def shot(name):
    _, _, _, secs, c0, c1 = next(x for x in SHOTS if x[0] == name)
    n, base = round(secs * FPS), round(AT[name] * FPS)
    rain, fog = T.Drops("rain", 260, 11), veils()
    grain = [np.random.default_rng(i).normal(0, 4.2, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32) for i in range(6)]
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
    dark = np.clip(1.05 - .34 * (xx ** 2 * .9 + yy ** 2 * .7) ** 1.2, 0, 1)[..., None].astype(np.float32)
    for k, f in enumerate(work(secs) if name == "work" else fight(name)):
        g = base + k
        e = k / (n - 1)
        c = c0 + (c1 - c0) * float(np.clip((e - .25) / .5, 0, 1))
        f = film_brown(f, c)
        if name != "work":
            m = mist(g, fog)[..., None] * (.3 if name in ("rain", "over") else .2)
            f = f * (1 - m) + np.array([176, 160, 130], np.float32) * m
            f = rain(f, g, .5)
        f = f * dark
        if name == "work":
            f = T.words(f, "bad day at work...", T.fade(k / FPS, 3.9, secs, .5))
        yield f + grain[(g // 2) % 6]


def draw(name):
    """Each shot alone, to raw pieces that are melted together afterwards"""
    path = OUT / f"part-{name}.mp4"
    with av.open(str(path), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "12", "preset": "ultrafast", "threads": "2"})
        v.width, v.height, v.pix_fmt = W, H, "yuv444p"
        for k, f in enumerate(shot(name)):
            p = av.VideoFrame.from_ndarray(np.clip(f, 0, 255).astype(np.uint8), format="rgb24")
            p.pts = k
            c.mux(v.encode(p))
        c.mux(v.encode())
    return name


# ---------------------------------------------------------------- sound
def sound():
    n = round(TOTAL * RATE)
    rng = T.rng
    air, wet, organ, far = (np.zeros((2, n)) for _ in range(4))

    def put(track, at, s, g=1.0, side=.5):
        i = max(0, int(at * RATE))
        s = s[:max(0, n - i)]
        track[0, i:i + len(s)] += g * (1 - side) * 1.4 * s
        track[1, i:i + len(s)] += g * side * 1.4 * s
    noise = lambda m: rng.normal(0, 1, m)
    work_ = AT["work"]
    pour = T.curve([(0, 0), (3, 1), (AT["flight"] + .5, 1), (AT["flight"] + 2, .35), (AT["rest"], .9), (AT["last"] + 5, 1), (work_, .9), (work_ + 1, .14), (TOTAL, .1)], n)
    for c in (0, 1):
        air[c] += T.band(noise(n), 700, 7000) * pour * .05 + T.band(noise(n), 90, 500) * pour * .045
    gust = T.curve([(i * 2.9, rng.uniform(.2, 1)) for i in range(20)], n)
    w = T.band(noise(n), 160, 460) * gust * .1
    air += np.stack([w, np.roll(w, 900)])
    # every blow falls where a life drops in the saved data
    hits = []
    for name, a, b, secs, _, _ in SHOTS[:-1]:
        s = np.arange(0, secs, 1 / 240)
        at = np.array([source(name, x) for x in s])
        for i in range(a + 1, b):
            lost = max(row(i - 1)[3] - row(i)[3], row(i - 1)[7] - row(i)[7])
            if lost > 0:
                when = AT[name] + float(np.interp(i, at, s))
                if hits and when - hits[-1][0] < .13:
                    hits[-1][1] += lost
                else:
                    hits.append([when, lost, row(i)[0 if row(i - 1)[3] > row(i)[3] else 4]])
    for at, lost, x in hits:
        g = min(1, .35 + lost / 150)
        m = int(.7 * RATE)
        t = np.arange(m) / RATE
        thud = np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-t * 26)) / RATE) * np.exp(-t * 9) + T.band(noise(m), 120, 900) * np.exp(-t * 34) * .8
        put(wet, at, thud, .95 * g, float(np.clip(x, .15, .85)))
    for at in (1.1, 2.9, 4.2, 6.3, AT["flight"] + 2.6, AT["flight"] + 4.7, AT["over"] + 1.8, work_ + .7, work_ + 1.7, work_ + 3.1, work_ + 5.6):
        put(wet, at, T.drop(rng.uniform(77, 86)), .5, rng.uniform(.2, .8))
    # the bar's band, somewhere behind the wall
    with av.open(str(ROOT.parent / "pulp-fight/game/sound/jazz-drums.mp3")) as c:
        r = av.AudioResampler("flt", "mono", RATE)
        song = np.concatenate([q.to_ndarray()[0] for f in c.decode(audio=0) for q in r.resample(f)])[:n * 2]
    song = T.band(song[:n], 90, 620)
    song /= np.sqrt((song ** 2).mean())
    far += song * T.curve([(0, 0), (4, 1), (AT["flight"], 1), (AT["flight"] + 1.5, 0), (AT["last"], 0), (AT["last"] + 3, .8), (work_, 1), (TOTAL - 2, 1), (TOTAL, 0)], n) * .035
    # a slow chorale in D minor, written for the first film: it comes with the colour and goes with it
    q, start = .92, AT["flight"] + .6
    tune = [(0, 69, 1), (1, 74, 2), (3, 72, 1), (4, 70, 1), (5, 69, 1), (6, 67, 1), (7, 69, 3), (10, 65, 1), (11, 67, 1), (12, 69, 1), (13, 70, 2), (15, 69, 1), (16, 67, 1), (17, 65, 1), (18, 64, 2), (20, 62, 5)]
    chords = [(1, 38, (57, 62, 65), 2), (3, 41, (57, 60, 65), 1), (4, 43, (55, 58, 62), 2), (6, 40, (55, 58, 61), 1), (7, 41, (53, 57, 62), 2), (9, 38, (53, 57, 62), 1), (10, 46, (53, 58, 62), 2),
              (12, 45, (52, 57, 61), 1), (13, 43, (55, 58, 62), 2), (15, 41, (53, 57, 62), 1), (16, 40, (55, 58, 61), 1), (17, 38, (53, 57, 62), 1), (18, 45, (52, 57, 61), 2), (20, 38, (54, 57, 62), 5)]
    for at, m, d in tune:
        put(organ, start + at * q, T.pipe(m, d * q * .97, T.SOLO), .17, .56)
    for at, low, mid, d in chords:
        put(organ, start + at * q, T.pipe(low, d * q, T.FOOT), .2)
        for s in range(d * 2):
            for j, m in enumerate(mid):
                if (s + j) % 3 != 2 or d == 5:
                    put(organ, start + (at + s / 2) * q, T.pipe(m, q * .5, T.FLUTE), .07, .3 + .14 * j)
    x = air + T.hall(wet, 3.6, .8) + T.hall(organ, 4.0, .5) * .62 + T.hall(far, 1.6, .7, 90, 900)
    x *= T.curve([(0, 1), (TOTAL - 1.2, 1), (TOTAL, 0)], n)
    x = np.tanh(x / np.quantile(np.abs(x), .9995) * .9).astype(np.float32)
    print("blows", len(hits), "loudness per 5 s", [round(20 * np.log10(np.sqrt((x[:, i:i + 5 * RATE] ** 2).mean()))) for i in range(0, n, 5 * RATE)])
    return x


def join():
    s = sound()
    with av.open(str(OUT / "film.mp4"), "w", options={"movflags": "faststart"}) as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "19", "preset": "medium", "maxrate": "6000k", "bufsize": "12000k"})
        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
        a = c.add_stream("aac", rate=RATE, layout="stereo")
        a.bit_rate = 224000
        end, tail, total, k = round(D * FPS), [], round(TOTAL * FPS), 0

        def put(f):
            nonlocal k
            light = min(1, k / (2.2 * FPS)) ** 1.3 * min(1, (total - 1 - k) / (.9 * FPS))
            p = av.VideoFrame.from_ndarray(np.clip(f * light, 0, 255).astype(np.uint8), format="rgb24")
            p.pts, k = k, k + 1
            c.mux(v.encode(p))
        for i, x in enumerate(SHOTS):
            start, stop = round(AT[x[0]] * FPS), total if i == len(SHOTS) - 1 else round(AT[SHOTS[i + 1][0]] * FPS)
            mine, new = [], 0
            with av.open(str(OUT / f"part-{x[0]}.mp4")) as p:
                for f in p.decode(video=0):
                    g = f.to_ndarray(format="rgb24")
                    if new < len(tail):
                        m = (new + 1) / (len(tail) + 1)
                        m = m * m * (3 - 2 * m)
                        g = tail[new] * (1 - m) + g.astype(np.float32) * m
                    if start + new < stop:
                        put(g)
                    else:
                        mine.append(g.astype(np.float32))
                    new += 1
            tail = mine[:end]
        c.mux(v.encode())
        for i in range(0, s.shape[1], 1024):
            p = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[:, i:i + 1024]), format="fltp", layout="stereo")
            p.sample_rate, p.pts = RATE, i
            c.mux(a.encode(p))
        c.mux(a.encode())
    import_module("made").note(OUT / "film.mp4", workflow="montage of a recorded fight")
    print("pictures", k, "of", total, f"{(OUT / 'film.mp4').stat().st_size / 1e6:.1f} MB")


def main():
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:2] == ["sheet"]:
        from itertools import islice
        for path in [sys.argv[2]]:
            with ProcessPoolExecutor(4) as pool:
                pics = list(pool.map(still, [(n, p) for n, _, _, _, _, _ in SHOTS for p in (.15, .85)]))
            s = Image.new("RGB", (4 * 640, 6 * 274))
            for i, p in enumerate(pics):
                s.paste(p, (i % 4 * 640, i // 4 * 274))
            s.save(path, quality=90)
        return
    if sys.argv[1:2] != ["mix"]:
        names = [a for a in sys.argv[1:]] or [x[0] for x in sorted(SHOTS, key=lambda x: -x[3])]
        with ProcessPoolExecutor(4) as pool:
            print("drawn", list(pool.map(draw, names)))
    join()


def still(job):
    name, part = job
    n = round(next(x[3] for x in SHOTS if x[0] == name) * FPS)
    for k, f in enumerate(shot(name)):
        if k >= int(part * n):
            return Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((636, 270))


if __name__ == "__main__":
    if sys.argv[1:2] != ["clean"]:
        main()
        sys.exit()
    alley, pics = Alley(), []
    for n in map(int, sys.argv[3:]):
        for _, f in frames(n, n + 1):
            p, best = alley(n, f)
            print(n, best)
            pics.append(np.hstack([f, clean(f, p, best[0] < 60, n)]))
    s = Image.fromarray(np.vstack(pics))
    s.resize((s.width // 3, s.height // 3)).save(sys.argv[2])
