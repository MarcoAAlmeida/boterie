"""King's frames in Dalva's colours, alone or as 2x2 sheets of consecutive frames. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-guides.py         the six test poses (after ikemen-shots.py)
       python studio/scripts/ikemen-guides.py --all   every drawing in shots.json, all at one scale, in
       studio/outputs/last-fare/ikemen-set/ with sheets.json (which drawing is in which cell, and turned or not)
King's waistcoat, trousers and gloves share one red, so a model can't tell them apart. Here each red pixel goes to
the jacket or the trousers by its distance from the head, measured through the drawing, up to just below the gold belt.
Writes studio/outputs/last-fare/ikemen-guides-2/ and studio/batches/last-fare-ikemen-poses-4*.json.
"""
import json
import re
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
KING = ROOT / "studio/outputs/last-fare/ikemen-king"
OUT = ROOT / "studio/outputs/last-fare/ikemen-guides-2"
BG = (200, 200, 200)
# pose: (frames of the sheet, which of them is the test pose, turn upside down?, which way she faces)
POSES = {
    "kick": (["250-0", "250-1", "250-2", "250-3"], 1, False,
             "She is seen from the side, turned to the right, her head in profile looking right, not at the viewer. Her near leg stands on the ground; the far leg kicks."),
    "tornado": (["1300-7", "1300-8", "1300-9", "1300-10"], 1, False,
                "She spins in the air. Seen from behind: we see the plain back of her jacket, no buttons, and her head in profile looking left."),
    "lying": (["5040-20", "5040-1", "5040-2", "5040-10"], 1, False,
              "She falls flat on her back: chest and face point up to the sky, her head hangs back at the left."),
    "handstand": (["1200-2", "1200-3", "1200-4", "1200-5"], 1, True,
                  "Seen from behind: we see the plain back of her jacket, no buttons; both arms straight, hands together; head in profile."),
    "headfall": (["5030-40", "5030-50", "5030-20", "5030-10"], 1, True,
                 "Seen from behind: we see the plain back of her jacket, no buttons; arms at her sides; head in profile looking right."),
    "flip": (["42-2", "42-3", "42-4", "42-5"], 1, True,
             "Seen from behind and a little from the side: we see the back of her jacket; head turned away to the left."),
}
RED = {(115, 0, 33), (148, 0, 49), (198, 16, 66), (82, 0, 0), (49, 0, 0)}


def near(px, *cols, d=30):
    return any(max(abs(int(a) - b) for a, b in zip(px, c)) <= d for c in cols)


# Frames where a leg passes close to her head or the jacket has no visible end, so the usual rule paints a leg as
# jacket (or the trousers down to the thighs). The legs are outlined by hand, in pixels of King's sprite.
LEGS = {
    "3110-3": [[(10, 0), (28, 0), (46, 18), (65, 45), (65, 119), (45, 119), (42, 48), (42, 38), (36, 27), (28, 15), (10, 10)]],
    "3110-4": [[(4, 0), (16, 0), (40, 20), (61, 42), (74, 112), (58, 112), (42, 55), (42, 40), (38, 32), (32, 24), (20, 18), (4, 14)]],
    "3110-5": [[(0, 0), (14, 0), (34, 20), (58, 28), (60, 40), (86, 80), (86, 95), (76, 95), (45, 52), (39, 46), (39, 33), (32, 30),
                (22, 20), (0, 13)]],
    "3110-7": [[(0, 8), (95, 0), (95, 19), (78, 37), (69, 35), (68, 24), (56, 24), (55, 30), (40, 32), (30, 31), (0, 28)]],
    "3110-8": [[(36, 0), (58, 0), (62, 28), (52, 42), (44, 47), (36, 56), (16, 89), (0, 89), (0, 68), (28, 45), (32, 34), (48, 27),
                (48, 18), (36, 12)]],
    "240-3": [[(16, 37), (30, 31), (93, 16), (93, 45), (40, 48), (30, 80), (10, 103), (0, 103), (0, 80), (18, 60)]],
    "240-4": [[(15, 39), (93, 28), (93, 50), (40, 52), (40, 80), (14, 105), (0, 105), (0, 85), (20, 70), (20, 50), (15, 48)]],
    "1231-11": [[(0, 15), (20, 15), (20, 32), (0, 32)], [(40, 37), (52, 34), (60, 27), (64, 28), (64, 97), (36, 97), (36, 60), (41, 47)]],
    "1201-9": [[(24, 38), (30, 32), (89, 8), (89, 28), (42, 46), (38, 108), (20, 108)]],
    "1201-10": [[(21, 37), (28, 30), (31, 25), (75, 2), (75, 20), (38, 42), (36, 102), (18, 102)]],
    "458-3": [[(66, 15), (146, 15), (146, 58), (66, 58)]],
    "458-4": [[(53, 10), (132, 10), (132, 54), (53, 54)]],
    "458-5": [[(45, 10), (122, 10), (122, 51), (45, 51)]],
    "458-6": [[(44, 5), (58, 5), (60, 14), (109, 14), (109, 42), (30, 42), (32, 38), (42, 30)]],
}


def recolour(im, name=""):
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
    legs = LEGS.get(name)
    if re.fullmatch("190-[0-4]", name):  # the entrance: her belt is 70 px above the ground in all of them
        legs = [[(12, h - 69), (w, h - 71), (w, h), (0, h), (0, h - 22), (12, h - 24)]]
    if legs:
        shape = Image.new("1", (w, h))
        for poly in legs:
            ImageDraw.Draw(shape).polygon(poly, fill=1)
        legs = np.array(shape)
    kind = np.full((h, w), " ", dtype="<U1")
    for y, x in zip(*np.nonzero(a[..., 3])):
        p = tuple(int(v) for v in a[y, x, :3])
        r, g, b = p
        if r > g * 2.2 and b >= g and g < 40:
            kind[y, x] = "r"
        elif abs(r - g) < 40 and b >= g - 5:
            kind[y, x] = "w"  # sleeves, shoe tops
        elif near(p, (247, 198, 82), (208, 142, 68), (174, 108, 48), (250, 240, 184), (247, 222, 152), (128, 68, 36), d=14):
            kind[y, x] = "h"  # hair or belt
        elif near(p, (181, 82, 49), (132, 49, 0), (75, 28, 0), (214, 132, 82), d=14):
            kind[y, x] = "o"  # soles, dark skin
        else:
            kind[y, x] = "s"
    # gold blobs: the biggest is hair, others are belt
    seen, blobs = set(), []
    for y, x in zip(*np.nonzero(kind == "h")):
        if (y, x) in seen:
            continue
        q, blob = deque([(y, x)]), []
        seen.add((y, x))
        while q:
            cy, cx = q.popleft()
            blob.append((cy, cx))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    n = (cy + dy, cx + dx)
                    if 0 <= n[0] < h and 0 <= n[1] < w and n not in seen and kind[n] == "h":
                        seen.add(n)
                        q.append(n)
        blobs.append(blob)
    blobs.sort(key=len, reverse=True)
    hair = blobs[0] if blobs else []
    dh = lambda p: min((abs(p[0] - q[0]) + abs(p[1] - q[1]) for q in hair[::4]), default=0)
    far = max((dh(p) for p in zip(*np.nonzero(a[..., 3]))), default=1)
    belt = [p for b in blobs[1:] if len(b) >= 4 and 0.15 * far < dh(b[0]) < 0.6 * far for p in b]
    for b in blobs[1:]:
        if dh(b[0]) >= 0.6 * far:  # gold far from the head: a sole
            for p in b:
                kind[p] = "o"
    for p in belt:
        kind[p] = "b"
    # shoes: white pixels far from the hair, touching sole colours
    sole = [(y, x) for y, x in zip(*np.nonzero(kind == "o"))]
    whites = {(y, x) for y, x in zip(*np.nonzero(kind == "w"))}
    shoes = [p for p in whites if any(abs(p[0] - s[0]) + abs(p[1] - s[1]) <= 6 for s in sole)]
    shoes = [p for p in shoes if dh(p) > far * 0.55]

    def walk(starts, wall="b"):
        dist = np.full((h, w), 9999)
        q = deque()
        for p in starts:
            dist[p] = 0
            q.append(p)
        while q:
            cy, cx = q.popleft()
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                n = (cy + dy, cx + dx)
                if 0 <= n[0] < h and 0 <= n[1] < w and a[n][3] and kind[n] != wall and dist[n] > dist[cy, cx] + 1:
                    dist[n] = dist[cy, cx] + 1
                    q.append(n)
        return dist

    free = walk(hair, wall="")
    whole = max(d for d in free[a[..., 3] > 0] if d < 9999)
    # the jacket ends a little below the belt; without a visible belt, at the usual share of the body
    top = min(np.median([free[p] for p in belt]) * 1.12 if belt else 9999, whole * 0.36)
    out = a.copy()
    lum = lambda p: (0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]) / 255
    shoe = set(shoes)
    for y, x in zip(*np.nonzero(a[..., 3])):
        k, p = kind[y, x], a[y, x, :3].astype(int)
        v = lum(p)
        if legs is not None and legs[y, x] and k in ("wosbh" if name.startswith("3110") else "wos"):
            c = (18, 18, 22)  # her shoes
        elif k == "h":
            c = (20 + 60 * v, 20 + 60 * v, 30 + 70 * v)
        elif k == "b":
            c = (235, 196, 18)  # no belt on her jacket: one flat yellow
        elif (k == "w" and (y, x) not in shoe):
            c = tuple(np.array((255, 214, 20)) * (0.45 + 0.6 * v))
        elif k == "w" or (k == "o" and dh((y, x)) > far * 0.55):
            c = (18, 18, 22)
        elif k == "r":
            jacket = free[y, x] <= top if legs is None else not legs[y, x]
            if name in ("190-5", "190-6", "190-7") and x > w * 0.55 and y < h * 0.3:
                jacket = True  # her cap, held out
            elif legs is not None and jacket and free[y, x] > top * 1.05:
                out[y, x, :3] = [int(30 + 40 * v)] * 3  # a glove
                continue
            c = tuple(np.array((255, 214, 20)) * min(1, 0.35 + 2.6 * v)) if jacket else tuple(np.array((60, 78, 150)) * min(1, 0.3 + 2.6 * v))
        elif k == "s" and dh((y, x)) > 9:
            c = (30 + 40 * v, 30 + 40 * v, 36 + 40 * v)  # hands: black gloves
        else:
            continue
        out[y, x, :3] = [min(255, int(v)) for v in c]
    return Image.fromarray(out)


def cell(im, k, size):
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new("RGB", (size, size), BG)
    c.paste(im, ((size - im.width) // 2, (size - im.height) // 2), im)
    return c


FULL = 3.7  # one scale for the whole set: the tallest drawing (134 px) fits a 512 px cell, the stance is 400 px


# Which way King faces in each cell (top left, top right, bottom left, bottom right), read by eye: F chest to us,
# B back to us, - neither or unclear (nothing is said). Sheets not listed are FFFF. Without this, a "seen from
# behind" sentence made the model draw even the stance from behind. Keep the words short: "her chest and face are
# turned towards us, with the collar and buttons showing" made her drop her guard, or drew a portrait of her.
# A sentence about keeping her arms and whole body didn't help either: it spoiled the heavy kick's last frame.
FACING = {5: "-B--", 6: "---F", 14: "--B-", 15: "F-FF", 16: "FF-B", 17: "B-FF", 22: "FF--", 24: "FF--", 25: "B--B",
          26: "F-B-", 27: "BF--", 28: "----", 29: "-F--", 30: "F---", 31: "----", 32: "----", 33: "-FFF", 36: "FF-B",
          37: "B-FF", 38: "F---", 39: "---F", 42: "F--F", 43: "--FF", 44: "F---", 45: "----", 50: "F-BF", 51: "F-BF",
          52: "-BFF", 55: "-B--", 56: "-B-F", 61: "----", 62: "-BFF", 63: "--B-", 64: "-FF-", 65: "BF--", 72: "F---",
          73: "----",
          # the second set
          81: "-BFF", 83: "F-BB", 84: "B---", 85: "FBBF", 86: "-BBB", 87: "FF--", 89: "FF-B", 90: "F-BB", 91: "FF--", 92: "F---",
          93: "FFF-", 94: "--FF", 95: "-FFF", 96: "FF--", 97: "----", 99: "BBBB", 100: "BBBB", 101: "B-FF", 102: "----",
          103: "----", 104: "----", 105: "BBBB", 108: "FF--", 109: "-BFF", 113: "FBBB", 114: "B-FF", 115: "FFBB", 116: "FBFF",
          119: "-F--", 120: "-FFF", 121: "FF-F", 122: "B-FF", 123: "-B--", 124: "---F", 125: "FF--", 127: "BBBB",
          128: "BBFF", 132: "----", 133: "F---", 134: "----"}
CELLS = ("top left", "top right", "bottom left", "bottom right")


def facing(n):
    f = FACING.get(n, "FFFF")
    out = ""
    for letter, words in (("F", "we see the buttoned front of her jacket"), ("B", "we see the back of her jacket")):
        where = [c for c, x in zip(CELLS, f) if x == letter]
        if len(where) == 4:
            out += f" In every frame {words}."
        elif where:
            out += f" In the {' and '.join(where)} frame{'s' if len(where) > 1 else ''} {words}."
    return out


def upside_down(im):
    """Is the hair in the lower part of the drawing? Lying down doesn't count."""
    a = np.array(im.convert("RGBA")).astype(int)
    gold = (abs(a[..., 0] - 247) < 14) & (abs(a[..., 1] - 198) < 14) & (abs(a[..., 2] - 82) < 14)
    gold |= (abs(a[..., 0] - 208) < 14) & (abs(a[..., 1] - 142) < 14) & (abs(a[..., 2] - 68) < 14)
    ys = np.nonzero(gold & (a[..., 3] > 0))[0]
    return len(ys) > 0 and np.median(ys) > im.height * 0.6 and im.height > im.width * 0.7


def full_set():
    out = ROOT / "studio/outputs/last-fare/ikemen-set"
    out.mkdir(parents=True, exist_ok=True)
    moves, sheets = {}, []
    for s in json.loads((ROOT / "studio/characters/nina/ikemen/shots.json").read_text()):
        moves.setdefault((s["stage"], s["move"]), []).append("{}-{}".format(*s["sprite"]))
    for (stage, move), frames in moves.items():
        for n in range(0, len(frames), 4):
            four = frames[n:n + 4]
            fill = [f for f in frames if f not in four][-(4 - len(four)):] if len(four) < 4 else []
            cells = (fill + four + four * 3)[:4]  # a short sheet starts with earlier frames of the same move
            raw = [Image.open(KING / f"{f}.png") for f in cells]
            turn = bool(sum(upside_down(i) for i in raw) >= 2)
            sheet = Image.new("RGB", (1024, 1024), BG)
            for i, im in enumerate(raw):
                c = cell(recolour(im, cells[i]), FULL, 512)
                sheet.paste(c.rotate(180) if turn else c, (i % 2 * 512, i // 2 * 512))
            name = f"{len(sheets) + 1:02}-{move.lower().replace(' ', '-')}-{n // 4 + 1}"
            sheet.save(out / f"{name}.png")
            sheets.append({"sheet": name, "stage": stage, "move": move, "cells": cells, "new": four, "turned": turn})
    (out / "sheets.json").write_text("[\n" + ",\n".join(json.dumps(s) for s in sheets) + "\n]\n", encoding="utf-8")
    look = ("a fitted yellow uniform jacket ending at the hips, no belt, "
            "long dark navy trousers, black driving gloves, black low-heeled shoes")
    cap = {"on": "a yellow flat-topped peaked cap with a black visor, jet-black 1950s wavy hair, " + look,
           "throw": "jet-black 1950s wavy hair, light skin, " + look}
    # the entrance: where her cap is, frame by frame (otherwise the model draws a second one in the air)
    thrown = {"entrance-1": " In all four frames her yellow peaked cap with a black visor is on her head and her raised hand holds its visor. "
                            "There is no other cap.",
              "entrance-2": " There is one yellow peaked cap with a black visor in each frame: in the top left frame she is lifting it off her head; in "
                            "the top right and bottom left frames she holds it out in her hand, her hair uncovered; in the bottom right frame it "
                            "flies just beyond her hand, her hair uncovered.",
              "entrance-3": " Her hair is uncovered in all four frames. In the two top frames her yellow peaked cap with a black visor flies in the "
                            "air to the right. In the two bottom frames there is no cap at all."}
    text = ("This is an animation sheet: four frames of one fighter in one move. Redraw the fighter as dalvanina in all four frames, wearing {}. "
            "Keep every frame in its place, with exactly the same pose, limbs, size and direction.{} Where the "
            "face is in profile or hidden, it stays so.{} Smooth clean lines, no pixels. 1950s pulp poster "
            "illustration, a few flat tones, dark outline. Plain light grey background, no shadow.")
    concepts = {}
    for s in sheets:
        throw = thrown.get(s["sheet"].split("-", 1)[1])
        concepts[s["sheet"]] = {"reference": f"studio/outputs/last-fare/ikemen-set/{s['sheet']}.png",
                                "text": text.format(cap["throw" if throw else "on"], facing(int(s["sheet"][:2])), throw or " The cap is on her head in every frame.")}
    batch = {"name": "last-fare/last-fare-ikemen-set-1", "note": "All 255 drawings of Dalva's fighter, on 73 four-frame sheets.",
             "workflow": "studio/workflows/qwen-edit-2511-charlora.api.json", "batches_per_cell": 1, "batch_size": 4, "steps": 4, "sampler": "euler",
             "scheduler": "simple", "negative": "", "same_seeds": True, "prefix": "",
             "models": {"half": {"ckpt": "-", "cfg": 1.0, "char_lora": "dalva-v2.safetensors", "char_lora_strength": 0.5}}, "concepts": concepts}
    (ROOT / "studio/batches/last-fare-ikemen-set-1.json").write_text(json.dumps(batch, indent=1) + "\n", encoding="utf-8")
    print(len(sheets), "sheets,", sum(len(s["new"]) for s in sheets), "drawings, turned:", [s["sheet"] for s in sheets if s["turned"]])


# Hand-painted fixes on three kick sheets and the two entrance sheets, in px of a 596 px sheet.
# Kicks: King's blurred leg confuses the model, so the guide gets a full leg (hip, ankle); ikemen-build.py blurs it.
FULL_LEGS = {"127-1231": [((140, 98), (228, 57)), ((418, 108), (526, 60)), ((134, 405), (226, 405)), ((418, 408), (532, 408))],
             "128-1231-1201": [((128, 114), (240, 163)), ((410, 122), (538, 170)), ((122, 408), (236, 353)), ((400, 401), (540, 389))],
             "66-trap-shot-1": [None, None, None, ((421, 404), (532, 360))],  # drawn full in the first set
             "129-1201": [((118, 106), (238, 90)), ((408, 104), (528, 151)), ((118, 412), (232, 446)), ((408, 408), (536, 388))]}
# Entrance: a peaked cap in place of King's brimmed hat (middle, tilt), and whether it is on her head.
CAPS = {"130-190": [((196, 54), 0, False), ((484, 48), -18, False), ((153, 334), -24, True), ((450, 334), -24, True)],
        "131-190": [((153, 36), -24, True), ((453, 43), 0, True), ((152, 343), 0, True), ((451, 343), 0, True)]}


def paint(sheet, name):
    k = 1024 / 596
    d = ImageDraw.Draw(sheet)
    for (x0, y0), (x1, y1) in FULL_LEGS.get(name, []):
        n = max(1, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5)
        ux, uy = (y1 - y0) / n, -(x1 - x0) / n
        quad = [(x0 + ux * 15, y0 + uy * 15), (x1 + ux * 10, y1 + uy * 10), (x1 - ux * 10, y1 - uy * 10), (x0 - ux * 15, y0 - uy * 15)]
        d.polygon([(x * k, y * k) for x, y in quad], fill=(58, 78, 150), outline=(30, 36, 80))
    for (cx, cy), tilt, on in CAPS.get(name, []):
        im = Image.new("RGBA", (200, 200))
        e = ImageDraw.Draw(im)
        if on:  # hair and face where the hat was
            sheet.paste(BG, [int((cx - 14) * k), int((cy - 22) * k), int((cx + 42) * k), int((cy + 26) * k)])
            d.ellipse([(cx - 16) * k, (cy - 2) * k, (cx + 8) * k, (cy + 34) * k], fill=(34, 34, 44))
            d.ellipse([(cx - 5) * k, (cy + 2) * k, (cx + 13) * k, (cy + 31) * k], fill=(250, 190, 150), outline=(60, 30, 20))
            d.line([(cx + 42) * k, (cy + 36) * k, (cx + 30) * k, (cy + 10) * k], fill=(240, 200, 20), width=22)
        else:
            hx = 116 if cx < 300 else 425  # her long hair, down to the shoulder behind her
            for x, y, r in ((-6, 46, 13), (-10, 58, 11), (-9, 70, 9)):
                d.ellipse([(hx + x - r) * k, (y - r) * k, (hx + x + r) * k, (y + r) * k], fill=(26, 26, 34))
            sheet.paste(BG, [int((cx - 29) * k), int((cy - 18) * k), int((cx + 34) * k), int((cy + 30) * k)])
            d.line([(cx - 34) * k, (cy + 20) * k, (cx - 8) * k, (cy + 13) * k], fill=(240, 200, 20), width=18)
            d.ellipse([(cx - 12) * k, (cy + 5) * k, (cx + 3) * k, (cy + 18) * k], fill=(20, 20, 24))
        e.polygon([(62, 70), (138, 70), (146, 84), (134, 104), (66, 104), (54, 84)], fill=(250, 212, 24), outline=(20, 20, 24), width=3)
        e.polygon([(90, 104), (136, 104), (156, 118), (120, 118)], fill=(20, 20, 24))
        im = im.rotate(-tilt, Image.BICUBIC)
        sheet.paste(im, (int(cx * k) - 100, int(cy * k) - 92), im)
        if on:
            d.ellipse([(cx + 20) * k, (cy + 0) * k, (cx + 35) * k, (cy + 15) * k], fill=(20, 20, 24))


def second_set():
    """The frames the first set left out or Marco rejected: missing.json, four to a sheet, numbered from 74."""
    todo = json.loads((ROOT / "studio/characters/nina/ikemen/missing.json").read_text())
    frames = todo["draw"] + [f for v in todo["rejected"].values() for f in v]
    # the entrance is now: cap in her hand, puts it on, stance (no throw)
    special = [["190-6", "190-5", "190-4", "190-3"], ["190-3", "190-2", "190-1", "190-0"], ["3110-6", "3110-7", "3110-6", "3110-7"],
               ["3110-2", "3110-3", "3110-4", "3110-5"], ["3110-8", "3110-9", "3110-10", "3110-11"]]
    used = {f for s in special for f in s} | {"190-7", "190-8", "190-9"}
    rest = [f for f in frames if f not in used]
    smear = [f for f in rest if f in SMEAR]
    rest = [f for f in rest if f not in SMEAR]
    groups = {}
    for f in rest:
        groups.setdefault(f.split("-")[0], []).append(f)
    fours, tail = [], []
    for fs in groups.values():
        n = len(fs) // 4 * 4
        fours += [fs[i:i + 4] for i in range(0, n, 4)]
        tail += fs[n:]
    fours += [tail[i:i + 4] for i in range(0, len(tail), 4)] + [smear[i:i + 4] for i in range(0, len(smear), 4)] + special
    out, sheets, done = ROOT / "studio/outputs/last-fare/ikemen-set-2", [], set()
    out.mkdir(parents=True, exist_ok=True)
    for n, four in enumerate(fours, 74):
        cells = (four * 4)[:4]
        raw = [Image.open(KING / f"{f}.png") for f in cells]
        turn = bool(sum(upside_down(i) for i in raw) >= 2) or cells[0] == "3110-6"
        sheet = Image.new("RGB", (1024, 1024), BG)
        for i, im in enumerate(raw):
            c = cell(recolour(im, cells[i]), min(FULL, 500 / im.width), 512)
            sheet.paste(c.rotate(180) if turn else c, (i % 2 * 512, i // 2 * 512))
        new = [f for f in dict.fromkeys(four) if f not in done]
        done |= set(new)
        name = f"{n:03}-{'-'.join(dict.fromkeys(f.split('-')[0] for f in four))}"
        paint(sheet, name)
        sheet.save(out / f"{name}.png")
        sheets.append({"sheet": name, "cells": cells, "new": new, "turned": turn, "smear": [f in SMEAR for f in cells]})
    (out / "sheets.json").write_text("[\n" + ",\n".join(json.dumps(s) for s in sheets) + "\n]\n", encoding="utf-8")
    look = ("jet-black 1950s wavy hair, a fitted yellow uniform jacket ending at the hips, no belt, long dark navy trousers, black driving "
            "gloves, black low-heeled shoes")
    cap = "a yellow flat-topped peaked cap with a black visor, "
    concepts = {}
    for n, s in enumerate(sheets, 74):
        words = facing(n)
        if n in LEGS_UP:
            words += (" One or both legs are raised high: everything navy blue in the drawing is a trouser leg with a black shoe at its end, "
                      "everything yellow is her jacket.")
        on = " The cap is on her head in every frame."
        if s["cells"][0] == "190-6":
            on = (" She has one cap, a yellow flat-topped peaked cap with a black visor. In the two top frames she holds it out in her hand and "
                  "her hair is uncovered. In the two bottom frames she is lifting it to her head to put it on.")
        elif s["cells"][0] == "190-3":
            on = (" In the top left frame she is putting on her yellow peaked cap with a black visor. In the other three frames it is on her head and her "
                  "hand holds the visor. Her face shows below it, with eyes, nose and red lips.")
        concepts[s["sheet"]] = {"reference": f"studio/outputs/last-fare/ikemen-set-2/{s['sheet']}.png", "text": (
            f"This is an animation sheet: four frames of one fighter in one move. Redraw the fighter as dalvanina in all four frames, wearing "
            f"{cap if on.startswith(' The cap') else ''}{look}. Keep every frame in its place, with exactly the same pose, limbs, size and "
            f"direction.{words} Where the face is in profile or hidden, it stays so.{on} Where her face shows, draw her nose, closed red "
            "lips and chin; the visor's shadow may hide her eyes. Smooth clean lines, no pixels. 1950s pulp poster "
            "illustration, a few flat tones, dark outline. Plain light grey background, no shadow.")}
    batch = json.loads((ROOT / "studio/batches/last-fare-ikemen-set-1.json").read_text(encoding="utf-8"))
    batch.update(name="last-fare/last-fare-ikemen-set-2", concepts=concepts,
                 note="Dalva's fighter, second set: the 237 frames the first one left out or Marco rejected, on 61 sheets.")
    (ROOT / "studio/batches/last-fare-ikemen-set-2.json").write_text(json.dumps(batch, indent=1) + "\n", encoding="utf-8")
    print(len(sheets), "sheets,", len(done), "drawings, turned:", [s["sheet"] for s in sheets if s["turned"]])


LEGS_UP = {85, 97, 102, 103, 104, 119, 132, 133, 134}
# Fast kicks where King's leg thins to a streak
SMEAR = {"1201-2", "1201-3", "1201-5", "1201-6", "1201-8", "1231-0", "1231-2", "1231-3", "1231-5", "1231-6", "1231-8"}


def main():
    if "--second" in sys.argv:
        return second_set()
    if "--all" in sys.argv:
        return full_set()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (frames, _, turn, _) in POSES.items():
        ims = [recolour(Image.open(KING / f"{f}.png")) for f in frames]
        k = min(4.4, *(470 / max(i.size) for i in ims))
        sheet = Image.new("RGB", (1024, 1024), BG)
        for n, im in enumerate(ims):
            c = cell(im, k, 512)
            sheet.paste(c.rotate(180) if turn else c, (n % 2 * 512, n // 2 * 512))
        sheet.save(OUT / f"{name}-sheet.png")
        one = ims[POSES[name][1]]
        c = cell(one, min(8, 900 / max(one.size)), 1024)
        (c.rotate(180) if turn else c).save(OUT / f"{name}-one.png")
    look = ("a yellow flat-topped peaked cap with a black visor, jet-black 1950s wavy hair, a fitted yellow uniform jacket ending at the hips, "
            "long dark navy trousers, black driving gloves, black low-heeled shoes")
    end = " Smooth clean lines, no pixels. 1950s pulp poster illustration, a few flat tones, dark outline. Plain light grey background, no shadow."
    lora = {"ckpt": "-", "cfg": 1.0, "char_lora": "dalva-v2.safetensors", "char_lora_strength": 0.5}
    base = {"workflow": "studio/workflows/qwen-edit-2511-charlora.api.json", "batches_per_cell": 1, "batch_size": 4, "steps": 4, "sampler": "euler",
            "scheduler": "simple", "negative": "", "same_seeds": True, "prefix": ""}
    sheet = ("This is an animation sheet: four frames of one fighter in one move. Redraw the fighter as dalvanina in all four frames, wearing " + look +
             ". Keep every frame in its place, with exactly the same pose, limbs, size and direction. Where the fighter is seen from behind, she is seen "
             "from behind; where the face is in profile or hidden, it stays so. The cap is on her head in every frame.")
    one = ("Redraw this fighter as dalvanina, wearing " + look + ". Keep exactly the same pose, limbs, size and direction. {} The cap is on her head.")
    for kind, models in (("sheet", {"half": lora, "half-d85": {**lora, "denoise": 0.85}}), ("one", {"half": lora})):
        name = f"last-fare-ikemen-poses-4-{kind}"
        concepts = {f"{n}-{kind}": {"reference": f"studio/outputs/last-fare/ikemen-guides-2/{n}-{kind}.png",
                                    "text": (sheet if kind == "sheet" else one.format(v[3])) + end} for n, v in POSES.items()}
        batch = {"name": f"last-fare/{name}", "note": "King in Dalva's colours as the guide: four frames together, or one with its facing written.",
                 **base, "models": models, "concepts": concepts}
        (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(batch, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
