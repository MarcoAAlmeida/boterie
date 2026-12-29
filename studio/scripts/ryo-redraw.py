"""Draws again those of Ryo's poses that failed: new sheets of the small, tall or wide kind, with stricter words. No GPU here.

Usage: python -X utf8 studio/scripts/ryo-redraw.py <round> <number> ...      writes guides/all/redo<round>-<kind>-<n>.png, layout-redo<round>.json and batches/ryo-redo<round>-<kind>.json
       python -X utf8 studio/scripts/ryo-redraw.py <round> --cut             cuts what has arrived into outputs/last-fare/ryo-all-cut/again<round>/frame-<n>/
<number> is the drawing's place in full-run.json's "draw", as on the studio page.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
a = import_module("ryo-all")
LF, OUT = ROOT / "studio/outputs/last-fare", ROOT / a.REL
FIST = "a closed fist, knuckles forward, thumb folded over the curled fingers"
VEST = "a thin tight undershirt with a round neck, bare shoulders and slim arms, no jacket"
FIX = {   # what the first run got wrong, in stricter words
    30: "stepping backwards, standing upright on both feet close together, knees slightly bent, both fists held low in guard at his chest, neither arm raised, calm face",
    175: f"low wide horse stance facing us, one long straight punch to the right with {FIST}, shouting", 176: f"low wide horse stance facing us, one long straight punch to the right with {FIST}, shouting",
    234: f"kneeling on one knee, straight punch to the right with {FIST}, the other fist at his chin, clenched teeth", 235: f"kneeling on one knee, straight punch to the right with {FIST}, the other fist at his chin, clenched teeth",
    237: f"kneeling on one knee, his back half turned to us, straight punch to the right with {FIST}, clenched teeth", 238: f"kneeling on one knee, his back half turned to us, straight punch to the right with {FIST}, clenched teeth",
    154: "wide stance, leaning forward, both elbows out, both hands closed fists, one at each side of his chest, clenched teeth",
    191: "lunging forward, his body turned away, one arm raised high in front, the other arm hanging low behind his hip with an open hand, clenched teeth",
    # these came out with Ryu's jacket and Ryu's bulk
    **{i: f"standing with his arms crossed over {VEST}, head turned to look away to the left, the towel ends and the sash blowing to the right in the wind, calm face, mouth closed" for i in (318, 319, 320)},
    **{i: f"standing, head bowed, both hands behind his head, tying the towel, in {VEST}, calm face, mouth closed" for i in (327, 328)},
    **{i: f"standing, both fists beside his head, pulling the ends of the towel tight behind it, in {VEST}, calm face, mouth closed" for i in range(329, 334)},
    334: f"standing with bent knees, both hands closed fists beside his head, having just tied the towel, in {VEST}, calm face, mouth closed",
    # legs far wider apart than Ryu's; and a shirt torn like Ryu's flapping jacket
    379: "standing on guard, upright and tall, feet only a little wider than his shoulders, knees almost straight, one fist at his chin, the other fist low in front of his belt, calm face, mouth closed",
    380: "standing on guard, upright and tall, feet only a little wider than his shoulders, knees almost straight, head turned towards us, one fist at his chin, the other fist low in front of his belt, calm face, mouth closed",
    381: "standing on guard, upright and tall, feet only a little wider than his shoulders, knees almost straight, one fist raised beside his face, the other fist low in front of his belt, clenched teeth",
    460: "lunging to the right, both arms stretched out in front, open hands one above the other as if pushing a ball, shouting, his whole undershirt tight on his body and undamaged, nothing torn, no cloth flying behind him",
}


def lay(n, numbers):
    draw = [tuple(map(int, k.split("-"))) for k in json.loads((ROOT / "studio/characters/ryo/ikemen/full-run.json").read_text("utf-8"))["draw"]]
    sprites = a.ikemen_read(Path("C:/Games/Pulp-Fight/chars/ryu"), {*(draw[i - 1] for i in numbers), a.FILL})
    groups, layout = {}, {}
    for i in numbers:
        kind = a.shape(draw[i - 1], sprites[draw[i - 1]][0].size)
        assert kind in ("small", "tall", "wide"), (i, kind)
        groups.setdefault(kind, []).append(i)
    for kind, some in groups.items():
        cols, rows, cw, ch = a.SHAPES[kind]
        concepts = {}
        for s in range(0, len(some), cols * rows):
            these = some[s:s + cols * rows]
            name = f"redo{n}-{kind}-{s // (cols * rows) + 1}"
            pic, cells, texts = Image.new("RGB", (cw * cols, ch * rows), a.m.BG), [], []
            for i, number in enumerate(these + [None] * (cols * rows - len(these))):
                k = draw[number - 1] if number else a.FILL
                im, (ax, ay) = sprites[k]
                w, h = round(im.width * a.m.SCALE), round(im.height * a.m.SCALE)
                x, y = i % cols * cw + (cw - w) // 2, i // cols * ch + ch - 24 - h
                big = a.m.white(im).resize((w, h), Image.LANCZOS)
                pic.paste(big, (x, y), big)
                cells.append({"sprite": k, "axis": [round(x + ax * a.m.SCALE, 1), round(y + ay * a.m.SCALE, 1)], **({} if number else {"filler": True})})
                texts.append(FIX.get(number) or a.words.say(k))
            pic.filter(ImageFilter.GaussianBlur(2)).save(OUT / f"{name}.png")
            layout[name] = {"scale": a.m.SCALE, "cols": cols, "rows": rows, "cell": [cw, ch], "cells": cells}
            say = a.words.say
            a.words.say = lambda k, t=iter(texts): next(t)
            text = a.prompt(cols, rows, [c["sprite"] for c in cells], kind)
            a.words.say = say
            old = "Fists are closed; an open hand has all four fingers together, not one finger pointing. "
            assert old in text
            text = text.replace(old, "Every punching hand is a closed fist, compact and round, with all fingers curled in. ")
            concepts[name] = {"title": name, "reference": f"{a.REL}/{name}.png", "reference2": "studio/characters/ryo/picks-4/fight-sheet.png", "text": text}
        b = json.loads((ROOT / f"studio/batches/ryo-all-{kind}.json").read_text("utf-8"))
        b |= {"name": f"last-fare/ryo-redo{n}-{kind}", "note": "Poses that failed, drawn again.", "batches_per_cell": 4, "seed_base": 20270202 + 1000 * n, "front": True, "concepts": concepts}
        (ROOT / f"studio/batches/ryo-redo{n}-{kind}.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")
        print(kind, len(some), "drawings,", len(concepts), "sheets")
    (OUT / f"layout-redo{n}.json").write_text(json.dumps(layout) + "\n", "utf-8")


def cut(n):
    c = import_module("ryo-all-cut")
    draw = json.loads((ROOT / "studio/characters/ryo/ikemen/full-run.json").read_text("utf-8"))["draw"]
    number = {tuple(map(int, k.split("-"))): i for i, k in enumerate(draw, 1)}
    for name, o in json.loads((OUT / f"layout-redo{n}.json").read_text("utf-8")).items():
        for f in sorted(LF.glob(f"ryo-redo{n}-*/words/{name}/*.png")):
            _, t, joined, fits, _ = c.sheet((name, o, f, int(f.stem.strip("_").split("_")[-1]), number, LF / f"ryo-all-cut/redo{n}"))
            print(name, "try", t, "joined" if joined else "", {number[k]: v for v, k, *_ in fits})
    for f in (LF / f"ryo-all-cut/redo{n}/words").glob("frame-*/words_*.png"):
        to = LF / f"ryo-all-cut/again{n}" / f.parent.name / f.name.replace("words", f"again{n}")
        to.parent.mkdir(parents=True, exist_ok=True)
        f.replace(to)


if __name__ == "__main__":
    n = int(sys.argv[1])
    cut(n) if sys.argv[2] == "--cut" else lay(n, [int(v) for v in sys.argv[2:]])
