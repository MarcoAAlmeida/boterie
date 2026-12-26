"""Builds the hard-pose test for Dalva's IKEMEN GO fighter. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-pose-test.py   (after ikemen-shots.py)
Writes the guides to studio/outputs/last-fare/ikemen-guides/ and the batch to studio/batches/last-fare-ikemen-poses-1.json.
Three ways to guide the model: King's frame as it is, the same frame turned 180 degrees when she is upside
down (the result is turned back afterwards), and a grey frame, in case King's red suit and blond hair leak in.
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
KING = ROOT / "studio/outputs/last-fare/ikemen-king"
OUT = ROOT / "studio/outputs/last-fare/ikemen-guides"
SIDE, SCALE, BG = 1024, 7, (200, 200, 200)
# name: (drawing, what the pose is, guides to make)
POSES = {
    "stance": ("0-0", "standing in a fighting stance, both fists up, front knee bent", "k"),
    "kick": ("250-1", "standing on one leg, the other leg kicking high above her head", "k"),
    "crouch": ("11-0", "crouching low with one knee on the ground, both fists up", "k"),
    "tornado": ("1300-8", "in the air in a spinning kick, seen from behind, one leg tucked and the other bent back", "kg"),
    "lying": ("5040-1", "falling on her back, almost flat, head on the left, knees slightly bent", "k"),
    "handstand": ("1200-3", "upside down in a handstand, legs together pointing up, hands on the ground, seen from behind", "ktg"),
    "headfall": ("5030-50", "falling head first, body vertical and upside down, legs pointing up, arms at her sides", "kt"),
    "flip": ("42-3", "upside down in the middle of a somersault, legs up, arms folded near her head", "kt"),
    "flash": ("3110-7", "upside down in a cartwheel kick, legs spread wide in the air, one hand near the ground", "ktg"),
}
LOOK = ("a yellow flat-topped peaked cap with a glossy black visor, firmly on her head, jet-black hair in 1950s waves, "
        "red lips, gold drop earrings, a fitted yellow uniform jacket, buttoned, with brass buttons and a white collar, "
        "long dark navy trousers, black driving gloves, black low-heeled shoes")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    who = Image.open(ROOT / "studio/outputs/last-fare/refs/redo/d34.png").convert("RGB")
    left = next(x for x in range(who.width) if who.getpixel((x, 400))[0] > 200)
    right = next(x for x in reversed(range(who.width)) if who.getpixel((x, 400))[0] > 200)
    who.crop((left + 4, 4, right - 4, who.height - 4)).save(OUT / "dalva.png")
    concepts = {}
    for name, (sprite, pose, guides) in POSES.items():
        im = Image.open(KING / f"{sprite}.png").convert("RGBA")
        k = min(SCALE, 900 / im.width, 900 / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        base = Image.new("RGB", (SIDE, SIDE), BG)
        base.paste(im, ((SIDE - im.width) // 2, (SIDE - im.height) // 2), im)
        for g in guides:
            pic = {"k": base, "t": base.rotate(180), "g": base.convert("L").convert("RGB")}[g]
            tag = {"k": "king", "t": "turned", "g": "grey"}[g]
            pic.save(OUT / f"{name}-{tag}.png")
            words = "exactly the pose of the figure in image 1" if g == "t" else f"{pose}, exactly the pose of the figure in image 1"
            concepts[f"{name}-{tag}"] = {
                "reference": f"studio/outputs/last-fare/ikemen-guides/{name}-{tag}.png",
                "reference2": "studio/outputs/last-fare/ikemen-guides/dalva.png",
                "text": (f"Replace the figure in image 1 with dalvanina, the woman in image 2: {words}, same size, same place and "
                         f"same direction, full body in frame. She wears {LOOK}. Nothing of the original figure's clothes or hair "
                         "remains. Plain light grey background, no shadow, nothing else in the picture. 1950s pulp magazine "
                         "illustration, bold poster shading with a few flat tones, dark outline, dramatic light, no text."),
            }
    batch = {"name": "last-fare/last-fare-ikemen-poses-1", "workflow": "studio/workflows/qwen-edit-2511-2img-charlora.api.json",
             "note": "Can Dalva be redrawn in King's hardest poses? king = frame as is, turned = upside-down frame rotated 180, grey = no colour.",
             "batches_per_cell": 1, "batch_size": 4, "steps": 4, "sampler": "euler", "scheduler": "simple", "negative": "",
             "same_seeds": True, "prefix": "", "models": {"v2-1500": {"ckpt": "-", "cfg": 1.0, "char_lora": "dalva-v2.safetensors",
                                                                     "char_lora_strength": 1.0}}, "concepts": concepts}
    (ROOT / "studio/batches/last-fare-ikemen-poses-1.json").write_text(json.dumps(batch, indent=1) + "\n", encoding="utf-8")
    wf = json.loads((ROOT / "studio/workflows/qwen-edit-2511-2img.api.json").read_text(encoding="utf-8"))
    lora = json.loads((ROOT / "studio/workflows/qwen-edit-2511-charlora.api.json").read_text(encoding="utf-8"))
    wf["91"], wf["67"] = lora["91"], lora["67"]
    (ROOT / batch["workflow"]).write_text(json.dumps(wf, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
