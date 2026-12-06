"""Fill characters/jah/anim/raw/<anim>/ with placeholder frames cut from the reference sheet.

Placeholders only: they let the game run before real animation frames exist.
Real frames replace the files in raw/<anim>/ later; nothing else changes.

Usage: python studio/scripts/make-placeholders.py
Needs studio/outputs/jah/jah-crops/ (crops of the reference sheet).
"""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
CROPS = ROOT / "outputs" / "jah-crops"
RAW = ROOT / "characters" / "jah" / "anim" / "raw"

# animation -> list of (crop name, mirror). Every frame faces right.
PLAN = {
    "idle": [("jah01", False)],
    "run": [("jah08a", False), ("jah09", True)],
    "dash": [("jah14", False)],
    "jump": [("jah05", True)],
    "fall": [("jah07", True)],
}

for anim, frames in PLAN.items():
    out = RAW / anim
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    for i, (name, mirror) in enumerate(frames, 1):
        im = Image.open(CROPS / f"{name}.png").convert("RGB")
        if mirror:
            im = ImageOps.mirror(im)
        im.save(out / f"{i:04d}.png")
    print(anim, len(frames))
