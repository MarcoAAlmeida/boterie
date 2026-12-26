"""King's frames in Dalva's colours, alone or as 2x2 sheets of consecutive frames. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-guides.py         the six test poses (after ikemen-shots.py)
       python studio/scripts/ikemen-guides.py --all   every drawing in shots.json, all at one scale, in
       studio/outputs/last-fare/ikemen-set/ with sheets.json (which drawing is in which cell, and turned or not)
King's waistcoat, trousers and gloves share one red, so a model can't tell them apart. Here each red pixel goes to
the jacket or the trousers by its distance from the head, measured through the drawing, up to just below the gold belt.
Writes studio/outputs/last-fare/ikemen-guides-2/ and studio/batches/last-fare-ikemen-poses-4*.json.
"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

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


def recolour(im):
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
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
        if k == "h":
            c = (20 + 60 * v, 20 + 60 * v, 30 + 70 * v)
        elif k == "b":
            c = (235, 196, 18)  # no belt on her jacket: one flat yellow
        elif (k == "w" and (y, x) not in shoe):
            c = tuple(np.array((255, 214, 20)) * (0.45 + 0.6 * v))
        elif k == "w" or (k == "o" and dh((y, x)) > far * 0.55):
            c = (18, 18, 22)
        elif k == "r":
            jacket = free[y, x] <= top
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
          73: "----"}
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
                c = cell(recolour(im), FULL, 512)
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


def main():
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
