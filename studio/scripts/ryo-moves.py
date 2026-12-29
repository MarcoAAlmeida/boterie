"""Prepares Ryo's movement test: Ryu's stance, Hadouken and Seoi Nage laid out in sheets, and the batches that redraw them. No GPU.

Usage: python -X utf8 studio/scripts/ryo-moves.py C:/Games/Pulp-Fight/chars/ryu
Writes studio/outputs/last-fare/ryo-guides/moves/<sheet>.png, details-*.png and layout.json, and batches/ryo-9-words-{2,3}.json (ryo-8 compared these two ways, once each):
  words    faces and hands only described; Picture 2 = the fighting sheet
  details  the same, with Picture 3 = the approved faces above the approved hands
Ryu's red gloves and band are painted white first, so that no red is left to copy.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "studio/scripts"), str(ROOT.parent / "jaime/research/ikemen")]
import ikemen_sff  # noqa: E402

REL, PICKS = "studio/outputs/last-fare/ryo-guides/moves", ROOT / "studio/characters/ryo/picks-4"
CELL, SCALE, BG = 512, 4.3, (200, 200, 200)
CALM, EFFORT, SHOUT = "calm face, mouth closed", "face of great effort, clenched teeth showing", "shouting with his mouth wide open"
GUARD = f"on guard, facing right, both fists raised, {CALM}"
S = {  # sheet: the drawings, and what each shows
    "stance": [((0, i), GUARD) for i in (0, 1, 2, 3, 4, 5, 6, 0, 3)],
    "hadouken-1": [((1000, 0), f"on guard, turning, fists low, {CALM}"), ((1000, 1), f"drawing both open hands back to the left, {EFFORT}"),
                   *[((1000, i), f"both open hands drawn back at the left beside his body, one above the other, fingers spread as if holding a ball, leaning forward, {EFFORT}") for i in (2, 3, 4)],
                   ((1000, 5), f"lunging to the right, both hands still at the left by his ribs, {EFFORT}")],
    "hadouken-2": [*[((1000, i), "deep lunge, both arms stretched straight to the right, wrists together, open palms pushed forward, upper hand with fingers up, lower hand with fingers down, "
                      + SHOUT) for i in (6, 7, 8, 9)],
                   ((1000, 10), f"deep lunge, both arms still stretched to the right, both hands open and relaxed, all four fingers of each hand extended together to the right, not one finger pointing, {CALM}"),
                   *[((1000, i), f"rising back to his guard, fists closed, {CALM}") for i in (11, 12, 13)], ((0, 0), GUARD)],
    "seoi-nage": [((805, 0), f"grabbing an unseen opponent, knees bent, one arm raised in front of his forehead, facing right, {EFFORT}"),
                  ((805, 1), f"pulling, both arms raised around his head, knees bent, {EFFORT}"),
                  ((805, 2), "turned away, bent forward to the left, his back up, both hands gripping at the left, his face hidden behind his arm"),
                  *[((805, i), "bent double to the left, seen from behind and the side, his head hanging low at the left with only the towel and hair visible, his face hidden, arms reaching down to "
                     "the ground, one foot lifted behind him at the right") for i in (3, 4, 5)],
                  ((805, 6), f"facing left, bent forward, one arm hanging to the ground, the other leg stretched back to the right, {EFFORT}"),
                  ((805, 7), f"rising, facing left, both hands in front of his waist, {CALM}"), ((0, 0), GUARD)],
}
NUMBER = {2: "two", 3: "three", 6: "six", 9: "nine"}
CLOTHES = ("a white cotton towel band round his forehead, knotted at the back with two long ends that swing with him; white sleeveless undershirt with bare arms and shoulders, its hem falling below "
           "a narrow black sash with two hanging ends; wide off-white linen trousers with a small cuff just above the ankle; white cotton wraps on both wrists; bare feet")


def white(im):
    a = np.array(im.convert("RGBA")).astype(int)
    red = (a[..., 0] > 100) & (a[..., 1] < 50) & (a[..., 2] < 50) & (a[..., 3] > 0)
    a[red, :3] = np.clip(a[..., 0][red] * .55 + 105, 0, 245)[:, None]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def details(name, hands):
    faces = Image.open(PICKS / "fight-faces.png").convert("RGB")
    if not hands:
        faces.save(ROOT / REL / name)
        return
    pic = Image.new("RGB", (1792, 1280), faces.getpixel((900, 12)))
    pic.paste(faces, (0, 0))
    h = Image.open(PICKS / "hadouken-hands.png").convert("RGB")
    for i, box in enumerate(((85, 185, 245, 430), (1050, 170, 1185, 430), (1550, 240, 1730, 440))):
        c = h.crop(box)
        k = 460 / c.height
        c = c.resize((round(c.width * k), 460), Image.LANCZOS)
        pic.paste(c, (round(1792 * (2 * i + 1) / 6 - c.width / 2), 800))
    pic.save(ROOT / REL / name)


def main():
    d = Path(sys.argv[1])
    keys = {k for s in S.values() for k, _ in s}
    sprites = ikemen_sff.read(d / "ryusprite.sff", keys, (d / "ryupalettes/default.act").read_bytes())
    (ROOT / REL).mkdir(parents=True, exist_ok=True)
    details("details-faces.png", False)
    details("details-hands.png", True)
    layout, concepts = {}, {"words": {}, "details": {}}
    for name, figures in S.items():
        rows = len(figures) // 3
        pic, cells = Image.new("RGB", (CELL * 3, CELL * rows), BG), []
        for i, (k, _) in enumerate(figures):
            im, (ax, ay) = sprites[k]
            w, h = round(im.width * SCALE), round(im.height * SCALE)
            x, y = i % 3 * CELL + (CELL - w) // 2, i // 3 * CELL + 488 - h
            big = white(im).resize((w, h), Image.LANCZOS)
            pic.paste(big, (x, y), big)
            cells.append({"sprite": k, "axis": [round(x + ax * SCALE, 1), round(y + ay * SCALE, 1)]})
        pic.filter(ImageFilter.GaussianBlur(2)).save(ROOT / REL / f"{name}.png")
        layout[name] = {"scale": SCALE, "cols": 3, "rows": rows, "cell": [CELL, CELL], "cells": cells}
        said = []
        for i, (k, t) in enumerate(figures, 1):
            if said and said[-1][2] == t:
                said[-1][1] = i
            else:
                said.append([i, i, t])
        say = " ".join(f"Figure {a}: {t}." if a == b else f"Figures {a} to {b}: {t}." for a, b, t in said)
        n = NUMBER[len(figures)]
        base = (f"Replace the man in all {n} figures of <Picture 1> with the man from the character sheet in <Picture 2>. Keep exactly {n} separate figures, in {NUMBER[rows]} rows of three, each in its "
                "own place and at the same size. It is an animation: each figure keeps its own exact pose and direction from <Picture 1>, its arms, hands, legs and feet. Counted from the top left, row by "
                f"row: {say} He is about fifty, with a small black moustache and messy black hair, the same man in all. "
                "His build is that of the man in <Picture 2>, not of the fighter in <Picture 1>: lean and wiry, narrower shoulders, slimmer arms, no bodybuilder. "
                f"He wears {CLOTHES}. The undershirt has narrow straps, with no collar, no lapels and no loose cloth at the shoulders. ")
        end = "Painted style of <Picture 2>, on one plain grey background, no lines or borders."
        hands = name.startswith("hadouken")
        extra = ("<Picture 3> shows only details to follow, never extra figures: his face in effort, shouting and in pain"
                 + (", and below, his hands in the Hadouken: drawn back, pushed forward, and letting go. " if hands else ". "))
        c = {"title": name, "reference": f"{REL}/{name}.png", "reference2": "studio/characters/ryo/picks-4/fight-sheet.png"}
        size = (CELL * 3, CELL * rows)
        concepts["words"][name] = (size, {**c, "text": base + end})
        concepts["details"][name] = (size, {**c, "reference3": f"{REL}/details-{'hands' if hands else 'faces'}.png", "text": base + extra + end})
    (ROOT / REL / "layout.json").write_text(json.dumps(layout) + "\n", "utf-8")
    for way, all_ in list(concepts.items())[:1]:  # "details" lost: with the faces shown he grimaced in the calm stance too
        for rows in (2, 3):
            some = {k: c for k, (s, c) in all_.items() if s[1] == rows * CELL}
            b = {"name": f"last-fare/ryo-9-{way}-{rows}", "workflow": f"studio/workflows/minimax-h3-character-swap{'-3img' if way == 'details' else ''}.api.json", "note": "Movement test.",
                 "batches_per_cell": 3 if way == "words" else 1, "batch_size": 1, "steps": 6, "sampler": "euler", "scheduler": "simple", "width": CELL * 3, "height": CELL * rows, "seed_base": 20270201, "same_seeds": True,
                 "prefix": "", "negative": "", "models": {way: {"ckpt": "-", "cfg": 1.0, "label": way, "char_lora_strength": 1.0}}, "concepts": some}
            (ROOT / f"studio/batches/ryo-9-{way}-{rows}.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")
    print({k: len(v) for k, v in S.items()})


if __name__ == "__main__":
    main()
