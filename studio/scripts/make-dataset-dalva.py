"""Builds Dalva's LoRA training set from studio/characters/nina/dataset/ (runs locally).

Usage: python studio/scripts/make-dataset-dalva.py
Writes studio/outputs/last-fare/lora-dalva-v1/{targets,control}/NNN.png + targets/NNN.txt:
- every picked image, plus a mirrored copy (left/right words swapped in its caption);
- control/NNN.png is the face reference (face/face-roadblock.png), the same for every target,
  as the likeness guide for Qwen-Image-Edit LoRAs suggests (face crop as control, target as result);
- captions are edit instructions with the trigger "dalvanina" and only pose, view, framing,
  expression and light, never her looks (the LoRA has to tie those to the trigger).
"""
import shutil
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "studio/characters/nina/dataset"
FACE = ROOT / "studio/characters/nina/face/face-roadblock.png"
OUT = ROOT / "studio/outputs/last-fare/lora-dalva-v1"

CAP = {
    "front": "standing, full body, front view, plain light grey background",
    "34-left": "standing, full body, three-quarter view turned to the left, plain light grey background",
    "34-right": "standing, full body, three-quarter view turned to the right, plain light grey background",
    "profile": "standing, full body, side profile facing left, plain light grey background",
    "back": "standing, full body, seen from behind, plain light grey background",
    "half-front": "standing, full body, front view, calm, plain light grey background",
    "light-lamp": "standing under a street lamp on a foggy night, full body, lit from above",
    "light-dawn": "standing on a steel bridge at grey dawn, full body, cold blue light, warm glow on the horizon",
    "light-cab": "sitting at the wheel of a dark taxi at night, hands on the steering wheel, lit by city lights",
    "light-glow": "full body, looking down, face lit from below by a warm golden glow, dark background",
    "close-neutral": "head and shoulders, front view, calm expression, plain light grey background",
    "close-wary": "head and shoulders, wary expression, glancing sideways, plain light grey background",
    "close-sly": "head and shoulders, sly half-smile, plain light grey background",
    "close-startled": "head and shoulders, startled, eyes wide, mouth open, plain light grey background",
    "close-laugh": "head and shoulders, laughing, plain light grey background",
    "close-glow": "head and shoulders, looking down, plain light grey background",
    "close-34": "head and shoulders, three-quarter view turned to the left, calm, plain light grey background",
    "close-profile": "head and shoulders, side profile facing left, calm, plain light grey background",
}


def swap(t):
    return t.replace("left", "\0").replace("right", "left").replace("\0", "right")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "targets").mkdir(parents=True)
    (OUT / "control").mkdir()
    n = 0
    for p in sorted(SRC.glob("*.png")):
        key = next(k for k in sorted(CAP, key=len, reverse=True) if p.stem.startswith(k))
        im = Image.open(p).convert("RGB")
        for img, cap in ((im, CAP[key]), (ImageOps.mirror(im), swap(CAP[key]))):
            n += 1
            name = f"{n:03d}"
            img.save(OUT / "targets" / f"{name}.png")
            (OUT / "targets" / f"{name}.txt").write_text(f"Show dalvanina, {cap}.", encoding="utf8")
            shutil.copy(FACE, OUT / "control" / f"{name}.png")
    print(n, "pairs in", OUT)


main()
