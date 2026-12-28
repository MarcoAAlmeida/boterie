"""Prepares four ways to keep Estela's feet still in the stance, and the redraw of one kick drawing (250,4). No GPU.

Usage: python -X utf8 studio/scripts/estela-steady.py C:/Games/Pulp-Fight/chars/cvsmature      (after estela-moves.py)
Writes studio/outputs/last-fare/estela-16-guides/ and batches/estela-16-{pose,body,grid,sheet,high,kick}.json:
  pose  Picture 1 = Mature's drawing, Picture 2 = the stance drawing Marco accepted
  body  Picture 1 = the accepted stance drawing, Picture 2 = Mature's drawing, without the swap LoRA: only arms and head change
  grid  all nine drawings in one picture, from the accepted drawing
  sheet the same, from the character sheet (this one worked)
  high  the whole high kick in one picture, from the character sheet
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
m = import_module("estela-moves")
REL, LF = "studio/outputs/last-fare/estela-16-guides", ROOT / "studio/outputs/last-fare"
SIDE, SCALE, CELL, SMALL, KICK = 1024, 900 / 105, 512, 4.3, 3.9
DRESS = m.LOOK[m.LOOK.index("She is a mature"):m.LOOK.index("Painted style")].replace(" of <Picture 2>", "")
SFW = "A tasteful, fully clothed, family-friendly illustration. "
END = "Same painted style. Draw only one figure, on the same plain grey background."


def clean(src, name):
    """Without the thin line the model paints along the edge of a picture."""
    a = np.array(Image.open(src).convert("RGB"))
    ground = np.median(a[20:60].reshape(-1, 3), axis=0)
    a[:10], a[-10:], a[:, :10], a[:, -10:] = ground, ground, ground, ground
    Image.fromarray(a).save(ROOT / REL / name)
    return f"{REL}/{name}"


def main():
    (ROOT / REL).mkdir(parents=True, exist_ok=True)
    c = m.Character(sys.argv[1])
    keys = list(dict.fromkeys(tuple(f["sprite"]) for f in c.actions[0]))
    sprites = c.images(set(keys))
    first = sprites[keys[0]][0].convert("RGBA").getbbox()  # the accepted drawing was made from this one, centred, feet at 964
    ax, ay = sprites[keys[0]][1]
    axis = (1024 - (first[2] - first[0]) * SCALE) / 2 + (ax - first[0]) * SCALE, 964 - (first[3] - ay) * SCALE
    grid, guides = Image.new("RGB", (CELL * 3, CELL * 3), m.BG), []
    for n, k in enumerate(keys, 1):
        im, (x, y) = sprites[k]
        im, pic = im.convert("RGBA"), Image.new("RGB", (SIDE, SIDE), m.BG)
        for canvas, s, at in ((pic, SCALE, axis), (grid, SMALL, ((n - 1) % 3 * CELL + 262, (n - 1) // 3 * CELL + 480))):
            big = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            canvas.paste(big, (round(at[0] - x * s), round(at[1] - y * s)), big)
        pic.filter(ImageFilter.GaussianBlur(4)).save(ROOT / REL / f"stance-{n}.png")
        guides.append(f"{REL}/stance-{n}.png")
    grid.filter(ImageFilter.GaussianBlur(2)).save(ROOT / REL / "grid.png")
    accepted = clean(LF / "estela-14-poses/sheet12/stance/stance_00003_.png", "accepted.png")
    behind = clean(LF / "estela-15-moves/sheet12/frame-13/frame-13_00002_.png", "behind.png")

    def batch(name, label, concepts, tries, note, **more):
        model = {"ckpt": "-", "cfg": 1.0, "label": label, "char_lora_strength": more.pop("lora", 1.0)}
        b = {"name": f"last-fare/estela-16-{name}", "workflow": "studio/workflows/minimax-h3-character-swap.api.json", "note": note, "batches_per_cell": tries, "batch_size": 1,
             "steps": 6, "sampler": "euler", "scheduler": "simple", "width": SIDE, "height": SIDE, "seed_base": 20270101, "same_seeds": True, "prefix": "", "negative": "",
             "models": {name: model}, "concepts": concepts, **more}
        (ROOT / f"studio/batches/estela-16-{name}.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")

    pose = (SFW + "Replace the woman in <Picture 1> with the woman of <Picture 2>. Keep the pose of the arms, hands and head of <Picture 1>. Her feet, shoes, legs, skirt, belt, size and place "
            "in the picture are exactly those of <Picture 2>. " + DRESS + m.FRONT + END)
    body = (SFW + "Edit <Picture 1>: keep the same woman, face, hair, dress, skirt, legs, shoes, feet, size, place and background exactly as they are. Change only her arms, hands and the tilt of her "
            "head and shoulders, so that they match the pose of the fighter in <Picture 2>. Take nothing else from <Picture 2>: not her hair, clothes or colours. " + END)
    grids = (SFW + "Replace the woman in all nine figures of <Picture 1> with the woman of <Picture 2>. Keep exactly nine separate figures, in three rows of three, each in its own place, with the same "
             "size and the same pose of arms, hands and head as in <Picture 1>. It is one animation: her face, hair, dress, skirt, legs and feet are identical in all nine, only the arms and head move "
             "slightly. " + DRESS + m.FRONT + "Same painted style, on one plain grey background, no lines or borders between the figures.")
    kick = (SFW + "Replace the woman in <Picture 1> with the woman of <Picture 2>, who is seen from behind. Keep the exact pose, position, size and direction of <Picture 1>. " + DRESS +
            "We see only her back: the closed back of the dress, no neckline and no chest. The back of her blonde head is towards us and her face is hidden. The belt is plain black, with no buckle. "
            "Her kicking leg comes down at the right, half hidden by the open skirt, one arm stretched down to the left. " + END)
    batch("pose", "Mature's pose first", {f"frame-{n}": {"title": f"stance {n}", "reference": g, "reference2": accepted, "text": pose} for n, g in enumerate(guides, 1)}, 2, "Steady stance, way 1.")
    batch("body", "Estela's drawing first", {f"frame-{n}": {"title": f"stance {n}", "reference": accepted, "reference2": g, "text": body} for n, g in enumerate(guides, 1)}, 2, "Steady stance, way 2.", lora=0.0)
    batch("grid", "Nine in one picture", {"stance": {"title": "Stance, nine in one", "reference": f"{REL}/grid.png", "reference2": accepted, "text": grids}}, 4, "Steady stance, way 3.",
          width=CELL * 3, height=CELL * 3)
    # with the accepted drawing as Picture 2 the model copied it nine times and she stood still: the sheet has no such pose to copy
    free = (SFW + "Replace the woman in all nine figures of <Picture 1> with the woman from the character sheet in <Picture 2>. Keep exactly nine separate figures, in three rows of three, each in "
            "its own place and at the same size. It is one animation: each figure keeps its own pose from <Picture 1>, and the arms, hands, shoulders and head are different in each. Her face, hair, "
            "dress and skirt are the same in all nine, and her feet stand in the same place. " + DRESS + m.FRONT + "Painted style of <Picture 2>, on one plain grey background, no lines or borders.")
    batch("sheet", "Nine in one, from sheet 12", {"stance": {"title": "Stance, nine in one", "reference": f"{REL}/grid.png", "reference2": m.SHEET, "text": free}}, 4, "Steady stance, way 4.",
          width=CELL * 3, height=CELL * 3)
    # the whole high kick the same way; the ninth figure is the stance, so that no cell is empty
    kicks = list(dict.fromkeys(tuple(f["sprite"]) for f in c.actions[250]))[:8] + keys[:1]
    sprites, high = c.images(set(kicks)), Image.new("RGB", (CELL * 3, CELL * 3), m.BG)
    for i, k in enumerate(kicks):
        im, (x, y) = sprites[k]
        big = im.convert("RGBA").resize((round(im.width * KICK), round(im.height * KICK)), Image.LANCZOS)
        high.paste(big, (round(i % 3 * CELL + 126 - x * KICK), round(i // 3 * CELL + 470 - y * KICK)), big)
    high.filter(ImageFilter.GaussianBlur(2)).save(ROOT / REL / "kick-grid.png")
    all_kick = (SFW + "Replace the woman in all nine figures of <Picture 1> with the woman from the character sheet in <Picture 2>. Keep exactly nine separate figures, in three rows of three, each in "
                "its own place and at the same size. It is one animation of a high kick: each figure keeps its own exact pose and direction from <Picture 1>, its arms, legs and the swing of its skirt. "
                "First row: she steps to the right; seen from behind she lifts her knee; seen from behind she kicks high to the right. Second row, all three seen from behind with her back to us: she "
                "kicks high; the kicking leg comes down half hidden by the open skirt; she stands on one leg with the other knee bent. Third row: she turns back towards us; she faces us with her legs "
                "apart; she stands on guard. Her face, hair and dress are the same in all nine. " + DRESS + "The star buckle is only at the front of the belt; from behind the belt is plain. "
                "Painted style of <Picture 2>, on one plain grey background, no lines or borders.")
    batch("high", "The whole kick in one, from sheet 12", {"kick": {"title": "High kick, all in one", "reference": f"{REL}/kick-grid.png", "reference2": m.SHEET, "text": all_kick}}, 4,
          "High kick, drawn in one picture.", width=CELL * 3, height=CELL * 3)
    batch("kick", "Seen from behind", {"frame-14": {"title": "250,4", "reference": f"{m.REL}/14.png", "reference2": behind, "text": kick}}, 4, "The kick drawing that turned the wrong way.")
    print("stance axis", [round(v, 1) for v in axis], "scale", round(SCALE, 3))


if __name__ == "__main__":
    main()
