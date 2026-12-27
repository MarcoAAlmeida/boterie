"""Puts Estela's settled face on full-length pictures: cuts the head out large, and pastes the redrawn head back. Runs locally.

Usage: python studio/scripts/estela-heads.py cut      crops to outputs/last-fare/estela-6-crops/, positions in boxes.json
       python studio/scripts/estela-heads.py swap     pastes the head of the chosen portrait on each crop (then batch estela-6-blend)
       python studio/scripts/estela-heads.py paste    every try of the batch estela-6-blend, to outputs/last-fare/estela-6-pasted/qwen/
Asking the model to swap the face (batch estela-6-heads) left the old one nearly as it was; hence "swap".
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

FACE = ROOT / "studio/characters/estela/picks-3/typewriter.png"
OUTLINE = [(298, 260), (300, 215), (315, 178), (340, 170), (345, 130), (375, 80), (410, 50), (460, 38), (510, 37), (570, 50), (620, 68),
           (660, 85), (675, 110), (676, 130), (668, 155), (688, 185), (692, 220), (680, 250), (695, 265), (695, 290), (708, 312), (700, 350),
           (665, 390), (640, 430), (610, 452), (580, 448), (560, 465), (530, 470), (490, 465), (450, 450), (410, 425), (398, 405),
           (385, 400), (375, 412), (345, 400), (318, 380), (310, 350), (305, 310)]
# in each crop: middle of the old head, its top and chin; for long hair, how far down it hangs
OLD = {"day": (530, 186, 678, 0), "coat-dress": (504, 150, 646, 0), "evening": (478, 116, 608, 0), "riding-breeches": (530, 109, 634, 0),
       "riding-skirt": (491, 129, 582, 720)}


def swap():
    face = Image.open(FACE).convert("RGB")
    mask = Image.new("L", face.size, 0)
    ImageDraw.Draw(mask).polygon(OUTLINE, fill=255)
    box = (290, 25, 720, 480)
    face, mask = face.crop(box), mask.filter(ImageFilter.GaussianBlur(1.5)).crop(box)
    out = LF / "estela-6-swapped"
    out.mkdir(parents=True, exist_ok=True)
    for name, (mid, top, chin, hangs) in OLD.items():
        im = Image.open(CROPS / f"{name}.png")
        # paint the old hair out with the background beside it
        hide = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(hide)
        h = chin - top
        d.rounded_rectangle((mid - .62 * h, top - 40, mid + .62 * h, chin - .06 * h), 150, fill=255)
        if hangs:
            d.rectangle((mid - .68 * h, chin - 160, mid - 95, hangs), fill=255)
            d.rectangle((mid + 95, chin - 160, mid + .68 * h, hangs), fill=255)
        ground = im.crop((20, 60, 150, 190)).resize((1, 1), Image.BOX).getpixel((0, 0))
        im.paste(ground, (0, 0), hide.filter(ImageFilter.GaussianBlur(4)))
        k = 1.06 * h / 433
        f, m = (v.resize((round(v.width * k), round(v.height * k)), Image.LANCZOS) for v in (face, mask))
        im.paste(f, (round(mid - (503 - box[0]) * k), round(chin + 6 - (470 - box[1]) * k)), m)
        im.save(out / f"{name}.png")


def picture(name):
    folder, n, *_ = HEADS[name]
    return Image.open(sorted((LF / folder).glob("*.png"))[n]).convert("RGB")


def main():
    if sys.argv[1] == "swap":
        return swap()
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
        for f in sorted((LF / "estela-6-blend/qwen" / name).glob("*.png")):
            full = im.copy()
            full.paste(Image.open(f).convert("RGB").resize((side, side), Image.LANCZOS), (x, y), mask)
            full.save(out / f.name)


if __name__ == "__main__":
    main()
