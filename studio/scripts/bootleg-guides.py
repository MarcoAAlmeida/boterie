"""Guides and batch for Bootleg Dalva's motion test: five of Dalva's moves as 2x2 sheets. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/bootleg-guides.py C:/Games/Pulp-Fight/chars/Dalva
Writes studio/outputs/last-fare/bootleg-2-guides/<sheet>.png with its <sheet>.anim.json (for feedback-page.py's players),
the pictures of her that go in as image 2, and studio/batches/bootleg-2.json.
Image 2 is never a whole standing figure: in round 1 the model copied its stance. "face" is her head only; "outfit"
has the clothes beside it, small and headless (large, they were copied into the sheet). The entrance's image 2 also has the cape.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "studio/scripts"), str(ROOT.parent / "jaime/research/ikemen")]
import ikemen_sff  # noqa: E402

LAST = ROOT / "studio/outputs/last-fare"
OUT = LAST / "bootleg-2-guides"
BG = (200, 200, 200)
# sheet: the frames as (group, item, ticks on screen, height above the ground), and what the text says about them
SHEETS = {
    "stance-1": ([(0, 0, 6, 0), (0, 1, 8, 0), (0, 2, 6, 0), (0, 3, 5, 0)],
                 "She stands on guard with both fists raised in front of her face, her front knee bent and heel lifted; the four are almost identical.",
                 "calm and alert, mouth closed, eyes fixed on the opponent at the right"),
    "stance-2": ([(0, 4, 3, 0), (0, 5, 4, 0), (0, 6, 4, 0), (0, 0, 6, 0)],
                 "She stands on guard with both fists raised in front of her face, her front knee bent and heel lifted; the four are almost identical.",
                 "calm and alert, mouth closed, eyes fixed on the opponent at the right"),
    "kick-1": ([(240, 0, 2, 0), (240, 1, 2, 0), (240, 2, 2, 0), (240, 3, 4, 0)],
               "She spins into a high kick. Top left: her chest is towards us. Top right, bottom left and bottom right: her back is turned to us, we see "
               "the plain back of her jacket with the belt across it, no lapels, no buttons, no turtleneck.",
               "concentrated and fierce, teeth clenched"),
    "kick-2": ([(240, 4, 4, 0), (240, 5, 5, 0), (240, 6, 4, 0), (10, 0, 4, 0)],
               "She ends a high kick and comes back on guard. In all four her chest is towards us.",
               "concentrated and fierce, teeth clenched"),
    "fall-1": ([(5030, 0, 6, 0), (5030, 20, 8, 0), (5030, 40, 8, 0), (5040, 0, 5, 0)],
               "She is knocked backwards through the air: leaning back, then flat on her back, then head down with her legs up, then landing on her shoulders. "
               "She never looks at us: her head is thrown back and her face is seen from the side.",
               "shocked, mouth open, looking up and away from us"),
    "fall-2": ([(5040, 1, 8, -20), (5040, 2, 4, 0), (5040, 4, 4, 0), (5040, 10, 20, 0)],
               "She bounces and ends lying flat on her back. She never looks at us: her face points up and is seen from the side.",
               "in pain at first, then unconscious with closed eyes"),
    "hadouken-1": ([(1600, 0, 3, 0), (1600, 1, 3, 0), (1600, 2, 4, 0), (1600, 5, 5, 0)],
                   "She gathers energy for a fireball: in the last three both gloved hands are cupped at her hip, at the left, one above the other, palms facing "
                   "each other, with nothing between them, only the grey background.",
                   "concentrated, lips pressed together, eyes fixed on the opponent at the right"),
    "hadouken-2": ([(1600, 6, 8, 0), (1600, 8, 12, 0), (1600, 10, 5, 0), (1600, 12, 8, 0)],
                   "She lunges and throws a fireball with both palms. Top left and top right: both arms straight out to the right, wrists together, one hand pointing "
                   "up and the other down, open palms facing right. Bottom left: she pulls the arms back. Bottom right: fists up again. No fireball, no light.",
                   "fierce, shouting with her mouth open, eyes fixed on the opponent at the right"),
    "entrance": ([(190, 0, 24, 0), (190, 3, 8, 0), (190, 5, 8, 0), (190, 6, 24, 0)],
                 "There is no yellow cap in the new picture; instead she takes off the long black cape with the oxblood-red lining of image 2. Top left: she wears the cape "
                 "over both shoulders, her raised hand at its collar. Top right: she pulls it off, it slides from her shoulders. Bottom left: the cape is off and swings "
                 "from her raised hand at the right, its red lining showing. Bottom right: her arm is stretched out to the right and the whole cape hangs from that hand; "
                 "nothing on her shoulders.",
                 "cool and amused, a small smile, eyes on the opponent at the right"),
}
SUIT = ("a fitted black leather jacket, buttoned shut over the chest, with wide lapels and the collar turned up; a black leather belt with a square buckle is worn around the outside "
        "of the jacket at the waist, and below the belt the jacket continues and flares over the hips, down to the top of the thighs, longer than the yellow one; "
        "only the neck of a dark charcoal turtleneck shows at the collar; "
        "oxblood-red leather gloves; slim black trousers tucked into shiny black knee-high leather boots with a low solid heel")
FACE = "arched dark eyebrows, grey-blue eyes, jet-black 1950s waves to the jaw, small gold earrings, bright red lips"
MASK = ("a plain matte black band over her eyes, the same in every drawing: smooth, no shine, no ornament, two almond-shaped eyeholes, tied behind her head; "
        "her eyes are clearly visible through it. No hat, no cap, nothing shading her face")
STYLE = ("Fully dressed, never revealing. Polished 1950s pulp comic illustration: clean confident dark outline, crisp modelled light, rich blacks with visible "
         "blue-grey light on every fold so that the figure reads. Plain light grey background, no shadow, no text, no frame lines.")


def smooth(im, s):
    flat = Image.new("RGB", im.size, BG)
    flat.paste(im, (0, 0), im)
    return flat.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def sheet(sprites, name, frames):
    pics = [sprites[g, i] for g, i, _, _ in frames]
    s = min(1.15, *(484 / max(im.size) for im, _ in pics))
    boxes = [(-ax, up - ay, im.width - ax, up - ay + im.height) for (im, (ax, ay)), (_, _, _, up) in zip(pics, frames)]
    left, top = min(b[0] for b in boxes) - 10, min(b[1] for b in boxes) - 10
    w, h = (round(v * s) for v in (max(b[2] for b in boxes) + 10 - left, max(b[3] for b in boxes) + 10 - top))
    out, cells = Image.new("RGB", (1024, 1024), BG), []
    for n, ((im, _), b, f) in enumerate(zip(pics, boxes, frames)):
        pic = smooth(im, s)
        x, y = 256 - pic.width // 2, 256 - pic.height // 2
        if name == "entrance":  # room for the cape at the right
            x = 150 - round(sprites[f[0], f[1]][1][0] * s) + 20
        out.paste(pic, (n % 2 * 512 + x, n // 2 * 512 + y))
        cells.append({"dx": round((b[0] - left) * s) - x, "dy": round((b[1] - top) * s) - y, "ticks": f[2]})
    if name == "entrance":  # the cape is wider than her
        w += 200
    if name == "hadouken-1":  # the game's drawings have a ring where the ball grows: the model would copy it
        for x, y in ((679, 208), (140, 710), (678, 706)):
            ImageDraw.Draw(out).ellipse((x - 17, y - 17, x + 17, y + 17), fill=BG)
    out.save(OUT / f"{name}.png")
    (OUT / f"{name}.anim.json").write_text(json.dumps({"w": w, "h": h, "scale": s, "left": left, "top": top, "cells": cells, "own": f"{name}.png", "full": "", "stills": "", "fullTicks": []}) + "\n", "utf-8")


def references():
    her = Image.open(ROOT / "studio/characters/nina/bootleg/picks-1/A20.2-c-pose-win.png").convert("RGB")
    cape = Image.open(LAST / "bootleg-1/qwen/c-overcoat/c-overcoat_00002_.png").convert("RGB")
    cape.save(OUT / "cape-whole.png")
    grey = her.getpixel((5, 5))
    head = her.crop((400, 0, 600, 185))
    one = Image.new("RGB", (1024, 1024), grey)
    one.paste(head.resize((1000, 925), Image.LANCZOS), (12, 40))
    one.save(OUT / "ref-face.png")
    cape = cape.resize((round(cape.width * 1024 / cape.height), 1024), Image.LANCZOS)
    ImageDraw.Draw(cape).rectangle((0, 0, cape.width, 165), fill=cape.getpixel((5, 5)))  # her head there has the wrong mask
    ImageDraw.Draw(her).rectangle((0, 0, 1024, 150), fill=grey)
    body = her.crop((270, 140, 720, 1024))
    caped = cape.crop((cape.width // 2 - 232, 150, cape.width // 2 + 232, 1024))
    for name, small in (("outfit", [body]), ("cape", [body, caped])):  # her head large, the clothes small and without a head
        pic = Image.new("RGB", (1024, 1024), grey)
        pic.paste(head.resize((600, 555), Image.LANCZOS), (0, 0))
        for n, s in enumerate(small):
            k = 480 / s.height
            pic.paste(s.resize((round(s.width * k), 480), Image.LANCZOS), (740 if n == 0 else 300, 530))
        pic.save(OUT / f"ref-{name}.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    keys = {(g, i) for f, _, _ in SHEETS.values() for g, i, _, _ in f}
    sprites = ikemen_sff.read(Path(sys.argv[1]) / "Sprite.sff", keys, None)
    references()
    concepts = {}
    for name, (frames, pose, mood) in SHEETS.items():
        sheet(sprites, name, frames)
        for ref, shown in (("outfit", "Image 2 shows her head, large, and apart from it her outfit, small, without a head: copy the face and the clothes, never that pose."), ("face", "Image 2 shows her head.")):
            if name == "entrance":
                if ref == "face":
                    continue
                ref, shown = "cape", "Image 2 shows her head, large, and apart from it, small and without a head, her outfit with the cape and without it: copy the face and the clothes, never those poses."
            text = (f"Redraw the four drawings in image 1, four moments of one movement of the same woman, in the same 2 by 2 layout. {pose} Keep exactly the same pose, limbs, "
                    f"size, place and direction as image 1 in every one of the four. {shown} In all four she has exactly that face, {FACE}. Replace the yellow uniform and cap: "
                    f"she wears {SUIT}. The clothes are exactly the same in all four. She also wears {MASK}. Her expression is {mood}. {STYLE}")
            rel = "studio/outputs/last-fare/bootleg-2-guides/"
            concepts[f"{name}-{ref}"] = {"reference": f"{rel}{name}.png", "reference2": f"{rel}ref-{ref}.png",
                                         "title": f"{name}, copying her {'head only' if ref == 'face' else 'head and outfit'}{' and the cape' if ref == 'cape' else ''}",
                                         "text": text}
    concepts["cape"] = {"reference": "studio/outputs/last-fare/bootleg-2-guides/cape-whole.png", "reference2": "studio/outputs/last-fare/bootleg-2-guides/cape-whole.png",
                        "title": "the cape alone, flying off",
                        "text": "Remove the woman. Draw only her empty long black cape with its oxblood-red lining, flying through the air as if just thrown to the right, crumpled and "
                                "billowing, the red lining showing in part. No person, no head, no hands, no hanger. Clean confident dark outline, crisp modelled light, rich black "
                                "with blue-grey light on the folds. Plain light grey background, no shadow, no text; the whole cape inside the picture."}
    batch = {"name": "last-fare/bootleg-2", "workflow": "studio/workflows/qwen-edit-2511-2img.api.json", "show_reference": True,
             "note": "Bootleg Dalva's motion test: the Leather Coat in five moves. Each picture is four frames; below it they move.",
             "batches_per_cell": 1, "steps": 4, "sampler": "euler", "scheduler": "simple", "negative": "", "same_seeds": True, "prefix": "",
             "models": {"qwen": {"ckpt": "-", "cfg": 1.0}}, "batch_size": 3, "concepts": concepts}
    (ROOT / "studio/batches/bootleg-2.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(concepts), "jobs,", len(concepts) * 3, "pictures ->", OUT)


if __name__ == "__main__":
    main()
