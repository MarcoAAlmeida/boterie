"""Builds the training set of Estela's LoRA (runs locally).

Usage: python -X utf8 studio/scripts/make-dataset-estela.py
Writes studio/outputs/last-fare/lora-estela-v1/{targets,control}/NNN.png + targets/NNN.txt, as for Dalva's v2.
Only pictures Marco accepted that show the settled face (his D pictures of run 5 and what was made from them). The run 5
outfits he marked "not the same person" are left out. Captions name clothes, place, view, gaze and mood, never her face,
hair or age, so the trigger word carries those. No mirrored copies: her parting and earrings would flip.
Every full-length picture also gives a head-and-shoulders crop, because at full length her face is only about 100 pixels.
"""
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "studio/characters/estela"
OUT = ROOT / "studio/outputs/last-fare/lora-estela-v1"
CONTROL = E / "face-cold.png"
BLUE = "in a petrol-blue high-collared dress"
WHOLE = (0, 0, 1, 1)
UNSIGNED = (0, 0, 1, .955)  # cuts off the painted signature
# picture, part of it to use (left, top, right, bottom), caption
PICKS = [
    ("picks-3/typewriter.png", WHOLE, "in a blue suit, sitting with a newspaper, three-quarter view, looking sideways at the viewer, cold closed-mouth smile, grey painted background"),
    ("picks-3/portrait-a.png", WHOLE, "head and shoulders, smiling broadly, painted background"),
    ("picks-3/portrait-b.png", WHOLE, "in a blue dress, waist up, three-quarter view, charming open smile, dark painted background"),
    ("picks-5/D1.1-sympathy.png", WHOLE, "in a blue suit, sitting with a newspaper, brows raised in false sympathy, soft closed-mouth smile, grey painted background"),
    ("picks-5/D2.2-sly.png", WHOLE, "in a blue suit, sitting with a newspaper, glancing sideways, sly smile, one eyebrow raised, grey painted background"),
    ("picks-5/D3.3-fury.png", WHOLE, "in a blue suit, sitting with a newspaper, cold fury, brows drawn down, lips pressed tight, grey painted background"),
    ("picks-5/D4.3-shaken.png", WHOLE, "in a blue suit, sitting with a newspaper, shaken, eyes wide, lips parted, grey painted background"),
    ("picks-5/D5.1-typewriter.png", WHOLE, "in a blue suit, typing on a black typewriter at night, a cigarette between her lips, looking down at the page, not at the viewer, desk lamp, newspaper office"),
    ("picks-5/C1.1-34-left.png", WHOLE, BLUE + " and a black belt, standing, full body, turned to the left, looking left, not at the viewer, calm, plain grey background"),
    ("picks-5/C3.3-profile.png", WHOLE, BLUE + " and a black belt, standing, full body, side profile facing left, looking ahead, calm, plain grey background"),
    ("picks-5/C4.2-back.png", WHOLE, BLUE + " and a black belt, standing, full body, seen from behind, face hidden, plain grey background"),
    ("picks-6/A2.3-coat-dress.png", UNSIGNED, "in a petrol-blue coat dress with a wide collar, white gloves, a black handbag, standing, full body, front view, faint smile, plain grey background"),
    ("picks-6/A2.3-coat-dress.png", (.3, 0, .9, .4), "in a petrol-blue coat dress with a wide collar, head and shoulders, faint smile, plain grey background"),
    ("picks-6/A4.2-riding-breeches.png", UNSIGNED, "in a petrol-blue riding jacket, white neck scarf, cream breeches and tall black boots, standing, full body, hand on her hip, front view, faint smile, plain background"),
    ("picks-6/A4.2-riding-breeches.png", (.2, 0, .8, .4), "in a petrol-blue riding jacket and a white neck scarf, head and shoulders, faint smile, plain background"),
    ("picks-6/A5.2-riding-skirt.png", UNSIGNED, "in a petrol-blue riding jacket and skirt, white neck scarf and tall black boots, standing, full body, hand on her hip, front view, faint smile, plain light grey background"),
    ("picks-6/A5.2-riding-skirt.png", (.2, 0, .8, .4), "in a petrol-blue riding jacket and a white neck scarf, head and shoulders, faint smile, plain light grey background"),
    ("picks-6/B2.2-right.png", WHOLE, BLUE + ", waist up, three-quarter view turned to the right, looking right, not at the viewer, thoughtful, plain grey background"),
    ("picks-6/B3.2-profile.png", WHOLE, BLUE + ", waist up, side profile facing right, looking ahead, calm, plain grey background"),
    ("picks-6/B4.2-laugh.png", WHOLE, "in a black velvet evening gown and a petrol-blue satin stole, a glass in her hand, laughing with her mouth open, eyes nearly closed, a cocktail party"),
    ("picks-6/B5.2-telephone.png", WHOLE, BLUE + ", waist up, listening on the telephone, looking down, not at the viewer, suspicious, an office at night"),
    ("picks-6/B6.1-smoke.png", WHOLE, "in a petrol-blue coat with a wide collar, lighting a cigarette in a dark street, looking down at the flame, her face lit from below"),
    ("picks-6/B7.2-above.png", WHOLE, BLUE + ", sitting, seen from above, reading a newspaper, looking down at it, not at the viewer"),
    ("picks-6/B9.2-walk.png", UNSIGNED, "in a petrol-blue dress with a black belt and black heels, walking to the left through a newspaper office, full body, side view, looking ahead, not at the viewer"),
    ("picks-6/B9.2-walk.png", (.25, 0, .85, .4), "in a petrol-blue dress, walking to the left through a newspaper office, waist up, side view, looking ahead, not at the viewer"),
    ("picks-6/B10.2-guard.png", WHOLE, BLUE + " split at the front, black belt, dark stockings and black ankle boots, in a fighting stance with both fists raised, full body, front view, looking at the viewer, determined, plain grey background"),
    ("picks-6/B10.2-guard.png", (.12, 0, .82, .467), BLUE + ", both fists raised, waist up, front view, looking at the viewer, determined, plain grey background"),
]


def main():
    for part in ("targets", "control"):
        (OUT / part).mkdir(parents=True, exist_ok=True)
        for old in (OUT / part).glob("[0-9][0-9][0-9].*"):
            old.unlink()
    for n, (src, box, cap) in enumerate(PICKS, 1):
        im = Image.open(E / src).convert("RGB")
        im = im.crop([round(v * s) for v, s in zip(box, im.size * 2)])
        if max(im.size) < 1000:
            im = im.resize([round(v * 1000 / max(im.size)) for v in im.size], Image.LANCZOS)
        im.save(OUT / "targets" / f"{n:03d}.png")
        (OUT / "targets" / f"{n:03d}.txt").write_text(f"Show estelavidal {cap}.", encoding="utf8")
        shutil.copy(CONTROL, OUT / "control" / f"{n:03d}.png")
    print(f"{len(PICKS)} targets from {len({p[0] for p in PICKS})} pictures in {OUT}")


main()
