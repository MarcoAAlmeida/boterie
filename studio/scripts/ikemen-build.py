"""Builds Dalva as an IKEMEN GO character from Marco's picked sheets, on a copy of King (runs locally).

1. Cuts the picked sheets (characters/nina/ikemen/picks.txt and picks-2.txt) into single drawings on a transparent
   background, brings them all to one 32-colour palette, and saves them with their ground point in
   studio/outputs/last-fare/dalva-sprites/ (sprites.json), for any other game too.
2. Copies King to chars/Dalva and writes a new Sprite.sff (King's sprites, with Dalva's drawings in
   place of his) and Anim.air (Dalva's drawings carry a scale of 1/3.7, so she has King's size and his hit
   boxes fit). Drawings without a pick use King's frame in Dalva's colours.

Repaired heads (ikemen-faces.py, "newface-NN" lines in the picks) are pasted in before cutting. The fastest kicks get
King's motion smear in code: the middle of the drawn leg is pinched to a streak.

Usage: python -X utf8 studio/scripts/ikemen-build.py [game folder] [character folder]
       (default C:/Games/Ikemen_GO-2 and its chars/Dalva; give another character folder for a trial)
"""
import importlib.util
import io
import json
import re
import shutil
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
import ikemen_sff  # noqa: E402

LF = ROOT / "studio/outputs/last-fare"
OUT = LF / "dalva-sprites"
NINA = ROOT / "studio/characters/nina/ikemen"
SCALE = 3.7


def guides():
    spec = importlib.util.spec_from_file_location("guides", ROOT / "studio/scripts/ikemen-guides.py")
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    return g


def parts(mask):
    """Connected areas of a mask, as (y, x) index arrays, biggest first: runs of each row, joined to the row above."""
    h, w = mask.shape
    pad = np.zeros((h, w + 2), np.int8)
    pad[:, 1:-1] = mask
    d = np.diff(pad, axis=1)
    ys, starts = np.nonzero(d == 1)
    ends = np.nonzero(d == -1)[1]
    root = list(range(len(ys)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    rows = np.searchsorted(ys, np.arange(h + 1))
    for y in range(1, h):
        i, j = rows[y - 1], rows[y]
        while i < rows[y] and j < rows[y + 1]:
            if starts[i] < ends[j] and starts[j] < ends[i]:
                root[find(j)] = find(i)
            if ends[i] < ends[j]:
                i += 1
            else:
                j += 1
    groups = {}
    for i in range(len(ys)):
        groups.setdefault(find(i), []).append(i)
    out = [(np.concatenate([np.full(ends[i] - starts[i], ys[i]) for i in g]), np.concatenate([np.arange(starts[i], ends[i]) for i in g]))
           for g in groups.values()]
    return sorted(out, key=lambda p: -len(p[0]))


def mend(c, sheet, i, box):
    """Pastes a repaired head back, its edge blended into the drawing."""
    h = Image.open(sheet).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    h = h.crop((i % 2 * 512 + 4, i // 2 * 512 + 4, i % 2 * 512 + 508, i // 2 * 512 + 508)).resize((116, 116), Image.LANCZOS)
    n = np.array(h).astype(int)  # its grey background gets the drawing's own grey, so that cut() removes it
    n[(n.min(axis=2) > 165) & (n.max(axis=2) - n.min(axis=2) < 20)] = np.median(np.array(c)[:6].reshape(-1, 3), axis=0)
    h = Image.fromarray(n.astype("uint8"))
    # line it up: the shift at which cap, hair and collar match best (the face itself is meant to differ)
    old, new = (np.array(x.convert("L")).astype(int) for x in (c.crop((box[0], box[1], box[0] + 116, box[1] + 116)), h))
    a = old[14:102, 14:102]
    _, dx, dy = min((np.minimum(abs(a - new[14 - y:102 - y, 14 - x:102 - x]), 90).mean() + 0.05 * (abs(x) + abs(y)), x, y)
                    for x in range(-10, 11) for y in range(-10, 11))
    m = Image.new("L", (116, 116))
    ImageDraw.Draw(m).ellipse([20, 20, 96, 96], fill=255)
    c.paste(h, (box[0] + dx, box[1] + dy), m.filter(ImageFilter.GaussianBlur(3)))


def pinch(c, hip, ankle):
    """Motion smear: the kicking leg thins to a streak halfway between hip and ankle, as in King's frames."""
    a = np.array(c)
    hip, ankle = np.array(hip, float), np.array(ankle, float)
    n = np.linalg.norm(ankle - hip)
    u = (ankle - hip) / n
    yy, xx = np.mgrid[0:512, 0:512]
    dx, dy = xx - hip[0], yy - hip[1]
    s, v = (dx * u[0] + dy * u[1]) / n, dy * u[0] - dx * u[1]
    near = (s > 0.18) & (s < 0.92) & (abs(v) < 30)
    d = np.clip(1 - abs(s - 0.55) / 0.37, 0, 1)
    v2 = v / np.where(near, 1 - 0.86 * d ** 1.2, 1)
    far = near & (abs(v2) > 30)  # beyond the leg: background
    sx = np.clip(np.where(near, hip[0] + s * n * u[0] - v2 * u[1], xx), 0, 511).round().astype(int)
    sy = np.clip(np.where(near, hip[1] + s * n * u[1] + v2 * u[0], yy), 0, 511).round().astype(int)
    out = a[sy, sx]
    out[far] = np.median(a[:6].reshape(-1, 3), axis=0)
    return Image.fromarray(out.astype("uint8"))


def cut(job):
    """One 512 px cell to a transparent drawing: the grey goes, also between arm and body; specks go too."""
    path, i, turned, head, leg = job
    im = Image.open(path).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    c = im.crop((i % 2 * 512, i // 2 * 512, i % 2 * 512 + 512, i // 2 * 512 + 512))
    if turned:
        c = c.rotate(180)
    if head:
        mend(c, *head)
    if leg:
        c = pinch(c, *leg)
    a = np.array(c).astype(int)
    edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    grey = np.abs(a - bg).max(axis=2) < 26
    solid = ~grey
    for p in parts(grey):  # small grey spots inside her are part of the drawing
        if len(p[0]) < 60:
            solid[p] = True
    body = parts(solid)
    keep = np.zeros((512, 512), bool)
    for p in body:
        if len(p[0]) >= 0.02 * len(body[0][0]):
            keep[p] = True
    rgb = np.array(c.filter(ImageFilter.MedianFilter(3)))
    return np.dstack([rgb, np.where(keep, 255, 0).astype("uint8")])


def palette(cells):
    """31 colours shared by every drawing; each kind of colour gets its share, so yellow doesn't take all."""
    px = np.concatenate([c[c[..., 3] > 0][::23, :3] for c in cells]).astype(int)
    v, lo = px.max(axis=1), px.min(axis=1)
    sat = (v - lo) / np.maximum(v, 1)
    r, g, b = px.T
    kind = np.where(v < 60, 0, np.where(sat < 0.2, 1, np.where((r > b) & (g > 0.62 * r) & (sat > 0.6), 2, np.where(b > r, 3, 4))))
    out = []
    for k, n in ((0, 5), (1, 4), (2, 8), (3, 7), (4, 7)):
        p = px[kind == k]
        if len(p):
            strip = Image.fromarray(p.astype("uint8")[None])
            out += [c for _, c in strip.quantize(n, method=Image.Quantize.MEDIANCUT).convert("RGB").getcolors(256)]
    return np.array(out[:31])


# Frames of King's that Dalva already has a drawing for: frame -> (drawing, half turn?, the point both share, as a
# part of King's width and height). The falls are the same picture in King too; the back flip borrows from Trap Shot's.
REUSE = {f: (d, turn, (0, 0)) for d, turn, fs in [
    ((5030, 20), False, [(5030, 30), (5031, 20), (5031, 30), (5032, 20), (5032, 30)]),
    ((5030, 40), False, [(5031, 40), (5032, 40)]),
    ((5030, 50), False, [(5031, 50), (5032, 50), (5060, 10), (5061, 10), (5062, 10)]),
    ((5040, 10), False, [(5041, 10), (5042, 10)]),
    ((5030, 20), True, [(5070, 20), (5071, 20), (5072, 20)])] for f in fs}
REUSE |= {(715, 0): ((1200, 2), False, (0.5, 0.5)), (715, 1): ((1200, 3), False, (0, 1))}
# in no state of hers: her stance, so that King can't turn up there either
REUSE |= {f: ((0, 0), False, None) for f in [(5888, 0), (9020, 0), (9020, 1)]}


def reuse(sprites, done, scale):
    for f, (d, turn, at) in REUSE.items():
        (kf, af), (kd, ad), (im, axis), k = sprites[f], sprites[d], done[d], scale[d]
        if at:
            # King's ground point of the new frame, seen in the picture the drawing was made from
            p = [af[i] + (kd.size[i] - kf.size[i]) * at[i] for i in (0, 1)]
            if turn:
                p = [kd.size[i] - p[i] for i in (0, 1)]
            axis = [axis[i] + (p[i] - ad[i]) * k for i in (0, 1)]
            if turn:
                im, axis = im.rotate(180), [im.size[i] - axis[i] for i in (0, 1)]
        yield f, (im, (round(axis[0]), round(axis[1]))), k


def portraits(sprites):
    """The portrait Marco picked: select screen, life bar, and the gold flash behind a super finish."""
    p = Image.open(sorted((LF / "last-fare-ikemen-art-1/v2/portrait").glob("*_.png"))[7]).convert("RGB")
    out = {}
    for key, box in {(9000, 0): (410, 60, 670, 320), (9000, 1): (290, 0, 790, 600), (9000, 2): (210, 0, 850, 590)}.items():
        out[key] = (p.crop(box).resize(sprites[key][0].size, Image.LANCZOS).convert("RGBA"), sprites[key][1])
    im, axis = sprites[8525, 0]
    a = np.array(p.crop((210, 0, 820, 541)).resize(im.size, Image.LANCZOS)).astype(float)
    v = (a @ [0.45, 0.45, 0.1]) / 255
    v[a[..., 2] > a[..., 0] + 12] = 0  # the blue wall; the flash is added to the screen, so black is nothing
    v = np.array(Image.fromarray((v * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))) / 255
    v = (v * 1.25).clip(0, 1)
    edge = np.minimum(1, np.arange(im.height)[::-1] / 60)[:, None]
    v = v * edge
    gold = np.dstack([(v * 2.2).clip(0, 1), (v * 1.7 - 0.35).clip(0, 1), (v * 2.4 - 1.5).clip(0, 1)])
    out[8525, 0] = (Image.fromarray(np.dstack([gold * 255, np.full(v.shape, 255)]).astype("uint8")), axis)
    return out


def left_of_king(sprites, king):
    """Frames that still show King's own body: untouched, and with both her crimson and her skin or hair."""
    left = []
    for k, (im, _) in sprites.items():
        if im is not king[k][0] or 1000 <= k[0] < 1010 or k[0] == 3115 or 8000 <= k[0] < 8900 and k[0] != 8525:
            continue
        a = np.array(im.convert("RGBA")).astype(int)
        r, g, b, v = a[..., 0], a[..., 1], a[..., 2], a[..., 3] > 0
        red = v & (r > g * 2.2) & (b >= g) & (g < 60) & (r > 70)
        skin = v & (r > 200) & (g > 120) & (g < 225) & (b > 40) & (b < 180) & (r > b + 40)
        if red.sum() > 25 and skin.sum() > 15 or k[0] in (8525, 9000):
            left.append(k)
    return left


def recoloured(job):
    return guides().recolour(*job)


def is_king(im):
    """King's own body, not an effect: her crimson vest and trousers and her gold hair."""
    if im.width < 20 or im.height < 40:
        return False
    a = np.array(im).astype(int)
    r, g, b, v = a[..., 0], a[..., 1], a[..., 2], a[..., 3] > 0
    red = v & (r > g * 2.2) & (b >= g) & (g < 40)
    gold = v & (abs(r - 247) < 14) & (abs(g - 198) < 14) & (abs(b - 82) < 14)
    return red.sum() > 150 and gold.sum() > 8


def flat(cell, pal):
    rgb = cell[..., :3].astype(int)
    near = ((rgb[:, :, None, :] - pal[None, None]) ** 2 * np.array([3, 5, 2])).sum(axis=3).argmin(axis=2)
    return Image.fromarray(np.dstack([pal[near].astype("uint8"), cell[..., 3]]))


def write_sff(path, sprites):
    """SFF v2 with 32-bit PNG sprites: {(group, item): (RGBA image, (axis x, axis y))}"""
    n = len(sprites)
    nodes, data = b"", bytearray(b"\0" * 1024)  # one unused palette first
    for (g, i), (im, (ax, ay)) in sorted(sprites.items()):
        f = io.BytesIO()
        im.save(f, "PNG")
        d = struct.pack("<I", im.width * im.height * 4) + f.getvalue()
        nodes += struct.pack("<4H2hH2B2I2H", g, i, im.width, im.height, ax, ay, 0, 12, 32, len(data), len(d), 0, 0)
        data += d
    at_pal = 512 + len(nodes)
    at_data = at_pal + 16
    head = b"ElecbyteSpr\0" + bytes([0, 1, 0, 2]) + b"\0" * 20
    head += struct.pack("<8I", 512, n, at_pal, 1, at_data, len(data), at_data + len(data), 0)
    pal = struct.pack("<4H2I", 1, 1, 256, 0, 0, 1024)
    Path(path).write_bytes(head.ljust(512, b"\0") + nodes + pal + bytes(data))


def main():
    game = Path(sys.argv[1] if len(sys.argv) > 1 else "C:/Games/Ikemen_GO-2")
    king = game / "chars/King"
    dalva = Path(sys.argv[2]) if len(sys.argv) > 2 else game / "chars/Dalva"
    picks, sheets = {}, []
    for n in (1, 2):
        txt, sh = NINA / f"picks{'' if n == 1 else '-2'}.txt", LF / f"ikemen-set{'' if n == 1 else '-2'}/sheets.json"
        if txt.exists():
            picks.update(re.findall(r"^(\S+): (\d)", txt.read_text(encoding="utf-8"), re.M))
            sheets += [dict(s, src=LF / f"last-fare-ikemen-set-{n}/half", two=n == 2) for s in json.loads(sh.read_text())]
    # a frame drawn again in the second set replaces the first one
    heads = json.loads((LF / "ikemen-faces-2/heads.json").read_text())
    legs = guides().FULL_LEGS
    act = (king / "Palettes/Default.act").read_bytes()
    sprites = ikemen_sff.read(king / "Sprite.sff", act=act)

    jobs, names, scale = [], [], {}
    for s in sheets:
        if s["sheet"] in picks:
            for f in s["new"]:
                i, key = s["cells"].index(f), tuple(map(int, f.split("-")))
                path = sorted((s["src"] / s["sheet"]).glob("*_.png"))[int(picks[s["sheet"]]) - 1]
                h, head = heads.get(f), None
                if h and f"newface-{h['sheet']}" in picks:
                    tries = sorted((LF / f"last-fare-ikemen-faces-2/half/{h['sheet']}").glob("*_.png"))
                    head = (str(tries[int(picks[f"newface-{h['sheet']}"]) - 1]), h["cell"], h["box"])
                leg = None
                if s["sheet"] in legs and legs[s["sheet"]][i]:
                    k = 1024 / 596
                    leg = [(x * k - i % 2 * 512, y * k - i // 2 * 512) for x, y in legs[s["sheet"]][i]]
                jobs.append((str(path), i, s["turned"], head, leg))
                names.append(key)
                scale[key] = min(SCALE, 500 / sprites[key][0].width) if s["two"] else SCALE
    OUT.mkdir(parents=True, exist_ok=True)
    cache, stamp = OUT / "cells.npz", repr([(Path(j[0]).stat().st_mtime, *j) for j in jobs])
    old = np.load(cache) if cache.exists() else None
    if old is not None and str(old["stamp"]) == stamp:
        cells = list(old["cells"])
    else:
        with ProcessPoolExecutor(4) as pool:
            cells = list(pool.map(cut, jobs, chunksize=8))
        np.savez_compressed(cache, cells=np.stack(cells), stamp=stamp)
    pal = palette(cells)
    info, drawn, done = {}, set(), {}
    for key, c in zip(names, cells):
        kim, (ax, ay) = sprites[key]
        k = scale[key]
        im = flat(c, pal)
        # where King's ground point falls in the cell (see cell() in ikemen-guides.py)
        x = (512 - round(kim.width * k)) // 2 + ax * k
        y = (512 - round(kim.height * k)) // 2 + ay * k
        box = im.getbbox()
        im = im.crop(box)
        axis = (round(x - box[0]), round(y - box[1]))
        name = "{}-{}".format(*key)
        im.save(OUT / f"{name}.png")
        info[name] = {"axis": axis, "size": im.size, "scale": round(1 / k, 5)}
        done[key] = (im, axis)
        drawn.add(key)
    same = json.loads((NINA / "missing.json").read_text())["same"]
    for a, b in same.items():  # King's frames that show the same drawing twice
        a, b = tuple(map(int, a.split("-"))), tuple(map(int, b.split("-")))
        if b in done and a not in done:
            (_, ka), (_, kb), (im, axis), k = sprites[a], sprites[b], done[b], scale[b]
            done[a] = (im, (axis[0] + round((ka[0] - kb[0]) * k), axis[1] + round((ka[1] - kb[1]) * k)))
            scale[a] = k
            drawn.add(a)
    for f, new, k in list(reuse(sprites, done, scale)):
        done[f], scale[f] = new, k
        drawn.add(f)
    original = dict(sprites)
    done.update(portraits(sprites))
    sprites.update(done)
    (OUT / "sprites.json").write_text(json.dumps({"sprites": info}, indent=1), encoding="utf-8")

    stand_in = {tuple(map(int, f.split("-"))) for s in sheets if s["sheet"] not in picks for f in s["new"]}
    stand_in = sorted(k for k in stand_in if k not in drawn)
    left_out = [k for k, (im, _) in sprites.items() if k[0] < 8000 and k not in drawn and k not in stand_in and is_king(im)]  # 8000 up: effects
    (OUT / "left-out.json").write_text(json.dumps(left_out), encoding="utf-8")
    todo = stand_in + left_out
    with ProcessPoolExecutor(4) as pool:
        for key, im in zip(todo, pool.map(recoloured, [(sprites[k][0], "{}-{}".format(*k)) for k in todo], chunksize=16)):
            sprites[key] = (im, sprites[key][1])

    left = left_of_king(sprites, original)
    if left:
        sys.exit(f"King still shows in {left}; nothing written")
    if not dalva.exists():
        shutil.copytree(king, dalva)
        (dalva / "King.def").rename(dalva / "Dalva.def")
    write_sff(dalva / "Sprite.sff", sprites)
    text = (king / "Anim.air").read_bytes().decode("latin-1")

    def scaled(m):
        f = [v.strip() for v in m[1].split(",")]
        if (int(f[0]), int(f[1])) not in drawn:
            return m[0]
        k = f"{1 / scale[int(f[0]), int(f[1])]:.5f}"
        return ",".join((f + ["", ""])[:7] + [k, k]) + m[2]
    if (190, 6) in drawn:  # her entrance: the cap goes from her hand to her head, then she takes her stance
        enter = [(6, 24), (5, 6), (4, 7), (3, 7), (2, 6), (1, 5), (0, 34)]
        new = "[Begin Action 190]\r\n" + "".join(f"190,{i}, 0,0, {t}\r\n" for i, t in enter) + "0,0, 0,0, 2\r\n\r\n"
        text = re.sub(r"\[Begin Action 190\].*?(?=\r?\n[;\[])", lambda m: new, text, count=1, flags=re.S)
    text = re.sub(r"^([ \t]*-?\d+[ \t]*,[ \t]*-?\d+[ \t]*,[^;\r\n]*?)([ \t]*(?:;[^\r\n]*)?\r?)$", scaled, text, flags=re.M)
    (dalva / "Anim.air").write_bytes(text.encode("latin-1"))
    d = (king / "King.def").read_bytes().decode("latin-1")
    d = d.replace('"King"', '"Dalva"').replace('"Jmorphman"', '"Marco (on King by Jmorphman)"')
    (dalva / "Dalva.def").write_bytes(d.encode("latin-1"))
    print(f"{len(drawn)} drawings of Dalva, {len(stand_in)} stand-ins for rejected sheets, {len(left_out)} for poses left out, {len(sprites)} sprites, {len(pal)} colours -> {dalva}")


if __name__ == "__main__":
    main()
