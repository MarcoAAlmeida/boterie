"""The recorded fight of Bootleg Dalva and Ryo in the manner of Wong Kar-wai, 1080 x 1920, 40 seconds (Marco, 2026-12-31). Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/fight-wong.py [mix | <shot>...]     mix: only join and sound again;  <shot>: draw only these again, then join
With FILM_LANG=pt before it: her thoughts in Portuguese, on a band one can see through; the shots without words are taken from the English film.
Smeared slow motion: eight pictures a second, each the trail of many. Close on her, off-centre, wet colours, her thoughts in times and numbers.
The fight comes clean of the game's words from fight-tarkovsky.py; the camera follows the saved places, and the blows sound where the saved lives drop.
"""
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
M = import_module("fight-tarkovsky")
T, row, FPS, RATE = M.T, M.row, 24, 48000
W, H, STEP = 1080, 1920, 3  # STEP: how long each smeared picture stays
PT = os.environ.get("FILM_LANG") == "pt"
OUT = M.OUT.parent / ("wong-pt" if PT else "wong")
GREEN, RED, PINK, AMBER, BLUE = (40, 190, 130), (235, 45, 40), (235, 60, 150), (255, 170, 70), (60, 120, 230)

# name, seconds, what she thinks, from which second, the light, from and to in the recording,
# who the camera follows (0 her, 4 him, 2 both), height seen (of 816), where it sits (0 top, 1 bottom), how far off-centre, and the dark door edge (-1 left, 1 right)
SHOTS = [("kick", 2.4, "", 0, RED, 1908, 1944, 0, (760, 640), .1, .16, 0),
         ("clock", 1.7, "", 0, GREEN),
         ("face", 4.4, "At 9:14 we were\n57 centimetres apart.", .5, PINK),
         ("clock2", 1.3, "", 0, GREEN),
         ("blow", 3.4, "At 9:15 he kicked me.", .5, GREEN, 462, 497, 2, (816, 760), .0, 0, -1),
         ("kicks", 4.2, "I kicked him\neighteen times.", .8, RED, 700, 880, 0, (816, 720), .2, -.16, 0),
         ("him", 2.6, "He never asked my name.", .3, AMBER, 800, 880, 4, (640, 560), .15, .1, -1),
         ("flight", 4.6, "For a moment\nI weighed nothing.", 1.2, BLUE, 1100, 1146, 0, (640, 816), .0, -.05, 0),
         ("last", 2.6, "", 0, RED, 2062, 2131, 4, (384, 384), 1, 0, 1),
         ("over", 2.8, "At 9:16 he had\nalready forgotten me.", .3, GREEN, 2242, 2332, 4, (816, 816), 1, .0, 1),
         ("taxi", 3.0, "", 0, AMBER),
         ("bar", 7.0, "bad day at work...", 3.7, AMBER)]
if PT:
    SAY = {"face": "Às 9:14, estávamos a\n57 centímetros um do outro.", "blow": "Às 9:15, ele me chutou.", "kicks": "Eu chutei ele\ndezoito vezes.", "him": "Ele nunca perguntou\nmeu nome.",
           "flight": "Por um momento,\neu não pesava nada.", "over": "Às 9:16, ele já tinha\nme esquecido.", "bar": "dia ruim no trabalho..."}
    SHOTS = [(s[0], s[1], SAY.get(s[0], ""), *s[3:]) for s in SHOTS]
AT, _t = {}, 0
for _s in SHOTS:
    AT[_s[0]] = _t
    _t = round(_t + _s[1], 3)
TOTAL = _t
get = lambda name: next(s for s in SHOTS if s[0] == name)
ART = lambda name: import_module("bootleg-build").picture(name).convert("RGB")


def sway(t, seed):
    """A camera on a shoulder"""
    return (np.sin(t * 1.9 + seed) + .5 * np.sin(t * 3.7 + seed * 2)) * .6, (np.sin(t * 2.3 + seed * 3) + .4 * np.sin(t * 4.1)) * .6


# ---------------------------------------------------------------- light and colour
YY, XX = np.mgrid[0:1:H * 1j, 0:1:W * 1j].astype(np.float32)


def bokeh(seed, colour):
    """Lamps far out of focus"""
    r = np.random.default_rng(seed)
    im = Image.new("RGB", (W // 4 + 200, H // 4))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(11):
        x, y, s = r.uniform(0, im.width), r.uniform(0, im.height * .8), r.uniform(12, 38)
        c = [colour, PINK, GREEN, AMBER][r.choice(4, p=[.55, .15, .15, .15])]
        d.ellipse((x - s, y - s, x + s, y + s), fill=(*c, int(r.uniform(25, 75))))
    return im.filter(ImageFilter.GaussianBlur(3))


def grade(f, colour, edge, lamps, t, amount=1.0):
    """Wet colours: green in the dark, the lamp's colour in the light, and red bleeding out of everything bright"""
    f = np.clip(f, 0, 255) / 255
    g = (f @ np.array([.3, .55, .15], np.float32))[..., None]
    f = np.clip(g + (f - g) * 1.45, 0, 1)
    f = f ** 1.18
    tint = np.array(colour, np.float32) / 255
    f = f * (1 - .42 * amount) + amount * .42 * g ** .85 * tint * 1.55 + (1 - g) ** 3 * np.array([.012, .05, .045], np.float32)
    # the lamp stands at one side, and hums
    hum = .92 + .08 * np.sin(t * 7.1) * np.sin(t * 2.3)
    side = np.exp(-((XX - (1.02 if edge <= 0 else -.02)) / .42) ** 2 - ((YY - .28) / .5) ** 2)[..., None]
    f = 1 - (1 - np.clip(f, 0, 1)) * (1 - side * tint * .4 * hum)
    x = int(60 + 55 * np.sin(t * .5))
    b = np.asarray(lamps.crop((x, 0, x + W // 4, H // 4)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    f = 1 - (1 - f) * (1 - b * .55)
    if edge:
        d = XX if edge < 0 else 1 - XX
        k = np.clip((d - .1) / .17, 0, 1)[..., None]
        k = k * k * (3 - 2 * k)
        rim = np.exp(-((d - .15) / .035) ** 2)[..., None] * tint * .3 * hum
        f = f * k + rim + (1 - k) * .012
    q = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BOX)
    glow = np.asarray(q.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    f = f + np.clip(glow - .3, 0, 1) * np.array([.62, .26, .2], np.float32)
    dark = 1.04 - .5 * ((XX - .5) ** 2 * 1.5 + (YY - .5) ** 2 * 1.3)
    return np.clip(f * dark[..., None], 0, 1) * 255


def thought(f, text, a):
    if a <= 0 or not text:
        return f
    font = ImageFont.truetype("C:/Windows/Fonts/georgiai.ttf", 68)
    if PT:
        half = 62 + 48 * text.count("\n")
        band = np.clip((half + 26 - np.abs(YY * H - H * .69 - 6)) / 26, 0, 1)
        f = f * (1 - .5 * a * (band * band * (3 - 2 * band))[..., None])
    im = Image.new("L", (W, H))
    ImageDraw.Draw(im).multiline_text((W / 2, H * .69), text, font=font, fill=255, anchor="mm", align="center", spacing=20)
    m = np.asarray(im).astype(np.float32)[..., None] / 255 * a
    dark = np.asarray(im.resize((W // 8, H // 8), Image.BOX).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)).astype(np.float32)[..., None] / 255 * a
    return f * (1 - np.clip(dark * 2.2, 0, .7)) * (1 - m) + np.array([250, 240, 214], np.float32) * m


# ---------------------------------------------------------------- the shots; each yields one picture per STEP
def fight(name):
    _, secs, _, _, colour, a, b, who, tall, sit, off, edge = get(name)
    n = round(secs * FPS / STEP)
    alley, stream, kept = M.Alley(), M.frames(a, b), {}

    def pic(i):
        while i not in kept:
            j, f = next(stream)
            p, best = alley(j, f)
            kept[j] = M.clean(f, p, best[0] < 60, j).astype(np.uint8)
            for old in [q for q in kept if q < j - 16]:
                del kept[old]
        return kept[i].astype(np.float32)
    at = lambda i: ((row(i)[0] + row(i)[4]) / 2 if who == 2 else row(i)[who]) * M.W
    for k in range(n):
        e = k / max(1, n - 1)
        last = int(a + (b - 1 - a) * (k + 1) / n)
        first = max(a, last - 11)
        trail = np.mean([pic(i) for i in range(first, last + 1, 2)], 0)
        f = trail * .6 + pic(last) * .4
        h = tall[0] + (tall[1] - tall[0]) * e
        w = h * W / H
        sx, sy = sway(k * STEP / FPS, len(name))
        x = np.mean([at(i) for i in range(last - 22, last + 23, 4)]) + off * w + sx * 7
        x = np.clip(x, w / 2, M.W - w / 2)
        y = np.clip((M.H - h) * sit + sy * 6, 0, M.H - h)
        im = Image.fromarray(f.astype(np.uint8)).resize((W, H), Image.BICUBIC, box=(x - w / 2, y, x + w / 2, y + h))
        yield np.asarray(im).astype(np.float32)


def look(im, a, b, e, t, seed):
    """(middle x, middle y, height) from a to b, in parts of the picture"""
    x, y, h = (p + (q - p) * e for p, q in zip(a, b))
    sx, sy = sway(t, seed)
    h *= im.height
    w = h * W / H
    x = np.clip(x * im.width + sx * h * .006, w / 2, im.width - w / 2)
    y = np.clip(y * im.height + sy * h * .006, h / 2, im.height - h / 2)
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x - w / 2, y - h / 2, x + w / 2, y + h / 2))).astype(np.float32)


def face(n):
    """She stands still and the city goes by behind her"""
    im = ART("face")
    m = im.copy()
    for c in ((2, 2), (1021, 2), (2, 700), (1021, 600)):
        ImageDraw.floodfill(m, c, (255, 0, 255), thresh=40)
    q = np.asarray(m)
    cut = Image.fromarray(((q[..., 0] == 255) & (q[..., 1] == 0) & (q[..., 2] == 255)).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    r = np.random.default_rng(914)
    town = Image.new("RGB", (2400, 1024), (7, 16, 20))
    d = ImageDraw.Draw(town, "RGBA")
    for _ in range(70):
        x, y, s = r.uniform(0, 2400), r.uniform(0, 900), r.uniform(14, 60)
        c = [PINK, GREEN, AMBER, RED, BLUE][r.integers(5)]
        d.rounded_rectangle((x - s * 1.8, y - s, x + s * 1.8, y + s), s, fill=(*c, int(r.uniform(60, 170))))
    town = town.filter(ImageFilter.GaussianBlur(17))
    for k in range(n):
        e, t = k / (n - 1), k * STEP / FPS
        bg = np.mean([np.asarray(town.crop((int(p), 0, int(p) + 1024, 1024))).astype(np.float32) for p in np.linspace(e * 1250, e * 1250 + 75, 6)], 0)
        a = np.asarray(cut).astype(np.float32)[..., None] / 255
        g = np.asarray(im).astype(np.float32) * .86 * (1 - a) + bg * a
        f = look(Image.fromarray(g.astype(np.uint8)), (.56, .54, .92), (.5, .5, .8), e, t, 2)
        # a passing light wipes over her
        p = (t * .62) % 1.6 - .3
        beam = np.exp(-((XX + YY * .25 - p) / .13) ** 2)[..., None]
        yield f * (.68 + .75 * beam)


def clock(n, first):
    """An old flip clock, a little too close"""
    big = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 450)

    def card(text):
        c = Image.new("RGB", (470, 640), (24, 25, 24))
        d = ImageDraw.Draw(c)
        d.text((235, 318), text, font=big, fill=(236, 228, 205), anchor="mm")
        return c

    def board(minute, turn=0.0):
        im = Image.new("RGB", (W, H), (9, 13, 12))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((-60, 520, W + 60, 1330), 70, fill=(38, 42, 38))
        for x, old, new in ((30, "9", "9"), (548, "14", "15") if first is False else (548, "14", "14")):
            a, b = card(old), card(new)
            if x < 100 or first:
                b = a
            c = a.copy()
            if turn > 0:
                c.paste(b.crop((0, 0, 470, 320)), (0, 0))
                if turn < .5:
                    s = max(2, int(320 * (1 - turn * 2)))
                    c.paste(a.crop((0, 0, 470, 320)).resize((470, s)), (0, 320 - s))
                else:
                    s = max(2, int(320 * (turn * 2 - 1)))
                    c.paste(b.crop((0, 320, 470, 640)).resize((470, s)), (0, 320))
            ImageDraw.Draw(c).rectangle((0, 317, 470, 323), fill=(5, 5, 5))
            im.paste(c, (x + 8, 605))
        return im
    for k in range(n):
        t = k * STEP / FPS
        turn = float(np.clip((t - .35) / .3, 0, 1)) if not first else 0.0
        yield look(board(15, turn), (.5, .5, 1.0), (.5, .5, .99), k / n, t, 5)


def taxi(n):
    """Home, or somewhere like it"""
    im = ART("taxi")
    for k in range(n):
        e, t = k / (n - 1), k * STEP / FPS
        f = np.mean([look(im, (.62 - d, .42, .66), (.5 - d, .36, .74), e, t, 4) for d in np.linspace(0, .045, 24)], 0) * .6 + look(im, (.62, .42, .66), (.5, .36, .74), e, t, 4) * .4
        # the lights of other cars
        p = (t * .85) % 1.7 - .35
        for q, c, s in ((p, (255, 225, 170), .9), (p - .5, (255, 60, 50), .55)):
            f = f + np.exp(-((XX - q) / .16) ** 2 - ((YY - .62 - .03 * np.sin(q * 6)) / .012) ** 2)[..., None] * np.array(c, np.float32) * s
        yield f


def bar(n):
    """Mask off, a glass of water"""
    im = ART("ending-bar")
    for k in range(n):
        e, t = k / (n - 1), k * STEP / FPS
        e = np.clip((t - .7) / 2.6, 0, 1)
        e = e * e * (3 - 2 * e)
        yield look(im, (.25, .56, .52), (.6, .3 - .004 * t, .6), e, t, 7)


def shot(name):
    s = get(name)
    n = round(s[1] * FPS / STEP + .49)
    edge, lamps = s[11] if len(s) > 5 else 0, bokeh(sum(map(ord, name)), s[4])
    pics = {"clock": lambda: clock(n, True), "clock2": lambda: clock(n, False), "face": lambda: face(n), "taxi": lambda: taxi(n), "bar": lambda: bar(n)}.get(name, lambda: fight(name))
    r, k, total = np.random.default_rng(len(name)), 0, round(s[1] * FPS)
    f = None
    for i, p in enumerate(pics()):
        f = grade(p, s[4], edge, lamps, i * STEP / FPS, {"bar": .3, "taxi": .5, "face": .6}.get(name, 1))
        for _ in range(STEP):
            if k < total:
                g = thought(f, s[2], float(np.clip((k / FPS - s[3]) / .35, 0, 1)))
                yield g + r.normal(0, 7, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
                k += 1
    while k < total:
        yield thought(f, s[2], 1.0)
        k += 1


def draw(name):
    with av.open(str(OUT / f"part-{name}.mp4"), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "13", "preset": "ultrafast", "threads": "2"})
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
    rng, band, curve = np.random.default_rng(57), T.band, T.curve
    noise = lambda m: rng.normal(0, 1, m)
    dry, wet = np.zeros((2, n)), np.zeros((2, n))

    def put(track, at, s, g=1.0, side=.5):
        i = max(0, int(at * RATE))
        s = s[:max(0, n - i)]
        track[0, i:i + len(s)] += g * (1 - side) * 1.4 * s
        track[1, i:i + len(s)] += g * side * 1.4 * s
    with av.open(str(M.ROOT.parent / "pulp-fight/game/sound/jazz-drums.mp3")) as c:
        r = av.AudioResampler("fltp", "stereo", RATE)
        song = np.concatenate([q.to_ndarray() for f in c.decode(audio=0) for q in r.resample(f)], 1)
    speed = .84  # slower and lower, like a tired jukebox
    p = 5.3 * RATE + np.cumsum(speed * (1 + .004 * np.sin(np.arange(n) / RATE * 3.1)))
    song = np.stack([np.interp(p % (song.shape[1] - 1), np.arange(song.shape[1]), c) for c in song])
    song /= np.sqrt((song ** 2).mean())
    near, away = np.stack([band(c, 60, 6500) for c in song]), np.stack([band(c, 60, 420) for c in song])
    fly, end = AT["flight"], AT["last"]
    open_ = curve([(0, 1), (AT["face"], 1), (AT["face"] + .3, .75), (AT["blow"], .9), (fly, 1), (fly + .5, .05), (end - .1, .05), (end, 1), (AT["bar"], .85), (TOTAL, .8)], n)
    music = near * open_ + away * (1 - open_) * .8
    music *= curve([(0, 1), (AT["over"], 1), (AT["over"] + .4, .6), (AT["taxi"], .75), (AT["bar"] + 1, .7), (TOTAL - 1.6, .7), (TOTAL, 0)], n) * .13
    wet_ = curve([(0, 1), (AT["taxi"] + 2.6, 1), (AT["bar"] + .3, .18), (TOTAL, .12)], n)
    for c in (0, 1):
        dry[c] += (band(noise(n), 900, 8000) * .03 + band(noise(n), 100, 600) * .028) * wet_
    pops = (rng.random(n) < 7 / RATE) * rng.uniform(.2, 1, n)
    dry += band(np.convolve(pops, np.exp(-np.arange(90) / 14), "same"), 900, 7000) * .11
    count = 0
    for s in SHOTS:
        if len(s) < 6:
            continue
        name, secs, a, b = s[0], s[1], s[5], s[6]
        before = -1
        for i in range(a + 1, b):
            lost = max(row(i - 1)[3] - row(i)[3], row(i - 1)[7] - row(i)[7])
            at = AT[name] + secs * (i - a) / (b - a)
            if lost > 0 and at - before > .16:
                before, count, t = at, count + 1, np.arange(int(.6 * RATE)) / RATE
                g = min(1, .45 + lost / 130)
                put(wet, at, np.sin(2 * np.pi * np.cumsum(48 + 95 * np.exp(-t * 30)) / RATE) * np.exp(-t * 10) + band(noise(len(t)), 200, 2600) * np.exp(-t * 42) * .8, .62 * g)
    tick = lambda f: band(noise(int(.05 * RATE)), f, f * 3) * np.exp(-np.arange(int(.05 * RATE)) / RATE * 130)
    for name in ("clock", "clock2"):
        for t in np.arange(.1, get(name)[1] - .1, .5):
            put(dry, AT[name] + t, tick(2200), .3, .6)
    put(wet, AT["clock2"] + .37, tick(700), 1.5), put(wet, AT["clock2"] + .62, tick(500), 2.0)
    m = int(2.6 * RATE)  # a car passes
    t = np.linspace(-1, 1, m)
    put(dry, AT["taxi"] + .1, band(noise(m), 120, 1500) * np.exp(-(t / .4) ** 2), .24, .35)
    t = np.arange(int(1.2 * RATE)) / RATE  # the glass
    put(wet, AT["bar"] + .55, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * g for f, d, g in ((2310, 6, 1), (3890, 9, .5), (6120, 14, .3))), .09, .3)
    x = music + dry + T.hall(wet, 1.3, .35)
    x *= curve([(0, 1), (TOTAL - .5, 1), (TOTAL, 0)], n)
    x = np.tanh(x / np.quantile(np.abs(x), .999) * .85).astype(np.float32)
    print("blows", count, "loudness per 4 s", [round(20 * np.log10(np.sqrt((x[:, i:i + 4 * RATE] ** 2).mean()))) for i in range(0, n, 4 * RATE)])
    return x


def join():
    s, k, total = sound(), 0, round(TOTAL * FPS)
    with av.open(str(OUT / "film.mp4"), "w", options={"movflags": "faststart"}) as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "20", "preset": "fast", "maxrate": "7000k", "bufsize": "14000k"})
        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
        a = c.add_stream("aac", rate=RATE, layout="stereo")
        a.bit_rate = 192000
        for x in SHOTS:
            with av.open(str(OUT / f"part-{x[0]}.mp4")) as p:
                for f in p.decode(video=0):
                    if total - k <= FPS:
                        g = f.to_ndarray(format="rgb24").astype(np.float32) * ((total - 1 - k) / FPS)
                        f = av.VideoFrame.from_ndarray(g.astype(np.uint8), format="rgb24")
                    else:
                        f = f.reformat(format="yuv420p")
                    f.pts, f.time_base, k = k, v.codec_context.time_base, k + 1
                    f.pict_type = 0
                    c.mux(v.encode(f))
        c.mux(v.encode())
        for i in range(0, s.shape[1], 1024):
            p = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[:, i:i + 1024]), format="fltp", layout="stereo")
            p.sample_rate, p.pts = RATE, i
            c.mux(a.encode(p))
        c.mux(a.encode())
    import_module("made").note(OUT / "film.mp4", workflow="montage of a recorded fight")
    print("pictures", k, "of", total, f"{(OUT / 'film.mp4').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or [s[0] for s in sorted(SHOTS, key=lambda s: -s[1])]
    if PT and not sys.argv[1:]:
        for s in SHOTS:
            if not s[2]:
                shutil.copy(OUT.parent / "wong" / f"part-{s[0]}.mp4", OUT)
        names = [n for n in names if get(n)[2]]
    if names != ["mix"]:
        with ProcessPoolExecutor(5) as pool:
            print("drawn", list(pool.map(draw, names)))
    join()
