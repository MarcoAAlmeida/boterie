"""Builds Dalva as an IKEMEN GO character from Marco's picked sheets, on a copy of King (runs locally).

1. Cuts the picked sheets (characters/nina/ikemen/picks.txt) into single drawings on a transparent
   background, brings them all to one 32-colour palette, and saves them with their ground point in
   studio/outputs/last-fare/dalva-sprites/ (sprites.json), for any other game too.
2. Copies King to chars/Dalva and writes a new Sprite.sff (King's sprites, with Dalva's drawings in
   place of his) and Anim.air (Dalva's drawings carry a scale of 1/3.7, so she has King's size and his hit
   boxes fit). Drawings without a pick use King's frame in Dalva's colours.

Usage: python -X utf8 studio/scripts/ikemen-build.py [game folder]     (default C:/Games/Ikemen_GO-2)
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
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
import ikemen_sff  # noqa: E402

LF = ROOT / "studio/outputs/last-fare"
SRC = LF / "last-fare-ikemen-set-1/half"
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


def cut(job):
    """One 512 px cell to a transparent drawing: the grey goes, also between arm and body; specks go too."""
    path, i, turned = job
    im = Image.open(path).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    c = im.crop((i % 2 * 512, i // 2 * 512, i % 2 * 512 + 512, i // 2 * 512 + 512))
    if turned:
        c = c.rotate(180)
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


def recoloured(im):
    return guides().recolour(im)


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
    king, dalva = game / "chars/King", game / "chars/Dalva"
    picks = dict(re.findall(r"^(\S+): (\d)", (NINA / "picks.txt").read_text(encoding="utf-8"), re.M))
    sheets = json.loads((LF / "ikemen-set/sheets.json").read_text())
    act = (king / "Palettes/Default.act").read_bytes()
    sprites = ikemen_sff.read(king / "Sprite.sff", act=act)

    jobs, names = [], []
    for s in sheets:
        if s["sheet"] in picks:
            for f in s["new"]:
                path = sorted((SRC / s["sheet"]).glob("*_.png"))[int(picks[s["sheet"]]) - 1]
                jobs.append((path, s["cells"].index(f), s["turned"]))
                names.append(tuple(map(int, f.split("-"))))
    OUT.mkdir(parents=True, exist_ok=True)
    cache, stamp = OUT / "cells.npz", repr([(str(p), p.stat().st_mtime, i, t) for p, i, t in jobs])
    old = np.load(cache) if cache.exists() else None
    if old is not None and str(old["stamp"]) == stamp:
        cells = list(old["cells"])
    else:
        with ProcessPoolExecutor(4) as pool:
            cells = list(pool.map(cut, jobs, chunksize=8))
        np.savez_compressed(cache, cells=np.stack(cells), stamp=stamp)
    pal = palette(cells)
    info, drawn = {}, set()
    for key, c in zip(names, cells):
        kim, (ax, ay) = sprites[key]
        im = flat(c, pal)
        # where King's ground point falls in the cell (see cell() in ikemen-guides.py)
        x = (512 - round(kim.width * SCALE)) // 2 + ax * SCALE
        y = (512 - round(kim.height * SCALE)) // 2 + ay * SCALE
        box = im.getbbox()
        im = im.crop(box)
        axis = (round(x - box[0]), round(y - box[1]))
        name = "{}-{}".format(*key)
        im.save(OUT / f"{name}.png")
        info[name] = {"axis": axis, "size": im.size}
        sprites[key] = (im, axis)
        drawn.add(key)
    (OUT / "sprites.json").write_text(json.dumps({"scale": round(1 / SCALE, 5), "sprites": info}, indent=1), encoding="utf-8")

    stand_in = [tuple(map(int, f.split("-"))) for s in sheets if s["sheet"] not in picks for f in s["new"]]
    left_out = [k for k, (im, _) in sprites.items() if k[0] < 8000 and k not in drawn and k not in stand_in and is_king(im)]  # 8000 up: effects
    (OUT / "left-out.json").write_text(json.dumps(left_out), encoding="utf-8")
    todo = stand_in + left_out
    with ProcessPoolExecutor(4) as pool:
        for key, im in zip(todo, pool.map(recoloured, [sprites[k][0] for k in todo], chunksize=16)):
            sprites[key] = (im, sprites[key][1])

    if not dalva.exists():
        shutil.copytree(king, dalva)
        (dalva / "King.def").rename(dalva / "Dalva.def")
    write_sff(dalva / "Sprite.sff", sprites)
    text, k = (king / "Anim.air").read_bytes().decode("latin-1"), f"{1 / SCALE:.5f}"

    def scaled(m):
        f = [v.strip() for v in m[1].split(",")]
        if (int(f[0]), int(f[1])) not in drawn:
            return m[0]
        return ",".join((f + ["", ""])[:7] + [k, k]) + m[2]
    text = re.sub(r"^([ \t]*-?\d+[ \t]*,[ \t]*-?\d+[ \t]*,[^;\r\n]*?)([ \t]*(?:;[^\r\n]*)?\r?)$", scaled, text, flags=re.M)
    (dalva / "Anim.air").write_bytes(text.encode("latin-1"))
    d = (king / "King.def").read_bytes().decode("latin-1")
    d = d.replace('"King"', '"Dalva"').replace('"Jmorphman"', '"Marco (on King by Jmorphman)"')
    (dalva / "Dalva.def").write_bytes(d.encode("latin-1"))
    print(f"{len(drawn)} drawings of Dalva, {len(stand_in)} stand-ins for rejected sheets, {len(left_out)} for poses left out, {len(sprites)} sprites, {len(pal)} colours -> {dalva}")


if __name__ == "__main__":
    main()
