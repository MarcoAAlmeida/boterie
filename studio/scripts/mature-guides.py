"""Mature's frames recoloured as Estela in her split dress, smooth instead of pixelated. Runs locally, no GPU.

Usage: python studio/scripts/mature-guides.py C:/Games/Pulp-Fight/chars/cvsmature
Writes studio/outputs/last-fare/mature-guides-2/<move>.png (2x2 sheets) and <move>-one.png (one frame, large).
Also, for the players on the review page (feedback-page.py): <move>-mature.png (her own pixels, same layout),
<move>-full.png (every frame of the move, in a strip),
<move>-frames.png (the same frames as numbered stills) and <move>.anim.json (where each frame goes, and for how long).
Her palette keeps the body parts in separate slots (seen by painting each slot its own colour): 14, 17, 18 legs;
4 skirt lining; 1, 2, 20, 21 waistcoat; 3, 5, 6, 7, 23, 24 sleeves, skirt and boots; 9 to 16 head and hands.
"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "jaime/research/ikemen"))
import ikemen_sff  # noqa: E402
from character import Character  # noqa: E402

OUT = ROOT / "studio/outputs/last-fare/mature-guides-2"
BG = (200, 200, 200)
MOVES = {"stand": [(0, 5), (0, 0), (0, 2), (0, 4)], "slash": [(210, 1), (210, 2), (210, 4), (210, 6)],
         "kick": [(250, 1), (250, 2), (250, 3), (250, 4)], "kick-a": [(250, 0), (250, 1), (250, 2), (250, 3)],
         "kick-b": [(250, 4), (250, 5), (250, 6), (220, 12)], "fall": [(5030, 10), (5030, 20), (5030, 40), (5040, 10)]}
ACTION = {"stand": 0, "slash": 210, "kick": 250, "kick-a": 250, "kick-b": 250}  # the fall is made of several animations: no full move for it
ONE = {"stand": (0, 5), "slash": (210, 4), "kick": (250, 3), "fall": (5030, 40)}
SLOTS = b"".join(bytes((255 - i, i, 0)) for i in range(256))  # every slot its own colour: green = the slot number
CLOTH = {4: .3, 5: .42, 24: .42, 23: .55, 6: .62, 3: .8, 7: 1.0, 22: .8, 1: .7, 2: .85, 21: .92, 20: 1.1}
PETROL, GOLD, SKIN = np.array((20, 118, 138)), np.array((236, 188, 84)), np.array((240, 196, 160))


def slots(folder, keys):
    act = b"".join(SLOTS[c:c + 3] for c in range(765, -1, -3))
    sprites = ikemen_sff.read(folder / "cvsmature.sff", set(keys), act)
    return {k: np.where(np.array(im)[..., 3] > 0, np.array(im)[..., 1], 0) for k, (im, _) in sprites.items()}


def blobs(mask):
    seen = np.zeros_like(mask)
    for y, x in zip(*np.nonzero(mask)):
        if seen[y, x]:
            continue
        q, out = deque([(y, x)]), []
        seen[y, x] = True
        while q:
            cy, cx = q.popleft()
            out.append((cy, cx))
            for ny in range(max(0, cy - 1), min(mask.shape[0], cy + 2)):
                for nx in range(max(0, cx - 1), min(mask.shape[1], cx + 2)):
                    if mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
        yield out


def recolour(s):
    out = np.zeros((*s.shape, 4), np.uint8)
    out[s > 0, 3] = 255
    flesh = (s >= 8) & (s <= 19)
    parts = sorted(blobs(flesh), key=len, reverse=True)
    hairy = lambda b: sum(s[p] in (11, 15) for p in b)  # noqa: E731
    legs = [b for b in parts if len(b) > 25 and sum(s[p] in (14, 17, 18) for p in b) > .6 * len(b)]
    head = max((b for b in parts if b not in legs), key=hairy, default=[])
    dist = np.full(s.shape, 9999)
    q = deque(head)
    for p in head:
        dist[p] = 0
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < s.shape[0] and 0 <= nx < s.shape[1] and s[ny, nx] and dist[ny, nx] > dist[y, x] + 1:
                dist[ny, nx] = dist[y, x] + 1
                q.append((ny, nx))
    # greys that the dress doesn't reach through cloth are boots
    cloth = np.isin(s, list(CLOTH))
    dress = set(max(blobs(cloth), key=len))
    for b in blobs(cloth):  # sleeves cut off by a hand or the hair are near the head
        if min(dist[q] for q in b) < .55 * max(d for d in dist[s > 0] if d < 9999):
            dress |= set(b)
    far = max(d for d in dist[s > 0] if d < 9999)
    for y, x in zip(*np.nonzero(s)):
        k = s[y, x]
        if k == 4 and (y, x) in dress:
            c = (8, 40, 50)
        elif k in CLOTH or k == 4:
            c = np.array((22, 22, 26)) * (.6 + .9 * CLOTH[k]) if dist[y, x] > .86 * far or (y, x) not in dress else PETROL * CLOTH[k]
        else:
            c = SKIN * {9: 1.05, 10: 1, 12: .85, 13: .95}.get(k, .72)
        out[y, x, :3] = np.clip(c, 0, 255)
    for b in legs:
        for p in b:
            out[p][:3] = {14: (92, 74, 72), 17: (58, 46, 48), 18: (34, 28, 32)}.get(s[p], (112, 92, 88))
    for p in head:
        if s[p] in (11, 15, 14, 17, 18):
            out[p][:3] = GOLD * {11: .72, 15: .88}.get(s[p], .55)
        elif s[p] == 10:
            out[p][:3] = (246, 206, 128)
    return Image.fromarray(out)


def scale2x(a):
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
    c, up, dn, lf, rt = p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
    eq = lambda u, v: (u == v).all(-1, keepdims=True)  # noqa: E731
    out = np.repeat(np.repeat(a, 2, 0), 2, 1)
    ok = ~eq(up, dn) & ~eq(lf, rt)
    for dy, dx, v, h in ((0, 0, up, lf), (0, 1, up, rt), (1, 0, dn, lf), (1, 1, dn, rt)):
        out[dy::2, dx::2] = np.where(ok & eq(v, h), v, c)
    return out


def smooth(im, scale):
    a = np.array(im)
    a[a[..., 3] == 0] = (*BG, 0)
    for _ in range(3):
        a = scale2x(a)
    big = Image.fromarray(a)
    flat = Image.new("RGB", (big.width + 64, big.height + 64), BG)
    flat.paste(big, (32, 32), big)
    flat = flat.filter(ImageFilter.ModeFilter(7)).filter(ImageFilter.GaussianBlur(3))
    return flat.resize((round(flat.width * scale / 8), round(flat.height * scale / 8)), Image.LANCZOS)


def players(folder, move, frames, scale):
    """Her own frames in the sheet's layout, the full move, and the data that lines them all up on her axis"""
    c = Character(folder)
    full = c.actions[ACTION[move]] if move in ACTION else []
    sprites = ikemen_sff.read(folder / "cvsmature.sff", {*frames, *(f["sprite"] for f in full)}, (folder / "act004.act").read_bytes())
    big = lambda im: im.resize((im.width * 4, im.height * 4), Image.NEAREST).resize(  # noqa: E731
        (max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    boxes = []  # each frame around her axis
    for k, off in [(k, (0, 0)) for k in frames] + [(f["sprite"], f["offset"]) for f in full]:
        im, (ax, ay) = sprites[k]
        boxes.append((off[0] - ax, off[1] - ay, off[0] - ax + im.width, off[1] - ay + im.height))
    left, top = min(b[0] for b in boxes) - 4, min(b[1] for b in boxes) - 4
    w, h = (round(v * scale) for v in (max(b[2] for b in boxes) + 4 - left, max(b[3] for b in boxes) + 4 - top))
    sheet, cells = Image.new("RGB", (1024, 1024), BG), []
    ticks = [12] * len(frames)
    if full:  # each of the four stays until the next one starts
        starts, t = {}, 0
        for f in full:
            starts.setdefault(f["sprite"], t)
            t += max(1, f["ticks"])
        begin = [starts[k] for k in frames]
        ticks = [b - a for a, b in zip(begin, [*begin[1:], t])]
        ticks[0] += begin[0]  # as long as the full move, so both loop together
    for i, k in enumerate(frames):
        im = sprites[k][0]
        pic = big(im)
        x, y = 256 - pic.width // 2, 256 - pic.height // 2
        sheet.paste(pic, (i % 2 * 512 + x, i // 2 * 512 + y), pic)
        cells.append({"dx": round((boxes[i][0] - left) * scale) - x, "dy": round((boxes[i][1] - top) * scale) - y, "ticks": ticks[i]})
    sheet.save(OUT / f"{move}-mature.png")
    if full:
        strip = Image.new("RGB", (w * len(full), h), BG)
        for i, (f, b) in enumerate(zip(full, boxes[len(frames):])):
            pic = big(sprites[f["sprite"]][0])
            strip.paste(pic, (i * w + round((b[0] - left) * scale), round((b[1] - top) * scale)), pic)
        strip.save(OUT / f"{move}-full.png")
        cols = 3
        still = Image.new("RGB", (cols * w, -(-len(full) // cols) * h), BG)
        for i, f in enumerate(full):
            x, y = i % cols * w, i // cols * h
            still.paste(strip.crop((i * w, 0, (i + 1) * w, h)), (x, y))
            used = f["sprite"] in frames  # one of the four on the sheet: say which
            ImageDraw.Draw(still).text((x + 12, y + 8), f"{i + 1}" + (f"  = frame {frames.index(f['sprite']) + 1}" if used else ""),
                                       fill=(170, 0, 0) if used else (90, 90, 90), font_size=34)
        still.save(OUT / f"{move}-frames.png")
    (OUT / f"{move}.anim.json").write_text(json.dumps({"w": w, "h": h, "cells": cells, "own": f"{move}-mature.png",
        "full": f"{move}-full.png" if full else "", "stills": f"{move}-frames.png" if full else "", "fullTicks": [max(1, f["ticks"]) for f in full]}) + "\n", encoding="utf-8")


def main():
    raw = slots(Path(sys.argv[1]), [k for f in MOVES.values() for k in f])
    est = {k: recolour(s) for k, s in raw.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    for move, frames in MOVES.items():
        scale = min(4.2, *(470 / max(est[k].size) for k in frames))
        players(Path(sys.argv[1]), move, frames, scale)
        sheet = Image.new("RGB", (1024, 1024), BG)
        for i, k in enumerate(frames):
            im = smooth(est[k], scale)
            sheet.paste(im, (i % 2 * 512 + (512 - im.width) // 2, i // 2 * 512 + (512 - im.height) // 2))
        sheet.save(OUT / f"{move}.png")
        if move not in ONE:
            continue
        im = smooth(est[ONE[move]], 920 / max(est[ONE[move]].size))
        one = Image.new("RGB", (1024, 1024), BG)
        one.paste(im, ((1024 - im.width) // 2, (1024 - im.height) // 2))
        one.save(OUT / f"{move}-one.png")
        im = ikemen_sff.read(Path(sys.argv[1]) / "cvsmature.sff", {ONE[move]}, (Path(sys.argv[1]) / "act004.act").read_bytes())[ONE[move]][0]
        k = 920 / max(im.size)
        im = im.resize((im.width * 6, im.height * 6), Image.NEAREST).resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        own = Image.new("RGB", (1024, 1024), BG)
        own.paste(im, ((1024 - im.width) // 2, (1024 - im.height) // 2), im)
        own.save(OUT / f"{move}-one-mature.png")
        (OUT / f"{move}-one.anim.json").write_text(json.dumps({"cells": [], "own": f"{move}-one-mature.png", "full": "", "stills": ""}) + "\n", encoding="utf-8")
    print("guides ->", OUT)


if __name__ == "__main__":
    main()
