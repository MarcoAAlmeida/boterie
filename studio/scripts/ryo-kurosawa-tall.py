"""The Kurosawa film as a vertical video, 1080 x 1920 (Marco, 2026-12-29: "can you build a vertical video instead, with the material you got?"). Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ryo-kurosawa-tall.py            after ryo-kurosawa.py join: the same film, frame for frame, with the same sound
       python -X utf8 studio/scripts/ryo-kurosawa-tall.py 2          only that part again (0 to 4; 2 is the flashback)
       python -X utf8 studio/scripts/ryo-kurosawa-tall.py sheet      a sheet of pictures only, in film/tall.jpg
A tall screen holds three widescreen pictures on top of each other: a page of slanted panels where it gets wild, one tall picture that follows the people where it is quiet.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
k = import_module("ryo-kurosawa")
TW, TH, FPS, GAP = 1080, 1920, 24, 14
FILM, OUT = k.OUT / "film/kurosawa.mp4", k.OUT / "film/tall.mp4"
AT = json.loads((k.OUT / "film/at.json").read_text("utf8"))                    # written by ryo-kurosawa.py join
END = AT.pop("end")
# Where the tall picture looks: {frame of the clip: (middle, width)}, in parts of the film's width. Wider than .32 leaves black above and below.
LOOK = {
    "c1": {0: (.50, 1), 12: (.50, .92), 34: (.48, .62), 56: (.58, .46), 78: (.52, .42), 115: (.46, .42)},
    "c2": {0: (.46, .42), 22: (.50, .42), 42: (.50, .98), 54: (.50, .98), 72: (.38, .46), 122: (.38, .45)},
    "c3": {0: (.38, .45), 34: (.38, .46), 56: (.47, .46), 72: (.49, .48), 98: (.51, .48)},
    "n1": {0: (.56, .46), 88: (.555, .38)},
    "c4": {0: (.51, .48), 22: (.51, .46), 45: (.57, .36), 67: (.56, .34), 82: (.53, .50), 100: (.50, 1), 122: (.50, 1)},
    "c5": {0: (.50, 1), 10: (.47, .60), 24: (.44, .40), 56: (.39, .40), 103: (.385, .38)},
    "c6": {0: (.385, .38), 22: (.36, .42), 34: (.45, .44), 45: (.56, .52), 56: (.50, .52), 93: (.48, .50)},
    "c7": {0: (.46, .46), 41: (.46, .40)},
    "c8": {0: (.46, .40), 34: (.47, .42), 50: (.50, .44), 62: (.47, .44), 122: (.50, .40), 162: (.51, .37)},
}
PANELS = 16                                                                  # pictures of n3 in three panels; then the ball comes at us (clip n5)
BLAST = (AT["c6"] + 74, AT["n3"] + PANELS)


N5 = ((0, 9, 15, 37), (4, 26, 78, 122))                                       # picture of the film: picture of clip n5. Quick in the middle, where her hands come apart
# The three panels of the throw: {picture of n3 (before 0: the end of c6): (middle x, middle y, width)}
THROW = ({-12: (.365, .23, .30), 0: (.365, .23, .30), 3: (.335, .25, .28), 7: (.365, .27, .26), 15: (.39, .31, .22)}, {-12: (.56, .36, .72), 15: (.60, .36, .72)}, {-12: (.085, .605, .23), 15: (.30, .75, .40)})


def keys(track, i):
    f = sorted(track)
    j = max(n for n, a in enumerate(f) if a <= i)
    if j == len(f) - 1:
        return track[f[-1]]
    q = (i - f[j]) / (f[j + 1] - f[j])
    q = q * q * (3 - 2 * q)
    return tuple(a + (b - a) * q for a, b in zip(track[f[j]], track[f[j + 1]]))


def crop(im, x, y, w, size):
    """The part of im round (x, y), w wide (in parts of im), in this size; it never leaves the picture"""
    pw = min(w * im.width, im.width, im.height * size[0] / size[1])
    ph = min(pw * size[1] / size[0], im.height)
    a = min(max(x * im.width - pw / 2, 0), max(0, im.width - pw))
    b = min(max(y * im.height - ph / 2, 0), max(0, im.height - ph))
    out = im.resize(size, Image.LANCZOS, box=(a, b, min(a + pw, im.width), min(b + ph, im.height)))
    return out.filter(ImageFilter.UnsharpMask(2.2, 60, 2)) if pw < size[0] * .75 else out


def tall(f, x, w):
    im = Image.fromarray(f)
    h = min(TH, round(TW * im.height / (w * im.width) / 2) * 2)
    page = Image.new("RGB", (TW, TH))
    page.paste(crop(im, x, .5, w, (TW, h)), (0, (TH - h) // 2))
    return page


def shapes(n, lean=60):
    """n slanted panels: [(top of its box, height, mask)]"""
    out, lines = [], [(0, 0)] + [(TH * i / n + lean * (-1) ** i, TH * i / n - lean * (-1) ** i) for i in range(1, n)] + [(TH, TH)]
    for (a, b), (c, d) in zip(lines, lines[1:]):
        top, end = int(max(0, min(a, b))), int(min(TH, max(c, d)))
        m = Image.new("L", (TW, end - top))
        up, down = (0 if a == 0 else GAP / 2), (0 if c == TH else GAP / 2)
        ImageDraw.Draw(m).polygon([(0, a + up - top), (TW, b + up - top), (TW, d - down - top), (0, c - down - top)], fill=255)
        out.append((top, end - top, m))
    return out


def blast(f, i):
    """Three panels: her shout, the ball that leaves her hands, her feet that slide back"""
    im, page, n = Image.fromarray(f), Image.new("RGB", (TW, TH)), i - AT["n3"]
    for (top, h, m), track in zip(shapes(3), THROW):
        x, y, w = keys(track, n)
        page.paste(crop(im, x, y, w, (TW, h)), (0, top), m)
    return page


def front():
    """Clip n5: the ball flies straight at us, she is thrown back behind it, and it ends in white"""
    v = import_module("film-join").read(str(k.OUT / "take/n5/s1.mp4"), 0)[0]
    n = AT["c7"] - AT["n3"] - PANELS
    for j in range(n):
        f = k.only_blue(np.asarray(v[round(np.interp(j, *N5))]), True)
        white = min(1, max(0, j - n + k.WHITE + 1) / (k.WHITE - 3)) ** 1.5
        im = Image.fromarray((f + (255.0 - f) * white).astype(np.uint8))
        w = im.height * TW / TH
        yield AT["n3"] + PANELS + j, im.resize((TW, TH), Image.LANCZOS, box=((im.width - w) / 2, 0, (im.width + w) / 2, im.height)).filter(ImageFilter.UnsharpMask(2.2, 60, 2))


def film(first, last):
    with av.open(str(FILM)) as c:
        for i, f in enumerate(c.decode(video=0)):
            if i >= last:
                return
            if i >= first:
                yield i, f.to_ndarray(format="rgb24")


def follow(first, last, only=None):
    for i, f in film(first, last):
        if only and i not in only:
            continue
        c = [n for n, a in AT.items() if a <= i][-1]
        if AT["n3"] + PANELS <= i < AT["c7"]:
            continue                                                            # front() draws these
        yield i, blast(f, i) if BLAST[0] <= i < BLAST[1] else tall(f, *keys(LOOK[c], i - AT[c]))


def ink_stage(moves, back, t, q, size, zoom):
    """One fighter in ink before a blurred front page"""
    w, h = size
    g = np.asarray(crop(back, .42 + .05 * q, .5, .30, size)).astype(np.float32) * .35 + 150
    pic = Image.fromarray(g.clip(0, 255).astype(np.uint8))
    _, im, ax, s = [e for e in moves if e[0] <= t][-1]
    z, floor, x = zoom * s, h - 110, w * .36
    big = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    a = big.getchannel("A")
    shade = a.resize((big.width, max(1, big.height // 7)))
    pic.paste(60, (round(x - ax[0] * z) + 20, floor - shade.height // 2), shade.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .5)))
    pic.paste(big.convert("L"), (round(x - ax[0] * z), round(floor - ax[1] * z)), a)
    return pic


# The quiet memories fill the whole screen: (middle x, middle y, width) from and to
ALONE = {("letter", "still"): ((.49, .42, .36), (.55, .36, .27)), ("cell", "clang"): ((.17, .30, .30), (.18, .24, .24)), ("cell", "still"): ((.49, .32, .25), (.50, .23, .145)), ("street", "rain"): ((.50, .30, .22), (.50, .21, .125))}


def mind(only=None):
    past = {n: Image.open(k.LF / f"last-fare-lora-test-3/{f}.png").convert("L") for n, f in k.PAST.items()}
    back = past["p0"].filter(ImageFilter.GaussianBlur(5))
    him, her = ([(t, k.ink(im), ax, s) for t, im, ax, s in k.moves(w)[0]] for w in ("ryo", "dalva"))
    eyes = Image.fromarray([f for _, f in film(AT["mind"] - 1, AT["mind"])][0]).convert("L")
    after = [f for _, f in film(AT["c5"], AT["c5"] + 1)][0]
    her_eyes = k.eyes()
    begin, spans = AT["mind"], []                                               # when which picture of her eyes: calm until the first front page, strained before the cell
    for name, n, a, b, what in k.MIND:
        spans += [(begin, 0)] if what == "slam" and not spans else [(begin, a), (begin + n - 1, b)] if what == "eyes" else []
        begin += n
    r, i, blows, three, two = np.random.default_rng(3), AT["mind"], 0, shapes(3), shapes(2, 45)
    page = Image.new("L", (TW, TH))
    strip = round(TW * k.H / k.W / 2) * 2
    held = page.copy()
    held.paste(eyes.resize((TW, strip), Image.LANCZOS), (0, (TH - strip) // 2))
    start = held.copy()
    ryo = None
    for name, n, a, b, what in k.MIND:
        blow = what in ("slam", "flash")
        for j in range(n):
            q = j / max(1, n - 1)
            x = y = w = 0
            look = Image.fromarray(her_eyes[round(np.interp(i, *zip(*spans)))] if i >= spans[0][0] else her_eyes[abs((i - AT["mind"]) % 8 - 4)])
            if name == "eyes":
                if what == "open" or b > 100:                                   # alone on the screen: full strain before the cell, and the way back
                    if what == "open":
                        look = Image.fromarray(her_eyes[round(a + (b - a) * k.opening(q))])
                    page = Image.new("L", (TW, TH))
                    page.paste(look.resize((TW, strip), Image.LANCZOS), (0, (TH - strip) // 2))
                    if what == "open":
                        page = Image.blend(page, Image.new("L", (TW, TH), 255), max(0, 1 - (j + 1) / 9))
                else:                                                           # between two blows she takes the middle, a little nearer
                    held.paste(crop(look, .5, .5, 1 - .12 * q, (TW, three[1][1])), (0, three[1][0]), three[1][2])
                    page = held.copy()
            elif what == "keys":                                                  # her eyes stay in the middle; the memory above, her hands below
                x, y, w = (u + (v - u) * q for u, v in zip(a, b))
                top, h, m = three[{("desk", 50): 0, ("desk", 18): 2, ("desk2", 20): 0}[name, n]]
                held.paste(crop(look, .5, .5, 1, (TW, three[1][1])), (0, three[1][0]), three[1][2])
                held.paste(crop(past[name], x, y, w, (TW, h)), (0, top), m)
                page = Image.blend(start, held, min(1, (j + 1) / 14)) if name == "desk" and n == 50 else held.copy()
            elif blow:                                                          # each front page lands on another panel; the others stay
                x, y, w = (u + (v - u) * (1 - (1 - q) ** 2) for u, v in zip(a, b))
                if what == "slam":
                    w, d = w * (1 + .30 * np.exp(-j * 1.1)), .012 * np.exp(-j * .35) * w / .5
                    x, y = x + r.normal(0, d), y + r.normal(0, d)
                top, h, m = three[blows % 2 * 2]                               # above and below: her eyes keep the middle
                g = (np.asarray(crop(past[name], x, y, min(w, 1), (TW, h))).astype(np.float32) - 110) * 1.2 + 112
                g = g + 260 * np.exp(-j * .75) if what == "flash" else 255 - g if j == 0 else g
                held.paste(Image.fromarray(g.clip(0, 255).astype(np.uint8)), (0, top), m)
                held.paste(crop(look, .5, .5, .94, (TW, three[1][1])), (0, three[1][0]), three[1][2])
                page = held.copy()
                if what == "slam" and j < 6:                                    # the whole page jumps
                    page = Image.new("L", (TW, TH))
                    page.paste(held, tuple(int(v) for v in r.normal(0, 26 * np.exp(-j * .5), 2)))
            elif name in ("him", "try", "both"):
                t = min(b, a + j * (1.0 if name == "him" else 1.15))
                zoom = 7.3 + .3 * q + (.4 * q if what == "last" else 0)      # their hands must stay in the picture
                page = Image.new("L", (TW, TH))
                if name != "try":
                    ryo = ink_stage(him, back, t, q, (TW, two[0][1]), zoom)
                page.paste(ryo, (0, two[0][0]), two[0][2])
                if name != "him":
                    page.paste(ink_stage(her, back, t, q, (TW, two[1][1]), zoom), (0, two[1][0]), two[1][2])
                if what == "last" and j > n - 9:
                    page = Image.blend(page, Image.new("L", (TW, TH), 255), ((j - n + 9) / 8) ** 1.5)
            else:
                x, y, w = (u + (v - u) * q for u, v in zip(*ALONE[name, what]))
                page = crop(past[name], x, y, w, (TW, TH))
            if only is None or i in only:
                f = np.asarray(page).astype(np.float32) + r.normal(0, 6, (TH // 3, TW // 3)).repeat(3, 0).repeat(3, 1)
                f = np.repeat(f.clip(0, 255).astype(np.uint8)[..., None], 3, 2)
                left = AT["c5"] - i
                yield i, Image.fromarray(f) if left >= k.OUTFADE else Image.blend(tall(after, .5, 1), Image.fromarray(f), left / k.OUTFADE)
            i += 1
        blows += blow


def sorted_front(first, last, only=None):
    yield from follow(first, AT["n3"] + PANELS, only)
    yield from (x for x in front() if only is None or x[0] in only)


PARTS = [("c1", "c3"), ("c3", "mind"), ("mind", "c5"), ("c5", "c7"), ("c7", None)]


def part(j):
    a, b = PARTS[j]
    first, last = AT[a], AT[b] if b else END
    path, n = OUT.with_name(f"tall-{j}.mp4"), 0
    with av.open(str(path), "w") as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": "21", "preset": "fast", "threads": "2"})
        v.width, v.height, v.pix_fmt = TW, TH, "yuv420p"
        for i, im in mind() if a == "mind" else sorted_front(first, last) if a == "c5" else follow(first, last):
            p = av.VideoFrame.from_image(im)
            p.pts, p.time_base, n = n, Fraction(1, FPS), n + 1
            c.mux(v.encode(p))
        c.mux(v.encode())
    return j, n, last - first


def sheet():
    want = sorted({*range(6, END, 26), *range(AT["mind"] + 92, AT["mind"] + 230, 16), *range(BLAST[0] - 4, BLAST[1] + 14, 6)})
    got = dict(x for g in (follow(0, AT["mind"], want), mind(want), sorted_front(AT["c5"], AT["c7"], want), follow(AT["c7"], END, want)) for x in ((i, im.resize((160, 284))) for i, im in g))
    page = Image.new("RGB", (12 * 162, -(-len(got) // 12) * 286))
    for j, i in enumerate(sorted(got)):
        ImageDraw.Draw(got[i]).text((3, 3), f"{i / FPS:.1f}", fill=(255, 255, 0))
        page.paste(got[i], (j % 12 * 162, j // 12 * 286))
    page.save(OUT.with_suffix(".jpg"), quality=92)
    print(len(got), "pictures", page.size)


def main(again=range(len(PARTS))):
    with ProcessPoolExecutor(3) as pool:
        for j, n, want in pool.map(part, again):
            assert n == want, (j, n, want)
    with av.open(str(OUT), "w", options={"movflags": "faststart"}) as c, av.open(str(FILM)) as src:
        parts = [av.open(str(OUT.with_name(f"tall-{j}.mp4"))) for j in range(len(PARTS))]
        v, s = c.add_stream_from_template(parts[0].streams.video[0]), c.add_stream_from_template(src.streams.audio[0])
        packets, base = [], Fraction(0)
        for p in parts:
            st = p.streams.video[0]
            mine = [q for q in p.demux(st) if q.dts is not None]
            for q in mine:
                q.pts, q.dts = q.pts + int(base / st.time_base), q.dts + int(base / st.time_base)
                packets.append((q.dts * st.time_base, v, q))
            base += Fraction(len(mine), FPS)
        packets += [(q.dts * q.time_base, s, q) for q in src.demux(src.streams.audio[0]) if q.dts is not None]
        for _, stream, q in sorted(packets, key=lambda e: e[0]):
            q.stream = stream
            c.mux(q)
    print(f"{OUT}: {float(base):.1f} s, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    sheet() if sys.argv[1:] == ["sheet"] else main(*[[int(a) for a in sys.argv[1:]]] if sys.argv[1:] else [])
