"""Lays out every drawing of Ryo still to make and writes the batches that draw them. No GPU.

Usage: python -X utf8 studio/scripts/ryo-all.py C:/Games/Pulp-Fight/chars/ryu
Reads characters/ryo/ikemen/full-run.json ("draw") and the words of ryo-words.py. Writes outputs/last-fare/ryo-guides/all/<sheet>.png and layout.json,
and batches/ryo-all-<shape>.json. All drawings have one scale; only the cells differ: small 3x3, tall 3x2, wide 2x3.
Two kinds have sheets of their own, because their words differ: the bare forehead (353,10-17) and the electric shock (9010).
"""
import json
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
m, words = import_module("ryo-moves"), import_module("ryo-words")
REL, TRIES = "studio/outputs/last-fare/ryo-guides/all", 3
SHAPES = {"small": (3, 3, 512, 512), "tall": (3, 2, 512, 704), "wide": (2, 3, 640, 512), "shock": (2, 1, 640, 704)}  # columns, rows, cell
NUMBER = {1: "one", 2: "two", 3: "three", 6: "six", 9: "nine"}
FILL = (0, 0)
BARE = m.CLOTHES.replace("a white cotton towel band round his forehead, knotted at the back with two long ends that swing with him; ", "")
assert BARE != m.CLOTHES


def shape(k, size):
    if k[0] == 9010:
        return "shock"
    if k[0] == 353 and k[1] > 9:
        return "bare"
    w, h = size
    return "tall" if h > 113 else "wide" if w > 113 else "small"


def prompt(cols, rows, figures, kind):
    said = []
    for i, k in enumerate(figures, 1):
        t = words.say(k)
        if said and said[-1][2] == t:
            said[-1][1] = i
        else:
            said.append([i, i, t])
    say = " ".join(f"Figure {a}: {t}." if a == b else f"Figures {a} to {b}: {t}." for a, b, t in said)
    n = NUMBER[cols * rows]
    grid = f"in {NUMBER[rows]} row{'s' if rows > 1 else ''} of {NUMBER[cols]}"
    clothes = f"He wears {BARE if kind == 'bare' else m.CLOTHES}. "
    if kind == "bare":
        clothes += "In these figures the white cotton towel is in his hands, not on his head, unless a figure is on guard. "
    return (f"Replace the man in all {n} figures of <Picture 1> with the man from the character sheet in <Picture 2>. Keep exactly {n} separate figures, {grid}, each in its own place and at the same size. "
            "It is an animation: each figure keeps its own exact pose and direction from <Picture 1>, its arms, hands, legs and feet. He faces right unless a figure says otherwise. Counted from the top left, "
            f"row by row: {say} He is about fifty, with a small black moustache and messy black hair, the same man in all. "
            "His build is that of the man in <Picture 2>, not of the fighter in <Picture 1>: lean and wiry, narrower shoulders, slimmer arms, no bodybuilder. "
            f"{clothes}The undershirt has narrow straps, with no collar, no lapels and no loose cloth at the shoulders. Fists are closed; an open hand has all four fingers together, not one finger pointing. "
            "Painted style of <Picture 2>, on one plain grey background, no lines or borders.")


def main():
    d = Path(sys.argv[1])
    keys = sorted(tuple(map(int, k.split("-"))) for k in json.loads((ROOT / "studio/characters/ryo/ikemen/full-run.json").read_text("utf-8"))["draw"])
    sprites = ikemen_read(d, {*keys, FILL})
    groups = {}
    for k in keys:
        groups.setdefault(shape(k, sprites[k][0].size), []).append(k)
    out = ROOT / REL
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    layout, concepts = {}, {}
    for kind, ks in groups.items():
        cols, rows, cw, ch = SHAPES["small" if kind == "bare" else kind]
        for s in range(0, len(ks), cols * rows):
            figures = ks[s:s + cols * rows]
            real = len(figures)
            figures += [FILL] * (cols * rows - real)
            name = f"{kind}-{s // (cols * rows) + 1:02}"
            pic, cells = Image.new("RGB", (cw * cols, ch * rows), m.BG), []
            for i, k in enumerate(figures):
                im, (ax, ay) = sprites[k]
                w, h = round(im.width * m.SCALE), round(im.height * m.SCALE)
                x, y = i % cols * cw + (cw - w) // 2, i // cols * ch + ch - (14 if kind == "bare" else 24) - h
                assert w <= cw - 12 and h <= ch - 20, (k, w, h)
                im = m.white(im)
                if k[0] == 193:  # Ryu's own drawing has a hole where the front shin should be
                    whole = Image.new("RGBA", im.size)
                    ImageDraw.Draw(whole).polygon([(56, 38), (64, 38), (79, 52), (79, 60), (66, 74), (60, 54)], fill=(196, 184, 146, 255))
                    whole.alpha_composite(im)
                    im = whole
                big = im.resize((w, h), Image.LANCZOS)
                pic.paste(big, (x, y), big)
                cells.append({"sprite": k, "axis": [round(x + ax * m.SCALE, 1), round(y + ay * m.SCALE, 1)], **({"filler": True} if i >= real else {})})
            pic.filter(ImageFilter.GaussianBlur(2)).save(out / f"{name}.png")
            layout[name] = {"scale": m.SCALE, "cols": cols, "rows": rows, "cell": [cw, ch], "cells": cells}
            text = prompt(cols, rows, figures, kind)
            concepts.setdefault((cw * cols, ch * rows), {})[name] = {"title": name, "reference": f"{REL}/{name}.png", "reference2": "studio/characters/ryo/picks-4/fight-sheet.png", "text": text}
    laid = [tuple(c["sprite"]) for o in layout.values() for c in o["cells"] if "filler" not in c]
    assert sorted(laid) == keys, "a drawing is missing or laid out twice"
    (out / "layout.json").write_text(json.dumps(layout) + "\n", "utf-8")
    for (w, h), some in concepts.items():
        kind = next(iter(some)).rsplit("-", 1)[0]
        kind = "small" if kind == "bare" else kind
        b = {"name": f"last-fare/ryo-all-{kind}", "workflow": "studio/workflows/minimax-h3-character-swap.api.json", "note": "Every drawing of Ryo.", "batches_per_cell": TRIES, "batch_size": 1, "steps": 6,
             "sampler": "euler", "scheduler": "simple", "width": w, "height": h, "seed_base": 20270202, "same_seeds": True, "prefix": "", "negative": "",
             "models": {"words": {"ckpt": "-", "cfg": 1.0, "label": "words", "char_lora_strength": 1.0}}, "concepts": some}
        (ROOT / f"studio/batches/ryo-all-{kind}.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")
        print(kind, f"{w}x{h}", len(some), "sheets, longest prompt", max(len(c["text"]) for c in some.values()))
    print(len(laid), "drawings in", len(layout), "sheets,", TRIES * len(layout), "pictures")


def ikemen_read(d, keys):
    return m.ikemen_sff.read(d / "ryusprite.sff", keys, (d / "ryupalettes/default.act").read_bytes())


if __name__ == "__main__":
    main()
