"""Guides for the kata film: King and Dalva side by side on the pier, doing the same move from King's game frames.

Writes studio/outputs/last-fare/kata-guides/<shot>.png and studio/batches/last-fare-kata-3.json. Three moves, a first
and a last picture each, for a first-frame/last-frame video model.
Usage: python -X utf8 studio/scripts/kata-guides.py   (after ikemen-build.py and the batch last-fare-kata-plate)
"""
import importlib.util
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
LF = ROOT / "studio/outputs/last-fare"
OUT = LF / "kata-guides"
SHOTS = {"kick-1": ("255-6", "Both stand on one leg with the other knee pulled up high to the chest, fists up."),
         "kick-2": ("255-7", "Both stand on one leg and kick high to the right, the kicking leg stretched out straight."),
         "punch-1": ("200-0", "Both stand upright in the same stance, one fist back at the chest, ready to punch, King exactly as tall as in the first picture."),
         "punch-2": ("200-2", "Both punch to the right, the arm stretched out straight at shoulder height."),
         "defense-1": ("0-0", "Both stand upright in the same fighting stance, both fists up, King exactly as tall as in the first picture."),
         "defense-2": ("120-0", "Both block: forearms raised in front of the face, the front knee lifted as a shield.")}
SIZE, FEET, WHERE = 4.6, 712, (330, 900)


def module(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / f"studio/scripts/{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def dalva(frame, king):
    """Her drawing of the frame, at the size of the enlarged King frame; a try of the second set if there is no pick."""
    f = LF / f"dalva-sprites/{frame}.png"
    if f.exists():
        im = Image.open(f)
    else:
        s = next(s for s in json.loads((LF / "ikemen-set-2/sheets.json").read_text()) if frame in s["new"])
        path = sorted((LF / "last-fare-ikemen-set-2/half" / s["sheet"]).glob("*_.png"))[0]
        im = Image.fromarray(module("ikemen-build").cut((str(path), s["cells"].index(frame), s["turned"], None, None)))
        im = im.crop(im.getbbox())
    k = SIZE / 3.7
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plate = Image.open(sorted((LF / "last-fare-kata-plate").glob("**/*_.png"))[0]).convert("RGB")
    concepts = {}
    for shot, (frame, pose) in SHOTS.items():
        im = plate.copy()
        king = Image.open(LF / f"ikemen-king/{frame}.png").convert("RGBA")
        king = king.crop(king.getbbox())
        big = king.resize((round(king.width * SIZE), round(king.height * SIZE)), Image.LANCZOS)
        for x, fig in zip(WHERE, (big, dalva(frame, king))):
            im.paste(fig, (x - 120, FEET - fig.height), fig)
        im.save(OUT / f"{shot}.png")
        concepts[shot] = {"reference": f"studio/outputs/last-fare/kata-guides/{shot}.png", "reference2": "studio/outputs/last-fare/ikemen-art-refs/king.png", "text": (
            "Two women practise a kata next to each other on a pier at dawn, a yellow taxi with its headlights on behind them. The two figures in the first "
            f"picture are rough: paint them properly into the scene, in the same place, size and pose, both facing right. {pose} "
            "On the left King, the woman of the second picture: short feathered blonde hair with a side parting, tousled, loose bangs, exactly the hair of the "
            "second picture, white shirt, black bow tie, crimson vest, long crimson trousers, crimson fingerless gloves, white shoes. On the right dalvanina: jet-black 1950s wavy hair, yellow flat-topped "
            "peaked cap with a black visor, buttoned yellow jacket without a belt, long dark navy trousers, black gloves, black shoes, face and eyes clearly visible, "
            "red lips. The pier, taxi, sea, sky and camera stay exactly as they are. Shadows under their feet. 1950s pulp magazine cover painting, "
            "bold dark outlines, visible brush strokes. No text, no signature.")}
    # the teacher scene: King stops Dalva's high kick (she faces left)
    im = plate.copy()
    king = Image.open(LF / "ikemen-king/195-1.png").convert("RGBA")
    king = king.crop(king.getbbox())
    her = dalva("255-7", None).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    big = king.resize((round(king.width * SIZE), round(king.height * SIZE)), Image.LANCZOS)
    im.paste(big, (330, FEET - big.height), big)
    im.paste(her, (590, FEET - her.height), her)
    im.save(OUT / "sifu.png")
    text = concepts["kick-2"]["text"]
    text = text.replace("Two women practise a kata next to each other", "A teacher trains her student").replace("both facing right. " + SHOTS["kick-2"][1], (
        "facing each other. King, the calm teacher, faces right and holds up one open hand to stop the kick. Dalvanina, the student, faces left and kicks high "
        "at that hand, her leg stretched out straight."))
    concepts["sifu"] = {"reference": "studio/outputs/last-fare/kata-guides/sifu.png", "reference2": concepts["kick-2"]["reference2"], "text": text}
    b = json.loads((ROOT / "studio/batches/last-fare-kata-2.json").read_text(encoding="utf-8"))
    b.update(name="last-fare/last-fare-kata-3", note="The kata film: three moves, first and last picture.", concepts=concepts)
    (ROOT / "studio/batches/last-fare-kata-3.json").write_text(json.dumps(b, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
