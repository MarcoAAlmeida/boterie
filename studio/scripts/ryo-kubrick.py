"""The opening of issue 2 cut again in the manner of Stanley Kubrick, with a sound track made here from nothing (Marco's challenge, 2026-12-29). No GPU, no voices, no recorded sound.

Usage: python -X utf8 studio/scripts/ryo-kubrick.py [--sound]      -> outputs/last-fare/ryo-film/film/kubrick.mp4 and kubrick.wav; --sound: only the sound
Pictures: the takes of ryo-film.py and the approved stills. Music, all played by numpy: the medieval "Dies irae" on a dark synthesizer, drifting voice clusters, kettledrum, breath, and the opening
of "The Blue Danube" (Strauss, 1867); both tunes are in the public domain.
"""
import sys
import wave
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ryo = import_module("ryo-film")
W, H, FPS, RATE = 1344, 768, 24, 48000
TAKES, ART, OUT = ryo.OUT / "take", ryo.ART, ryo.OUT / "film"
MID = .517            # where the gate stands in the warehouse picture
FACE, BALL, HER = "face", "ball", "her"
QUICK = [(BALL, 1.1), (FACE, 1.0), (BALL, .8), (FACE, .7), (HER, .55), (BALL, .5), (FACE, .42), (HER, .33), (BALL, .29), (FACE, .25), (HER, .21), (BALL, .21), (FACE, .17), (HER, .17), (BALL, .125), (FACE, .125), (BALL, .084), (FACE, .084), (HER, .084)]
PLAN = [("black", 2), ("dock", 7.7), ("card1", 1.9), ("hall", 6), ("kata", 4.6), ("out", 5.1), ("glow", 5.1), ("gather", 3.4), ("quick", sum(round(s * FPS) for _, s in QUICK) / FPS), ("throw", 1.1),
        ("gate", 7.5), ("silence", 6.2), ("card2", 2.4), ("startle", 4), ("stare", 8), ("card3", 2.4), ("smile", 8.6), ("end", 1.6)]
AT, t = {}, 0
for name, secs in PLAN:
    AT[name] = t
    t += round(secs * FPS) / FPS
LONG = dict(PLAN)
TOTAL = t


# ---------------------------------------------------------------- pictures
def clip(name):
    with av.open(str(TAKES / f"{name}.mp4")) as c:
        return [f.to_ndarray(format="rgb24") for f in c.decode(video=0)]


def zoom(im, a, b, n, ease=False):
    """(centre x, centre y, width) from a to b. A steady zoom multiplies, as a lens does."""
    for k in range(n):
        e = k / max(1, n - 1)
        e = e * e * (3 - 2 * e) if ease else e
        w = a[2] * (b[2] / a[2]) ** e
        p = (a[2] - w) / (a[2] - b[2]) if a[2] != b[2] else e
        x, y = a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p
        x, y = min(1 - w / 2, max(w / 2, x)), min(1 - w / 2, max(w / 2, y))
        yield np.asarray(im.resize((W, H), Image.LANCZOS, box=((x - w / 2) * im.width, (y - w / 2) * im.height, (x + w / 2) * im.width, (y + w / 2) * im.height)))


def still(name):
    return Image.open(ART / f"{name}.png").convert("RGB")


def card(text, n):
    font = ImageFont.truetype("C:/Windows/Fonts/GOTHICB.TTF", 74 if len(text) < 16 else 54)
    im = Image.new("RGB", (W, H))
    ImageDraw.Draw(im).multiline_text((W / 2, H / 2), text, font=font, fill=(244, 240, 230), anchor="mm", align="center", spacing=22)
    return [np.asarray(im)] * n


def corridor(n):
    """Two walls of light rushing past, as the slit-scan machine of 1968 made them; the walls are strips of our own paintings"""
    w, h = W // 2, H // 2
    walls = []
    for name in ("opening-3b", "opening-2b", "warehouse", "opening-1a"):
        a = np.asarray(still(name).resize((1024, 512))).astype(np.float32) / 255
        walls.append(np.concatenate([a, a[:, ::-1]], 1))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = (x - w / 2 + .5) / (w / 2), (y - h / 2 + .5) / (w / 2)
    deep = 1 / (abs(x) + .012)
    v = np.clip((y * deep * .42 + .5) % 2, 0, 2)
    v = np.where(v > 1, 2 - v, v)
    for k in range(n):
        t = k / FPS
        u = deep * 95 + t * (900 + 260 * t)
        i = min(len(walls) - 1, int(t / n * FPS * len(walls)))
        a = walls[i][(v * 511).astype(int), (u + (x > 0) * 700).astype(int) % 2048]
        hue = 2 * np.pi * (t * .21 + deep * .012)
        tint = np.stack([.75 + .6 * np.cos(hue + p) for p in (2.2, .4, 5.8)], -1)
        a = a ** 1.6 * tint * 2.5 * np.clip(abs(x) * 5 + .25, 0, 1)[..., None]
        glow = np.exp(-abs(x) * 34)[..., None] * np.array([.8, .93, 1])
        yield np.asarray(Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC))


def eye(n, seed):
    """His eye with its colours turned over"""
    maps = np.random.default_rng(seed).permutation(3)
    for f in zoom(still("opening-5-face-end"), (.575, .3, .27), (.575, .3, .24), n):
        a = f.astype(np.float32)[..., maps] / 255
        a = np.abs(np.sin(a * np.pi * (1.4 + .5 * seed)))
        a = a * np.array([[1, .5, .2], [.2, 1, .7], [1, .25, .8], [.35, .6, 1]][seed % 4])
        yield (np.clip(a * 1.15, 0, 1) * 255).astype(np.uint8)


def stretched(f, n):
    return [f[min(len(f) - 1, int(k * len(f) / n))] for k in range(n)]


def pictures():
    n = {k: round(v * FPS) for k, v in LONG.items()}
    black = np.zeros((H, W, 3), np.uint8)
    yield from [black] * n["black"]
    yield from stretched(clip("c1/s1"), n["dock"])
    yield from card("TERÇA-FEIRA", n["card1"])
    yield from zoom(still("warehouse"), (MID, .5, .96), (MID, .6, .62), n["hall"])
    yield from clip("c4/s1")[:n["kata"]]
    yield from clip("c2/s1")[:n["out"]]
    yield from clip("c3/s2")[:n["glow"]]
    yield from clip("c4b/s1")[-n["gather"]:]
    c5, c5b, c7 = clip("c5/s1"), clip("c5b/s1"), still("opening-4a")
    at = {BALL: 6, FACE: 30, HER: 0}
    for who, secs in QUICK:
        k = round(secs * FPS)
        if who == HER:
            yield from zoom(c7, (.5, .27, .34 - .02 * at[HER]), (.5, .27, .32 - .02 * at[HER]), k)
            at[HER] += 1
        else:
            f, top = (c5, 88) if who == BALL else (c5b, 117)
            yield from (f[min(top, at[who] + i)] for i in range(k))
            at[who] = min(top - 4, at[who] + k)
    yield from c5[97:97 + n["throw"]]
    del c5, c5b
    light, blinks = corridor(n["gate"]), {40: 0, 78: 1, 110: 2, 136: 3, 158: 4}
    k = 0
    while k < n["gate"]:
        if k in blinks:
            for f in eye(9, blinks[k]):
                next(light, None)
                yield f
                k += 1
            continue
        yield next(light)
        k += 1
    f = clip("c7/s2")
    yield from f + list(zoom(Image.fromarray(f[-1]), (.5, .5, 1), (.5, .49, .985), n["silence"] - len(f)))
    yield from card("— BAH, QUE LUZ É ESSA\nNAS TUAS MÃOS?", n["card2"])
    yield from clip("c6/s1")[:n["startle"]]
    yield from zoom(still("opening-9-end-still"), (.5, .5, .98), (.462, .375, .25), n["stare"])
    yield from card("— NÃO É DA SUA CONTA.", n["card3"])
    yield from zoom(still("opening-4b-sly"), (.5, .26, .2), (.5, .5, 1), n["smile"], ease=True)
    yield from [black] * n["end"]


# ---------------------------------------------------------------- sound
rng = np.random.default_rng(1968)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def band(x, low, high):
    s, f = np.fft.rfft(x), np.fft.rfftfreq(x.shape[-1], 1 / RATE)
    return np.fft.irfft(s / (1 + (f / high) ** 4) * (f / low) ** 2 / (1 + (f / low) ** 2), x.shape[-1])


def ramp(n, up, down):
    e = np.ones(n)
    a, b = min(n, int(up * RATE)), min(n, int(down * RATE))
    e[:a] *= np.linspace(0, 1, a) ** 1.5
    e[n - b:] *= np.linspace(1, 0, b) ** 1.5
    return e


def brass(m, secs):
    """A dark, slightly detuned synthesizer: each note opens and closes like a mouth"""
    n = int(secs * RATE)
    t = np.arange(n) / RATE
    out = np.zeros((2, n))
    shine = 5 + 9 * np.exp(-((t - .22) / .35) ** 2)
    for side in (0, 1):
        for d in (-.07, .0, .06):
            for o, g in ((0, 1), (12, .35), (-12, .6)):
                f = hz(m + o + d * (1 if side else -1))
                ph = 2 * np.pi * f * t + rng.uniform(0, 6)
                for k in range(1, 15):
                    if f * k < 5000:
                        out[side] += g * np.sin(k * ph) / k * np.exp(-k / shine)
    return out * ramp(n, .09, .35) * .2


def cluster(secs, low, high, voices, vowel=900):
    """Many voices, each on a note of its own and none in tune"""
    n = int(secs * RATE)
    t = np.arange(n) / RATE
    out = np.zeros((2, n))
    for v in range(voices):
        drift = np.interp(t, np.linspace(0, secs, 9), rng.normal(0, .25, 9))
        ph = 2 * np.pi * np.cumsum(hz(rng.uniform(low, high) + drift + .12 * np.sin(2 * np.pi * rng.uniform(4.5, 6) * t))) / RATE
        a = np.interp(t, np.linspace(0, secs, 12), rng.uniform(.2, 1, 12))
        s = sum(np.sin(k * ph) / k ** .9 for k in range(1, 6)) * a
        p = rng.uniform(.15, .85)
        out += np.stack([s * (1 - p), s * p])
    return np.stack([band(c, 120, vowel * 2.4) for c in out]) / voices ** .6


def drum(m=36, hard=1.0):
    t = np.arange(int(2.6 * RATE)) / RATE
    f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * r * t + 2 * np.exp(-t * 26)) * np.exp(-t * d) for r, a, d in ((1, 1, 2.1), (1.5, .55, 3), (1.99, .35, 4), (2.44, .2, 6)))
    knock = band(rng.normal(0, 1, len(t)), 60, 700) * np.exp(-t * 45) * 2.2
    return np.stack([s + knock] * 2) * .5 * hard


def pluck(m, secs, bright=6, g=1.0):
    t = np.arange(int(secs * RATE)) / RATE
    s = sum(np.sin(2 * np.pi * hz(m) * k * t * (1 + .0002 * k * k)) / k ** 1.1 * np.exp(-t * (2.0 + 1.1 * k)) for k in range(1, bright))
    return np.stack([s, s]) * ramp(len(t), .004, .05) * g * .3


def strings(m, secs, g=1.0):
    n = int(secs * RATE)
    t = np.arange(n) / RATE
    out = np.zeros((2, n))
    for v in range(5):
        ph = 2 * np.pi * hz(m + rng.normal(0, .06)) * t + .05 * np.sin(2 * np.pi * rng.uniform(5, 6) * t) * 6 + rng.uniform(0, 6)
        s, p = sum(np.sin(k * ph) / k ** 1.25 for k in range(1, 9)), v / 4
        out += np.stack([s * (1 - p), s * p])
    return out * ramp(n, .05, .09) * g * .11


def breath(secs, inward):
    n = int(secs * RATE)
    s = band(rng.normal(0, 1, n), 380 if inward else 240, 2300 if inward else 1300)
    e = np.sin(np.pi * np.linspace(0, 1, n) ** (.8 if inward else .55)) ** 1.6
    return np.stack([s, np.roll(s, 40)]) * e


def riser(secs, voices=9):
    """A tone that climbs for ever"""
    n = int(secs * RATE)
    t = np.arange(n) / RATE
    out = np.zeros((2, n))
    for v in range(voices):
        m = 30 + (v * 12 + t / secs * 22) % 84
        loud = np.exp(-((m - 68) / 20) ** 2)
        s = np.sin(2 * np.pi * np.cumsum(hz(m)) / RATE) * loud
        s2 = np.sin(2 * np.pi * np.cumsum(hz(m + .35)) / RATE) * loud
        out += np.stack([s, s2])
    return out / voices


def hall(x, secs, wet):
    n = int(secs * RATE)
    size = 2 ** int(np.ceil(np.log2(x.shape[1] + n)))
    out = []
    for c in x:
        r = band(rng.normal(0, 1, n), 150, 3800) * np.exp(-np.arange(n) / RATE * 6.9 / secs)
        r /= np.sqrt((r ** 2).sum())
        out.append(np.fft.irfft(np.fft.rfft(c, size) * np.fft.rfft(r, size), size)[:x.shape[1]])
    return x + wet * np.stack(out)


def sound():
    n = int(TOTAL * RATE)
    big, dry = np.zeros((2, n)), np.zeros((2, n))      # big: played in a great hall; dry: close to the ear

    def put(track, at, s, g=1.0):
        i = int(at * RATE)
        s = s[:, :max(0, n - i)]
        track[:, i:i + s.shape[1]] += g * s

    # 1. the day of wrath, over the harbour
    for k, m in enumerate((41, 40, 41, 38, 40, 36, 38, 38)):          # F E F D E C D D
        put(big, 1.0 + k * 1.03, brass(m, 1.12 if k < 7 else 1.4), .8)
    put(big, .3, cluster(8.6, 24, 38, 10, 260) * ramp(int(8.6 * RATE), 3, 1), .35)
    # 2. the card: one blow, then nothing
    put(big, AT["card1"], drum(33, 1.2))
    # 3. the empty hall, the kata, the taxi: a drum like a slow heart, and voices far away
    a, b = AT["hall"], AT["gather"]
    put(big, a + .4, cluster(b - a + 1.5, 57, 71, 26, 700) * ramp(int((b - a + 1.5) * RATE), 11, 1.2), .5)
    beat = a + 1.2
    while beat < b:
        put(big, beat, drum(29, .34)), put(big, beat + .34, drum(27, .2))
        beat += 2.05
    # 4. the light gathers: the voices swell, and every cut has its blow
    a, b = AT["gather"], AT["throw"]
    put(big, a - 1, cluster(b - a + 1.4, 48, 84, 54, 1500) * ramp(int((b - a + 1.4) * RATE), 9, .03), 1.25)
    put(big, a, riser(b - a + .1) * ramp(int((b - a + .1) * RATE), 8, .02), .9)
    cut = AT["quick"]
    for k, (_, s) in enumerate(QUICK):
        put(big, cut, drum(31 + k % 3, .35 + .035 * k))
        put(dry, cut, pluck(83 + (k * 5) % 7, .4, 9), .25 + .02 * k)
        cut += round(s * FPS) / FPS
    # 5. the throw, and through the light
    put(big, AT["throw"], drum(26, 1.6)), put(big, AT["throw"], drum(33, 1.2))
    a = AT["throw"]
    long = LONG["throw"] + LONG["gate"]
    put(big, a, cluster(long, 40, 92, 70, 2400) * ramp(int(long * RATE), .6, .004), 1.7)
    put(big, a, riser(long) * ramp(int(long * RATE), .3, .004), 1.1)
    wind = band(rng.normal(0, 1, int(long * RATE)), 90, 900)
    put(big, a, np.stack([wind, wind[::-1]]) * ramp(len(wind), 1.5, .004), .55)
    # 6. silence: she speaks and nobody hears her. Only somebody's breath.
    a = AT["silence"]
    for k, at in enumerate((1.5, 3.9)):
        put(dry, a + at, breath(1.05, True), .16), put(dry, a + at + 1.15, breath(1.2, False), .2)
    # 7. his stare
    a = AT["startle"]
    long = LONG["startle"] + LONG["stare"]
    put(big, a, riser(long, 7) * ramp(int(long * RATE), 7, .004), .9)
    put(big, a + 3, cluster(long - 3, 74, 80, 18, 2200) * ramp(int((long - 3) * RATE), 7.5, .004), .8)
    beat, gap = a + .6, 1.7
    while beat < AT["card3"] - .2:
        put(big, beat, drum(29, .4))
        beat, gap = beat + gap, max(.42, gap * .86)
    put(big, AT["card3"], drum(33, 1.3))
    # 8. and a waltz, of all things
    q, a = .335, AT["smile"] + .15
    tune = [(0, 62), (1, 62), (2, 66), (3, 69), (4, 69), (12, 62), (13, 62), (14, 66), (15, 69), (16, 69)]
    for at, m in tune:
        put(big, a + at * q, strings(m, q * (2.6 if at % 12 == 4 else 1.02)), 1.0), put(big, a + at * q, strings(m - 12, q * (2.6 if at % 12 == 4 else 1.02)), .7)
    for at, chord in ((5, (78, 81)), (6, (78, 81)), (8, (74, 78)), (9, (74, 78)), (17, (79, 81)), (18, (79, 81)), (20, (76, 79)), (21, (76, 79))):
        for m in chord:
            put(big, a + at * q, pluck(m, .5, 7), .75), put(big, a + at * q, strings(m, .16), .5)
    for bar in range(8):
        low, mid = ((38, (57, 62, 66)) if bar < 5 else (33, (57, 61, 67)))
        put(big, a + (1 + bar * 3) * q, pluck(low, .9, 5), 1.1)
        for two in (2, 3):
            for m in mid:
                put(big, a + (two + bar * 3) * q, strings(m, .17), .34)

    big = hall(big, 3.4, .42)
    # hard cuts: the hall's echo stops dead where the picture goes to a card's silence or to hers
    for at, secs in ((AT["silence"], LONG["silence"] + .0), ):
        i, j = int(at * RATE), int((at + secs) * RATE)
        big[:, i:j] = 0
    x = big + dry
    parts = [("black", "card1"), ("card1", "gather"), ("gather", "silence"), ("silence", "startle"), ("startle", "smile"), ("smile", None)]
    for (p, q_), top in zip(parts, (.62, .5, .97, .3, .85, .55)):       # how loud each part is at its loudest
        i, j = int(AT[p] * RATE), int(AT[q_] * RATE) if q_ else n
        peak = np.abs(x[:, i:j]).max()
        x[:, i:j] *= top / max(peak, 1e-6)
    return np.tanh(x * 1.05)[:, :n].astype(np.float32)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = sound()
    with wave.open(str(OUT / "kubrick.wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((s.T * 32767).astype("<i2").tobytes())
    print("sound", round(s.shape[1] / RATE, 2), "s;", {k: round(v, 2) for k, v in AT.items()})
    if "--sound" in sys.argv:
        return
    with av.open(str(OUT / "kubrick.mp4"), "w", options={"movflags": "faststart"}) as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "22", "preset": "medium"})
        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
        a = c.add_stream("aac", rate=RATE, layout="stereo")
        a.bit_rate = 224000
        k = 0
        for k, f in enumerate(pictures(), 1):
            p = av.VideoFrame.from_ndarray(np.ascontiguousarray(f), format="rgb24")
            p.pts, p.time_base = k - 1, Fraction(1, FPS)
            c.mux(v.encode(p))
        c.mux(v.encode())
        for i in range(0, s.shape[1], 1024):
            p = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[:, i:i + 1024]), format="fltp", layout="stereo")
            p.sample_rate, p.pts, p.time_base = RATE, i, Fraction(1, RATE)
            c.mux(a.encode(p))
        c.mux(a.encode())
    print("frames", k, "of", round(TOTAL * FPS), f"{(OUT / 'kubrick.mp4').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
