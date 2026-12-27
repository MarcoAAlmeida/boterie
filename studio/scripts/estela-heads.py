"""Puts Estela's settled face on full-length pictures: cuts the head out large, and pastes the redrawn head back. Runs locally.

Usage: python studio/scripts/estela-heads.py cut      crops to outputs/last-fare/estela-6-crops/, positions in boxes.json
       python studio/scripts/estela-heads.py paste    every try of the batch estela-6-heads, to outputs/last-fare/estela-6-pasted/qwen/
A head on a full-length picture is about 100 pixels wide, too small to hold a likeness; cut out, it gets the whole 1024.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "studio/outputs/last-fare"
CROPS = LF / "estela-6-crops"
# picture, and the square around the head as shares of the width: left, top, side
HEADS = {"day": ("estela-5-hair/qwen/day", 0, .355, .0, .36), "coat-dress": ("estela-5-outfits/qwen/coat-dress", 3, .43, .02, .36),
         "evening": ("estela-5-outfits/qwen/evening", 3, .33, .05, .36), "riding-breeches": ("estela-5-outfits/qwen/riding-breeches", 2, .33, .02, .36),
         "riding-skirt": ("estela-5-outfits/qwen/riding-skirt", 0, .33, .0, .4)}


def picture(name):
    folder, n, *_ = HEADS[name]
    return Image.open(sorted((LF / folder).glob("*.png"))[n]).convert("RGB")


def main():
    if sys.argv[1] == "cut":
        CROPS.mkdir(parents=True, exist_ok=True)
        for name, (_, _, x, y, side) in HEADS.items():
            im = picture(name)
            x, y, side = (round(v * im.width) for v in (x, y, side))
            im.crop((x, y, x + side, y + side)).resize((1024, 1024), Image.LANCZOS).save(CROPS / f"{name}.png")
        return
    for name, (_, _, x, y, side) in HEADS.items():
        im = picture(name)
        x, y, side = (round(v * im.width) for v in (x, y, side))
        mask = Image.new("L", (side, side), 0)
        e = side // 14
        ImageDraw.Draw(mask).rectangle((e, 0 if y == 0 else e, side - e, side - e), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(e / 2))
        out = LF / "estela-6-pasted/qwen" / name
        out.mkdir(parents=True, exist_ok=True)
        for f in sorted((LF / "estela-6-heads/qwen" / name).glob("*.png")):
            full = im.copy()
            full.paste(Image.open(f).convert("RGB").resize((side, side), Image.LANCZOS), (x, y), mask)
            full.save(out / f.name)


if __name__ == "__main__":
    main()
