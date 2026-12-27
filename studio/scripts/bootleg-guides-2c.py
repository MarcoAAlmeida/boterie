"""Third pass of Bootleg Dalva's motion test: the Hadouken without the word fireball (the model drew fire), and an entrance in which
the cape leaves as a drawing of its own. Image 2 is now a good fighting stance from the first pass, at the drawings' own scale:
a large face there was sometimes copied into a frame. Run after bootleg-guides.py."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
LAST = ROOT / "studio/outputs/last-fare"
SRC, OUT = LAST / "bootleg-2-guides", LAST / "bootleg-2c-guides"
GOOD = LAST / "bootleg-2/qwen/stance-1-face/stance-1-face_00004_.png"  # its top left frame
HANDS = {
    "hadouken-1": "Top left: one open hand raised in front of her chin, the other at her hip. Top right, bottom left and bottom right: she winds up, leaning back, both gloved hands "
                  "together at her hip on the left side, cupped one above the other like holding an invisible ball, elbows bent; the space between the hands is empty grey.",
    "hadouken-2": "Top left and top right: a deep lunge to the right, BOTH arms stretched straight out to the right side by side, both wrists together, both open palms pushed forward, "
                  "one hand pointing up and the other pointing down. Bottom left: the same lunge, both arms still stretched out, hands relaxing. Bottom right: both fists raised near her chin.",
    "entrance": "Top left: she wears a long black cape with an oxblood-red lining over both shoulders, open in front, one hand raised to her head. Top right: she still wears the cape, one hand at its "
                "collar. Bottom left and bottom right: no cape at all, only the jacket; one arm stretched out to the right with an open, empty hand, as if she had just thrown something away.",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = json.loads((ROOT / "studio/batches/bootleg-2.json").read_text("utf-8"))
    good = Image.open(GOOD).convert("RGB")
    good = good.resize((1024, 1024), Image.LANCZOS).crop((100, 0, 412, 508))
    guard = Image.new("RGB", (1024, 1024), good.getpixel((3, 3)))
    guard.paste(good, (356, 258))
    guard.save(OUT / "ref-guard.png")
    cape = Image.open(LAST / "bootleg-1/qwen/c-overcoat/c-overcoat_00002_.png").convert("RGB")
    cape = cape.resize((round(cape.width * 1024 / cape.height), 1024), Image.LANCZOS)
    ImageDraw.Draw(cape).rectangle((0, 0, cape.width, 165), fill=cape.getpixel((5, 5)))
    both = Image.new("RGB", (1024, 1024), good.getpixel((3, 3)))
    both.paste(good, (100, 258))
    c = cape.crop((cape.width // 2 - 232, 140, cape.width // 2 + 232, 1024)).resize((252, 480), Image.LANCZOS)
    both.paste(c, (640, 270))
    both.save(OUT / "ref-guard-cape.png")
    concepts = {}
    for name, hands in HANDS.items():
        a = np.array(Image.open(SRC / f"{name}.png").convert("RGB")).astype(int)
        blue = (a[..., 2] > a[..., 0] + 14) & (a[..., 2] > a[..., 1] + 10)
        lum = a.mean(-1)
        a[blue] = np.stack([lum * .75, lum * .75, lum * .82], -1)[blue]
        im = Image.fromarray(a.astype(np.uint8))
        anim = json.loads((SRC / f"{name}.anim.json").read_text("utf-8"))
        if name == "entrance":  # the cap in her hand would come back as something else
            d = ImageDraw.Draw(im)
            for n, x0 in ((2, 128), (3, 166)):
                s = anim["scale"]
                w = {2: 219, 3: 256}[n]
                x = 150 - round(72 * s) + 20
                y = 256 - round(408 * s) // 2
                d.rectangle((n % 2 * 512 + x + x0 * s, 512 + y - 4, n % 2 * 512 + x + w * s + 8, 512 + y + {2: 46, 3: 56}[n] * s), fill=(200, 200, 200))
            for box in ((294, 580, 345, 602), (852, 590, 900, 625)):  # what is left of the brim, past her fingers
                d.rectangle(box, fill=(200, 200, 200))
        im.save(OUT / f"{name}.png")
        (OUT / f"{name}.anim.json").write_text(json.dumps(anim) + "\n", "utf-8")
        old = b["concepts"][f"{name}-{'cape' if name == 'entrance' else 'face'}"]["text"]
        tail = old[old.index("Replace the yellow uniform"):]
        ref = "guard-cape" if name == "entrance" else "guard"
        text = (f"Redraw the four drawings in image 1, four moments of one movement of the same woman, in the same 2 by 2 layout. {hands} Keep exactly the same pose, arms, hands, legs, size, place "
                f"and direction as image 1 in every one of the four. Image 2 shows the same woman in her new clothes{' and, at the right, the cape' if name == 'entrance' else ''}: copy her face, mask, hair and "
                f"clothes from it, never that pose. " + tail.replace("Replace the yellow uniform and cap:", "Replace the yellow jacket, the cap, the wide trousers and the low shoes in all four drawings:")
                + " Only the woman, no effects, no objects, no light.")
        concepts[f"{name}-{ref}"] = {"reference": f"studio/outputs/last-fare/bootleg-2c-guides/{name}.png", "reference2": f"studio/outputs/last-fare/bootleg-2c-guides/ref-{ref}.png",
                                     "title": f"{name}, third pass", "text": text}
    b.update(name="last-fare/bootleg-2c", concepts=concepts, seed_base=20261228, batches_per_cell=2, note="The Hadouken with empty hands (the game draws the ball), and the entrance.")
    (ROOT / "studio/batches/bootleg-2c.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")
    print(list(concepts))


if __name__ == "__main__":
    main()
