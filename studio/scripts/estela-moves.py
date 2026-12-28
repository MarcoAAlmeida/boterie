"""Prepares whole moves of Estela: one guide per drawing of Mature's animations, and the batch that redraws them from the accepted sheet.

Usage: python -X utf8 studio/scripts/estela-moves.py C:/Games/Pulp-Fight/chars/cvsmature
Writes studio/outputs/last-fare/estela-15-guides/<n>.png and frames.json, and batches/estela-15-moves.json.
Every guide has the same scale and the same ground point, so the drawings line up when they play. No GPU.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "studio/scripts"), str(ROOT.parent / "jaime/research/ikemen")]
from character import Character  # noqa: E402

REL = "studio/outputs/last-fare/estela-15-guides"
SHEET = "studio/characters/estela/picks-13/sheet-12.png"
SIDE, BG, SCALE, AXIS = 1024, (200, 200, 200), 7.6, (254, 877)
LOOK = ("A tasteful, fully clothed, family-friendly illustration. Replace the woman in <Picture 1> with the woman from the character sheet in <Picture 2>. "
        "Keep the exact pose, position, size and direction of <Picture 1>: head, arms, hands, legs and the swing of the skirt. "
        "She is a mature woman of about forty-five, with lines around her eyes and mouth, a strong jaw and a raised eyebrow, as in the large face of <Picture 2>. "
        "Her short wavy blonde hair is loose and ends above her collar, never pinned up. She wears diamond earrings and one light petrol-blue dress: V-neck with dark blue "
        "trim, long sleeves to the wrists, closed back, black belt, calf-length skirt with a plain hem, no cape. Bare legs, black pumps. "
        "Painted style of <Picture 2>. Draw only one figure, on the same plain grey background. ")
FRONT = "The star buckle is at the front of the belt. "
BACK = "We see her from behind: her back is towards us, her head is turned away, and the belt is plain black at the back, with no buckle. "
STANCE = FRONT + "She stands on guard, facing us and looking to the right, her arms raised in front of her chest."
POSE = {(250, 0): FRONT + "She steps to the right, one arm stretched out to the right and the other behind her.",
        (250, 1): BACK + "She stands on one leg, her other knee lifted to the right.",
        (250, 2): BACK + "She kicks high to the right with one leg straight, one arm stretched down to the left.",
        (250, 3): BACK + "She kicks high to the right with one leg straight, one arm stretched down to the left.",
        (250, 4): BACK + "Her kicking leg comes down at the right, half hidden by the open skirt, one arm stretched down to the left.",
        (250, 5): BACK + "She stands on one leg, her other knee bent at the left, the skirt swinging to the right.",
        (250, 6): "She turns back towards us, looking to the left, one knee lifted at the left, the skirt swinging to the right.",
        (220, 12): FRONT + "She faces us with her legs apart, both hands raised, looking to the right."}


def main():
    c = Character(sys.argv[1])
    keys = list(dict.fromkeys(tuple(f["sprite"]) for a in (0, 250) for f in c.actions[a]))
    sprites = c.images(set(keys))
    out = ROOT / REL
    out.mkdir(parents=True, exist_ok=True)
    frames, concepts = {}, {}
    for n, k in enumerate(keys, 1):
        im, (ax, ay) = sprites[k]
        im = im.convert("RGBA")
        x, y, w, h = round(AXIS[0] - ax * SCALE), round(AXIS[1] - ay * SCALE), round(im.width * SCALE), round(im.height * SCALE)
        if min(x, y) < 0 or max(x + w, y + h) > SIDE:
            sys.exit(f"{k} doesn't fit in the picture")
        big, pic = im.resize((w, h), Image.LANCZOS), Image.new("RGB", (SIDE, SIDE), BG)
        pic.paste(big, (x, y), big)
        pic.filter(ImageFilter.GaussianBlur(4)).save(out / f"{n}.png")
        frames[n] = {"sprite": k, "scale": SCALE, "axis": list(AXIS)}
        concepts[f"frame-{n}"] = {"title": f"{k[0]},{k[1]}", "reference": f"{REL}/{n}.png", "reference2": SHEET, "text": LOOK + (STANCE if k[0] == 0 else POSE[k])}
    (out / "frames.json").write_text(json.dumps(frames) + "\n", "utf-8")
    batch = {"name": "last-fare/estela-15-moves", "workflow": "studio/workflows/minimax-h3-character-swap.api.json", "note": "The whole stance and the whole high kick.",
             "batches_per_cell": 2, "batch_size": 1, "steps": 6, "sampler": "euler", "scheduler": "simple", "width": SIDE, "height": SIDE, "seed_base": 20261231,
             "same_seeds": True, "prefix": "", "negative": "", "models": {"sheet12": {"ckpt": "-", "cfg": 1.0, "label": "From sheet 12"}}, "concepts": concepts}
    (ROOT / "studio/batches/estela-15-moves.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(keys), "drawings")


if __name__ == "__main__":
    main()
