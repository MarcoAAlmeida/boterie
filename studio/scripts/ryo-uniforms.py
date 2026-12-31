"""Gives Ryo his oxblood and black uniforms in Pulp Fight, beside the white one. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ryo-uniforms.py sheets <folder>   draws every body picture in both colours, to look at
       python -X utf8 studio/scripts/ryo-uniforms.py build             writes them into the game's chars/Ryo
Run build again after ryo-build.py, which writes a Ryo with the white uniform only.

His drawings are full colour, so a palette can't change them. Each uniform is a second set of the drawings in the same
sprite file, at group + 20000 (oxblood) or + 30000 (black). Ryo.cns lists them as RemapPresets, and state 5900 puts the
chosen one on at the start of each round. The menus don't run his code, so Ryo.air has the two moves they show in each
uniform. A picture used in several places is stored once.
"""
import hashlib
import io
import json
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from PIL import ImageFilter as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RYO = ROOT.parent / "pulp-fight/game/chars/Ryo"
UNIFORMS = {"oxblood": (20000, ((34, 8, 10), (150, 58, 52))), "black": (30000, ((4, 4, 6), (48, 48, 52)))}
MENU_MOVES = (0, 181)  # standing, and chosen: data/ikemen1/system.def, face.anim and face.done.anim
JOKES = {7688, 7689, 9021, 19030}  # left out of the game by ryo-build.py
BONES = (9010, 1)  # the skeleton of an electric shock stays white
SLITS = {(235, 3), (356, 3), (5130, 0)}  # trousers seen between the tails of the sash, too dark for the general rule
NL = "\r\n"
MARK = "; His uniforms, written by boterie's ryo-uniforms.py: white drawing = dyed drawing"


def recolour(im,*hues,slits=False):
    """Finds the cloth (shirt, trousers, towel, wraps) and dyes it from dark to light, keeping the folds: one picture per hue."""
    a=np.asarray(im.convert('RGBA')).astype(float); rgb=a[...,:3]; mx=rgb.max(-1); mn=rgb.min(-1)
    sat=(mx-mn)/np.maximum(mx,1); on=a[...,3]>40
    pic=lambda x: Image.fromarray((x*255).astype('uint8'))
    loose=np.asarray(pic(on&(sat<.42)&(mx>75)).filter(F.MedianFilter(3)))>0
    sure=np.asarray(pic(on&(sat<.36)&(mx>90)&((rgb[...,0]-rgb[...,1])<.09*mx)).filter(F.MedianFilter(9)))>0
    # small bits of cloth (towel tips, wraps, the gap in the sash knot): only the palest, least red pixels may start one
    sure|=np.asarray(pic(on&(sat<.3)&(mx>120)&((rgb[...,0]-rgb[...,1])<.065*mx)).filter(F.MedianFilter(3)))>0
    for _ in range(60):
        grown=(np.asarray(pic(sure).filter(F.MaxFilter(3)))>0)&loose
        if (grown==(sure&loose)).all(): break
        sure=grown
    # a small patch with skin all round it is light on his skin, not cloth; a wrist wrap is bigger than a fingernail and greyer than a shine
    skin=on&(sat>=.42)&(mx>110)
    left=pic(sure).copy(); keep=sure.copy()
    while True:
        px=np.argwhere(np.asarray(left)==255)
        if not len(px): break
        ImageDraw.floodfill(left,(int(px[0][1]),int(px[0][0])),128)
        one=np.asarray(left)==128
        left.paste(0,mask=pic(one))
        if one.sum()<on.sum()*.01 and (one.sum()<100 or np.median(sat[one])>.25):
            y0,x0=np.maximum(np.argwhere(one).min(0)-6,0); y1,x1=np.argwhere(one).max(0)+7
            cut=one[y0:y1,x0:x1]; ring=(np.asarray(pic(cut).filter(F.MaxFilter(9)))>0)&~cut
            if (skin[y0:y1,x0:x1]&ring).sum()>.6*ring.sum(): keep&=~one
    sure=keep
    if slits:
        left=pic(on&(sat<.55)&(mx>110)&~sure).filter(F.MedianFilter(3)); black=on&(mx<75)
        while True:
            px=np.argwhere(np.asarray(left)==255)
            if not len(px): break
            ImageDraw.floodfill(left,(int(px[0][1]),int(px[0][0])),128)
            one=np.asarray(left)==128
            left.paste(0,mask=pic(one))
            ring=(np.asarray(pic(one).filter(F.MaxFilter(5)))>0)&~one
            if one.sum()>60 and (ring&skin).sum()<.05*ring.sum() and (ring&(black|sure)).sum()>.6*ring.sum(): sure|=one
    m=pic(sure).filter(F.MedianFilter(3))
    lum=(rgb@[.3,.59,.11])/255
    t=np.clip((lum-.2)/.75,0,1)[...,None]
    soft=(np.asarray(m.filter(F.GaussianBlur(.8)))/255.)[...,None]
    out=[]
    for hue in hues:
        dark,light=np.array(hue[0]),np.array(hue[1])
        dyed=rgb*(1-soft)+(dark*(1-t)+light*t)*soft
        out.append(Image.fromarray(np.dstack([dyed,a[...,3]]).clip(0,255).astype('uint8'),'RGBA'))
    return out


def body():
    """Every picture of his body, from the lists ryo-build.py uses"""
    drawn = json.loads((ROOT / "studio/outputs/last-fare/ryo-build/frames.json").read_text("utf-8"))
    plan = json.loads((ROOT / "studio/characters/ryo/ikemen/full-run.json").read_text("utf-8"))
    keys = {tuple(map(int, k.split("-"))) for k in [*drawn, *plan["reuse"]]}
    return sorted(k for k in keys if k[0] not in JOKES and k != BONES)


def dye(item):
    im, slits = item
    out = []
    for p in recolour(im, *(hue for _, hue in UNIFORMS.values()), slits=slits):
        f = io.BytesIO()
        p.save(f, "PNG")
        out.append(f.getvalue())
    return out


def dyed(sprites):
    """{key: name of its picture}, {name: (white picture, [the PNG of each uniform])}"""
    name, pics, slits = {}, {}, set()
    for k in body():
        im = sprites[k][0]
        name[k] = hashlib.sha256(repr(im.size).encode() + im.tobytes()).hexdigest()
        pics.setdefault(name[k], im)
        if k in SLITS:
            slits.add(name[k])
    with ProcessPoolExecutor(6) as pool:
        done = list(pool.map(dye, [(im, n in slits) for n, im in pics.items()], chunksize=8))
    return name, {n: (im, d) for (n, im), d in zip(pics.items(), done)}


def sheets(folder):
    folder.mkdir(parents=True, exist_ok=True)
    name, pics = dyed(ikemen_sff.read(RYO / "Ryo.sff"))
    first = {}
    for k, n in name.items():
        first.setdefault(n, k)
    items = [(k, *pics[n]) for n, k in first.items()]
    cols, rows, w, h = 10, 3, 190, 200
    for at in range(0, len(items), cols * rows):
        sheet = Image.new("RGB", (cols * w, rows * (h * 3 + 14)), (95, 105, 125))
        d = ImageDraw.Draw(sheet)
        for n, (k, im, pngs) in enumerate(items[at:at + cols * rows]):
            x, y = n % cols * w, n // cols * (h * 3 + 14)
            d.text((x + 4, y), f"{k[0]},{k[1]}", fill="white")
            for j, p in enumerate([im, *(Image.open(io.BytesIO(b)) for b in pngs)]):
                p = p.copy()
                p.thumbnail((w - 4, h - 4))
                sheet.paste(p, (x, y + 14 + j * h), p)
        sheet.save(folder / f"sheet-{at // (cols * rows):02}.png")
    print(len(name), "body pictures,", len(items), "different ->", folder)


def write_sff(path, name, pics):
    """The same file with the uniforms added. The white drawings and the effects keep their exact bytes; equal pictures are stored once."""
    b = path.read_bytes()
    so, sn, po, _, lo, _, to, _ = struct.unpack_from("<8I", b, 36)
    rows = [list(struct.unpack_from("<4H2hH2B2I2H", b, so + 28 * k)) for k in range(sn)]
    items = []  # group, item, w, h, x, y, format, depth, data
    white = {}
    for r in rows:
        own = r
        while own[10] == 0:
            own = rows[own[6]]
        if r[0] >= 20000:
            continue  # uniforms of an earlier build
        at = (to if own[12] & 1 else lo) + own[9]
        white[r[0], r[1]] = [r[0], r[1], own[2], own[3], r[4], r[5], own[7], own[8], b[at:at + own[10]]]
    items = [white[k] for k in sorted(white)]
    for n, (add, _) in enumerate(UNIFORMS.values()):
        for k, pic in name.items():
            w = white[k]
            items.append([k[0] + add, k[1], *w[2:6], 12, 32, struct.pack("<I", w[2] * w[3] * 4) + pics[pic][1][n]])
    colours = len(UNIFORMS) + 1  # the select screen offers one colour per palette
    data, nodes, stored = bytearray(b[lo:lo + 1024] * colours), b"", {}
    for i, (g, it, w, h, x, y, kind, depth, d) in enumerate(items):
        link = stored.setdefault(hashlib.sha256(d).digest(), i)
        nodes += struct.pack("<4H2hH2B2I2H", g, it, w, h, x, y, link if link < i else 0, kind, depth, len(data) if link == i else 0, len(d) if link == i else 0, 0, 0)
        if link == i:
            data += d
    at_pal = 512 + len(nodes)
    at_data = at_pal + 16 * colours
    head = b[:36] + struct.pack("<8I", 512, len(items), at_pal, colours, at_data, len(data), at_data + len(data), 0)
    new = path.with_suffix(".new")
    new.write_bytes(head.ljust(512, b"\0") + nodes + b"".join(struct.pack("<4H2I", 1, i + 1, 256, i, 1024 * i, 1024) for i in range(colours)) + bytes(data))
    new.replace(path)
    return len(items), len(stored)


def once(text, pattern, new):
    text, n = re.subn(pattern, lambda _: new, text, flags=re.M)
    if n != 1:
        sys.exit(f"{n} places for {pattern}")
    return text


def menu_moves(air, body):
    """The moves the menus show, in the other uniforms. Presets work only in a match; the game's uniforms.lua plays these."""
    out = []
    for add, _ in UNIFORMS.values():
        for move in MENU_MOVES:
            frames = re.search(rf"^\[Begin Action {move}\][^\n]*\n(?s:(.*?))(?=^\[|\Z)", air, re.M)[1]
            out += ["", f"[Begin Action {move + add}]"]
            for line in frames.splitlines():
                if m := re.match(r"(\d+),(\d+)(,.*)", line):
                    g, i = int(m[1]), int(m[2])
                    out.append(f"{g + add * ((g, i) in body)},{i}{m[3]}")
                elif line.strip().lower() == "loopstart":
                    out.append(line)
    return NL.join(out) + NL


def code(name):
    f = RYO / "Ryo.def"
    s = f.read_bytes().decode("latin-1")
    s = re.sub(r"\[Palette Keymap\](?s:.*?)(?=^\[Statedef 5900\])", "", s, flags=re.M)
    s = re.sub(r"\[State 5900, Uniform\](?s:.*?)(?=^\[State 5900, Mode Var\])", "", s, flags=re.M)
    n = len(UNIFORMS) + 1
    s = once(s, r"^pal\.defaults = [\d,]+", "pal.defaults = " + ",".join(str(i + 1) for i in range(n)))
    keys = ["[Palette Keymap]", "; 1 white, 2 oxblood, 3 black"]
    keys += [f"{b}{t} = {i % n + 1}" for t in ("", "2") for i, b in enumerate("abcxyz")]
    s = once(s, r"^\[Statedef 5900\]", NL.join([*keys, "", "[Statedef 5900]"]))
    wear = [l for i, u in enumerate(UNIFORMS) for l in ("[State 5900, Uniform]", "type = remapsprite", f"trigger1 = palno = {i + 2}", f'preset = "{u}"', "")]
    s = once(s, r"^\[State 5900, Mode Var\]", NL.join([*wear, "[State 5900, Mode Var]"]))
    f.write_bytes(s.encode("latin-1"))
    # the engine reads the presets from the file with his constants, not from Ryo.def
    f = RYO / "Ryo.cns"
    s = f.read_bytes().decode("latin-1").split(MARK)[0].rstrip()
    sets = [l for u, (add, _) in UNIFORMS.items() for l in ("", f"[RemapPreset {u}]", *(f"{g},{i} = {g + add},{i}" for g, i in name))]
    f.write_bytes((s + NL * 2 + MARK + NL.join(sets) + NL).encode("latin-1"))
    f = RYO / "Ryo.air"
    s = f.read_bytes().decode("utf-8").split(MARK)[0].rstrip()
    f.write_bytes((s + NL * 2 + MARK + menu_moves(s, set(name))).encode("utf-8"))
    # an effect asked for palette 7; all were the same, and there are only as many as uniforms now
    f = RYO / "states/ryuhelper.st"
    s = f.read_bytes().decode("latin-1")
    if "dest = 1, 7" in s:
        f.write_bytes(once(s, r"^dest = 1, 7", "dest = 1, 1").encode("latin-1"))


def build():
    name, pics = dyed(ikemen_sff.read(RYO / "Ryo.sff"))
    n, stored = write_sff(RYO / "Ryo.sff", name, pics)
    code(name)
    print(f"{len(name)} body pictures in {len(UNIFORMS)} more uniforms; {n} sprites, {stored} stored, {(RYO / 'Ryo.sff').stat().st_size >> 20} MB")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "sheets":
        sheets(Path(sys.argv[2]))
    elif sys.argv[1:] == ["build"]:
        build()
    else:
        sys.exit(__doc__)
