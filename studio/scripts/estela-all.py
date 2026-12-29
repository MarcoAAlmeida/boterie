"""Lays out every drawing of Estela's fighter that is still to be drawn, up to nine of a move in one picture. No GPU.

Usage: python -X utf8 studio/scripts/estela-all.py C:/Games/Pulp-Fight/chars/cvsmature
Reads characters/estela/ikemen/poses.json (the full count) and words.json (what each drawing shows). Writes
studio/outputs/last-fare/estela-all-guides/<sheet>.png, layout.json (where each drawing is) 
and batches/estela-all-<size>.json. The stance and the high kick are done already (Marco accepted them in estela-moves-2).
"""
import json
import sys
from collections import defaultdict
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
m, steady = import_module("estela-moves"), import_module("estela-steady")
REL, SIDE, ROOM = "studio/outputs/last-fare/estela-all-guides", 1536, 24
DONE = {(0, i) for i in range(9)} | {(250, i) for i in range(7)} | {(220, 12)}
NUMBER = {2: "two", 3: "three", 4: "four", 6: "six", 8: "eight", 9: "nine"}
BLACK = {(191, 0), (191, 2), (191, 3)}  # black shapes: made from her finished drawings
WIDE = {1100, 1101, 1200}  # arms painted as long trails


def sheets(keys):
    """Big moves get their own sheets; small ones share a sheet with their neighbours."""
    groups, out, small = defaultdict(list), [], []
    for k in keys:
        groups[k[0]].append(k)
    for g in groups.values():
        if len(g) >= 6:
            n = -(-len(g) // 9)
            size = -(-len(g) // n)
            out += [g[i:i + size] for i in range(0, len(g), size)]
        elif small and len(small[-1]) + len(g) <= 9 and (small[-1][0][0] in WIDE) == (g[0][0] in WIDE):
            small[-1] += g
        else:
            small.append(list(g))
    return sorted(out + small)


def main():
    c = m.Character(sys.argv[1])
    todo = [k for x in json.loads((ROOT / "studio/characters/estela/ikemen/poses.json").read_text("utf-8"))["draw"] if (k := tuple(map(int, x["sprite"].split("-")))) not in DONE | BLACK]
    sprites, out = c.images(set(todo) | {(0, 5)}), ROOT / REL
    out.mkdir(parents=True, exist_ok=True)
    words_file = ROOT / "studio/characters/estela/ikemen/words.json"
    words = json.loads(words_file.read_text("utf-8")) if words_file.is_file() else {}
    layout, concepts, n = {}, defaultdict(dict), 0
    for keys in sheets(sorted(todo)):
        name = "s" + "-".join(map(str, keys[0]))
        filled = keys + [(0, 5)] * (-len(keys) % 3)
        wide = max(sprites[k][0].width for k in filled)
        cols = 3 if wide * 3.4 <= SIDE // 3 - ROOM else 2
        filled = keys + [(0, 5)] * (-len(keys) % cols)
        rows = max(2, -(-len(filled) // cols)) if cols == 3 else -(-len(filled) // cols)
        filled += [(0, 5)] * (cols * rows - len(filled))
        cw, ch = SIDE // cols, 512
        scale = round(min(4.3, (cw - ROOM) / wide, (ch - ROOM) / max(sprites[k][0].height for k in filled)), 3)
        pic, cells = Image.new("RGB", (cw * cols, ch * rows), m.BG), []
        for i, k in enumerate(filled):
            im, (ax, ay) = sprites[k]
            w, h = round(im.width * scale), round(im.height * scale)
            x, y = i % cols * cw + (cw - w) // 2, i // cols * ch + (ch - h) // 2
            big = im.convert("RGBA").resize((w, h), Image.LANCZOS)
            pic.paste(big, (x, y), big)
            if i < len(keys):
                n += 1
                cells.append({"n": n, "sprite": k, "axis": [round(x + ax * scale, 1), round(y + ay * scale, 1)]})
        pic.filter(ImageFilter.GaussianBlur(2)).save(out / f"{name}.png")
        size = f"{cw * cols}x{ch * rows}"
        layout[name] = {"scale": scale, "cols": cols, "rows": rows, "cell": [cw, ch], "figures": len(filled), "cells": cells}
        said, spare = [], len(filled) - len(keys)
        for i, k in enumerate(keys, 1):
            text = next(t for r, t in words[str(k[0])] if int(r.split("-")[0]) <= k[1] <= int(r.split("-")[-1]))
            if said and said[-1][2] == text:
                said[-1][1] = i
            else:
                said.append([i, i, text])
        if spare:
            said.append([len(keys) + 1, len(filled), "standing on guard, facing us, arms raised in front of her chest"])
        say = " ".join(f"Figure {a}: {t}." if a == b else f"Figures {a} to {b}: {t}." for a, b, t in said)
        concepts[size][name] = {"title": name, "reference": f"{REL}/{name}.png", "reference2": m.SHEET, "text": (
            steady.SFW + f"Replace the woman in all {NUMBER[len(filled)]} figures of <Picture 1> with the woman from the character sheet in <Picture 2>. Keep exactly {NUMBER[len(filled)]} separate "
            f"figures, in {NUMBER[rows]} rows of {NUMBER[cols]}, each in its own place and at the same size. It is an animation: each figure keeps its own exact pose and direction from <Picture 1>, its "
            f"arms, hands, legs and the swing of its skirt. Counted from the top left, row by row: {say} Her face, hair and dress are the same in all. {steady.DRESS}The star buckle is only at the front "
            "of the belt; from behind the belt is plain. The skirt covers her thighs and hips in every pose, also in the air and upside down. She holds nothing. "
            "Painted style of <Picture 2>, on one plain grey background, no lines or borders.")}
    (out / "layout.json").write_text(json.dumps(layout) + "\n", "utf-8")
    base = json.loads((ROOT / "studio/batches/estela-16-high.json").read_text("utf-8"))
    for size, c in concepts.items():
        w, h = map(int, size.split("x"))
        batch = {**base, "name": "last-fare/estela-all", "note": "Every other drawing of Estela.", "width": w, "height": h, "seed_base": 20270110,
                 "models": {"sheet12": {**base["models"]["high"], "label": "From sheet 12"}}, "concepts": c}
        (ROOT / f"studio/batches/estela-all-{size}.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(n, "drawings in", len(layout), "sheets:", {k: len(v) for k, v in concepts.items()})


if __name__ == "__main__":
    main()
