"""Prepares the full set of Bootleg Dalva: one guide per drawing of Dalva's body, and the batch that redraws them all with the Bootleg LoRA.

Usage: python -X utf8 studio/scripts/bootleg-full.py C:/Games/Pulp-Fight/chars/Dalva <poses json of fighter-poses.py>
Writes studio/outputs/last-fare/bootleg-full-guides/<n>.png and frames.json (sprite, scale and where its axis is), and batches/bootleg-full.json.
Every frame has the same scale unless it is too big for the picture, the same seed and the same words: the pose comes from the guide alone.
"""
import json
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
import ikemen_sff  # noqa: E402

REL = "studio/outputs/last-fare/bootleg-full-guides"
SIDE, BG, SCALE = 1024, (200, 200, 200), 2.3
FIRST = [0, 20, 21, 10, 11, 200, 240, 1600]  # seen first, to stop early if something is wrong
RINGS = {(1600, 1): 2, (1600, 2): 3, (1600, 5): 4}  # the game's drawings have a ring where the ball grows: these guides are already cleaned
TEXT = ("Redraw the fighter as bootlegdalva. Keep exactly the same pose, arms, hands, fingers, legs, size, place and direction as image 1; the hands hold nothing. "
        "Replace the yellow jacket, the cap, the wide blue trousers and the low shoes: she wears a plain matte black mask band across her eyes with almond eyeholes, no hat, "
        "jet-black 1950s waves to the shoulder, a fitted black leather jacket buttoned shut with the collar turned up and a black leather belt with a square buckle, "
        "the neck of a dark charcoal turtleneck at the collar, dark oxblood-red leather gloves, slim matte charcoal trousers tucked into shiny black knee-high leather "
        "boots with a low solid heel. No motion lines. Plain grey background.")


def main():
    sff, poses = Path(sys.argv[1]) / "Sprite.sff", json.loads(Path(sys.argv[2]).read_text("utf-8"))
    d = sff.read_bytes()
    at, n = struct.unpack_from("<2I", d, 36)
    body = {struct.unpack_from("<2H", d, at + 28 * i) for i in range(n) if d[at + 28 * i + 15] == 8}
    keys = [k for x in poses["draw"] if (k := tuple(map(int, x["sprite"].split("-")))) in body]
    keys = sorted(set(keys), key=lambda k: (FIRST.index(k[0]) if k[0] in FIRST else 99, k))
    sprites = ikemen_sff.read(sff, set(keys), None)
    out = ROOT / REL
    out.mkdir(parents=True, exist_ok=True)
    frames, concepts = {}, {}
    for n, k in enumerate(keys, 1):
        im, (ax, ay) = sprites[k]
        im = im.convert("RGBA")
        s = min(SCALE, 968 / max(im.size))
        size = round(im.width * s), round(im.height * s)
        x, y = (SIDE - size[0]) // 2, (SIDE - size[1]) // 2
        if k in RINGS:
            pic = Image.open(ROOT / f"studio/outputs/last-fare/bootleg-exam-guides/{RINGS[k]}.png").convert("RGB")
        else:
            flat = Image.new("RGB", im.size, BG)
            flat.paste(im, (0, 0), im)
            pic = Image.new("RGB", (SIDE, SIDE), BG)
            pic.paste(flat.resize(size, Image.LANCZOS), (x, y))
        pic.save(out / f"{n}.png")
        frames[n] = {"sprite": k, "scale": round(s, 4), "axis": [round(x + ax * s, 1), round(y + ay * s, 1)]}
        concepts[f"frame-{n}"] = {"title": f"{k[0]},{k[1]}", "reference": f"{REL}/{n}.png", "text": TEXT}
    (out / "frames.json").write_text(json.dumps(frames) + "\n", "utf-8")
    batch = {"name": "last-fare/bootleg-full", "workflow": "studio/workflows/qwen-edit-2511-charlora.api.json", "note": "All of Bootleg Dalva's drawings.", "show_reference": True,
             "batches_per_cell": 1, "steps": 4, "sampler": "euler", "scheduler": "simple", "negative": "", "seed": 918981675, "prefix": "", "batch_size": 2,
             "models": {"a": {"ckpt": "-", "cfg": 1.0, "char_lora": "bootleg-v1-250.safetensors", "char_lora_strength": 1.5}}, "concepts": concepts}
    (ROOT / "studio/batches/bootleg-full.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(keys), "frames;", sum(f["scale"] < SCALE for f in frames.values()), "drawn smaller to fit")


if __name__ == "__main__":
    main()
