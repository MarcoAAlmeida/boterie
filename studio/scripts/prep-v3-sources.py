"""Prepares the jah-v3 bootstrap sources from the reference-sheet crops (runs locally).

Each crop is enlarged onto a white canvas at SDXL size (832x1216 portrait, or 1216x832 for the
lying/dash pose), ready for an img2img clean-up pass on the pod. Writes
studio/outputs/jah/jah-v3-src/<crop>.png, plus studio/batches/jah-v3-clean.json (one concept per crop,
with its own reference image and caption) and review.jpg.

Captions: pose, view and expression only, never his looks, so the look binds to "jahlion".
Usage: python studio/scripts/prep-v3-sources.py
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
CROPS = ROOT / "studio/outputs/jah/jah-crops"
OUT = ROOT / "studio/outputs/jah/jah-v3-src"

# crop -> caption (pose / view / expression). "tall": longer-legged body type in the sheet.
CAPTIONS = {
    "jah01": "front view, standing, smile, looking at viewer",
    "jah02": "from behind, standing",
    "jah03": "from behind, standing, tail",
    "jah04": "front view, standing, open mouth, smile, looking at viewer",
    "jah07": "front view, standing, smile, one eye closed",
    "jah08a": "three-quarter view, standing, hand on hip, smile, tall",
    "jah09": "three-quarter view, walking, smirk, half-closed eyes",
    "jah10": "three-quarter view, standing, open mouth, looking at viewer",
    "jah11": "front view, standing, hands in pockets, one eye closed, tall",
    "jah12": "front view, standing, grin, fang",
    "jah13": "three-quarter view, walking, smug, grin",
    "jah14": "lying on stomach, eyes closed, smile",
    "jah15": "front view, standing, open mouth, smile, fang",
    "jah16": "three-quarter view, standing, smile",
    "jah17": "front view, standing, open mouth, smile",
    "jah18": "front view, standing, hands in pockets, tall",
    "jah19": "front view, standing, looking to the side",
    "jah20": "three-quarter view, standing, smirk, half-closed eyes",
    "jah21": "three-quarter view, standing, smug, half-closed eyes",
}
WIDE = {"jah14"}

OUT.mkdir(parents=True, exist_ok=True)
concepts = {}
thumbs = []
for name, cap in CAPTIONS.items():
    im = Image.open(CROPS / f"{name}.png").convert("RGB")
    W, H = (1216, 832) if name in WIDE else (832, 1216)
    s = min((W * 0.86) / im.width, (H * 0.86) / im.height)
    big = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), "white")
    canvas.paste(big, ((W - big.width) // 2, H - big.height - round(H * 0.05)))
    canvas.save(OUT / f"{name}.png")
    concepts[name] = {"text": cap + ", full body", "reference": f"studio/outputs/jah/jah-v3-src/{name}.png"}
    t = canvas.copy()
    t.thumbnail((180, 260))
    d = ImageDraw.Draw(t)
    d.text((4, 4), name, fill="black")
    thumbs.append(t)

sheet = Image.new("RGB", (190 * 10, 270 * ((len(thumbs) + 9) // 10)), "white")
for i, t in enumerate(thumbs):
    sheet.paste(t, ((i % 10) * 190, (i // 10) * 270))
sheet.save(OUT / "review.jpg", quality=88)

batch = {
    "name": "jah-v3-clean",
    "note": "img2img clean-up of the reference crops (enlarged): sharper detail at SDXL size, mint ears. "
            "Two denoise levels; Marco picks one per crop for the v3a bootstrap dataset.",
    "workflow": "studio/workflows/sdxl-img2img.api.json",
    "batches_per_cell": 1,
    "width": 832,
    "height": 1216,
    "batch_size": 2,
    "steps": 28,
    "sampler": "euler_ancestral",
    "scheduler": "normal",
    "seed_base": 20261123,
    "negative": "nsfw, worst quality, old, early, low quality, lowres, signature, username, logo, text, "
                "watermark, bad hands, mutated hands, ambiguous form, semi-anthro, scarf, cannabis, marijuana, "
                "cannabis leaf, joint, bong, muzzle (object), mask, muzzle guard, purple ears, multicolored ears, "
                "multiple views, reference sheet, color swatches",
    "prefix": "masterpiece, best quality, newest, absurdres, highres, safe, anthro, furry, male, lion, solo, "
              "chibi, huge fluffy spiky crimson red mane, mane covering chest, light orange fur, cream snout, "
              "small dark nose, brown eyes, mint green inner ears, lion tail with crimson tuft, "
              "light blue denim jacket, white t-shirt, dark navy jeans, red sneakers, flat color, thin outlines, "
              "white background, simple background, ",
    "models": {
        "d35": {"ckpt": "NoobAI-XL-v1.0.safetensors", "cfg": 5.5, "denoise": 0.35},
        "d50": {"ckpt": "NoobAI-XL-v1.0.safetensors", "cfg": 5.5, "denoise": 0.5},
    },
    "concepts": concepts,
}
(ROOT / "studio/batches/jah-v3-clean.json").write_text(json.dumps(batch, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"{len(concepts)} sources in {OUT}; batch studio/batches/jah-v3-clean.json")
