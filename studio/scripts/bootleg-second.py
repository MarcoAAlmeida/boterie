"""Bootleg Dalva's second pass: the frames Marco rejected and those where the first pass turned her the wrong way.

Usage: python -X utf8 studio/scripts/bootleg-second.py <batch name> <part>...     parts: kick entrance hold dalva back:<n>,<n>,... strength:<a>,<b>
Writes studio/batches/<batch name>.json and its guides, at the same place and scale as frames.json, so the page can place them.
kick:     240,1 and 240,2 from King's own drawing in Dalva's colours, because Dalva's drawings have the wrong pose
entrance: 190,6 to 190,0, she puts her mask on where Dalva puts her cap on
dalva:    the regular Dalva's 240,1 and 240,2, also from King's drawing
back:     frames where we must see her back
"""
import json
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
FULL = ROOT / "studio/outputs/last-fare/bootleg-full-guides"
KING = 3.7  # one of King's pixels is this many of Dalva's
# where her trousers are in King's drawing: the raised thigh is as near his head as his waistcoat
LEGS = {"240-1": [[(0, 33), (30, 31), (45, 32), (47, 37), (74, 37), (74, 120), (0, 120)]],
        "240-2": [[(0, 18), (34, 20), (36, 27), (41, 36), (58, 33), (90, 33), (90, 120), (0, 120)]]}
SAME = "Keep exactly the same pose, arms, hands, legs, size, place and direction as image 1. "
SUIT = ("a fitted black leather jacket ending at the hips with a black leather belt, dark oxblood-red leather gloves, slim matte charcoal trousers tucked into "
        "shiny black knee-high leather boots with a low solid heel")
END = " No hat. Smooth clean lines, no pixels, dark outline. No motion lines. Plain grey background."
BACK = ("Redraw the fighter as bootlegdalva, seen from behind. " + SAME + "Replace the yellow jacket, the cap, the wide blue trousers and the low shoes. We see the plain back of "
        "her jacket with one seam down the middle: no buttons, no lapels, no zip, no belt buckle. The jacket covers her waist and reaches her hips, over the top of the trousers: no bare skin. She wears " + SUIT + ". Her head is turned away from us: we see the back of her "
        "jet-black 1950s waves and the thin black band of her mask tied over the hair")
AWAY = ", and none of her face."
SIDE = ", and at most the edge of her cheek in profile. Never draw her face towards us."
KICK = {34: " She stands on her left leg, on the ground at the right; her right leg is raised to the left, knee bent.",
        35: " She stands on her left leg; her right leg is stretched out straight to the left at hip height."}
DALVA = ("Redraw the fighter as dalvanina, seen from behind. " + SAME + "We see the plain back of her fitted yellow uniform jacket, ending at the hips: no buttons, no lapels, no belt. "
         "Her head is turned away from us: we see the back of her jet-black 1950s wavy hair and of her yellow flat-topped peaked cap, and none of her face. Long dark navy trousers, "
         "black driving gloves, black low-heeled shoes.")
WHO = ("Redraw the fighter as bootlegdalva. " + SAME + "Replace the yellow jacket, the wide blue trousers and the low shoes: she wears " + SUIT + ", buttoned shut with the collar "
       "turned up over a dark charcoal turtleneck. Jet-black 1950s waves to the shoulder. ")
BARE = "Her face is bare, without any mask: we see her eyes, brows, nose and red lips. "
MASK = "small stiff matte black eye mask with two almond eyeholes"
ENTRANCE = {
    137: BARE + f"Replace the yellow cap in her outstretched hand with a {MASK}, held by its edge between fingers and thumb; she looks at it.",
    136: BARE + f"Replace the yellow cap in her raised hand with a {MASK}, held by its edge between fingers and thumb; she looks at it.",
    135: f"No cap on her head. Her raised hand presses a {MASK} onto her face, over her eyes, fingers on its edge at her temple.",
    134: f"No cap on her head. Her raised hand presses a {MASK} onto her face, over her eyes, fingers on its edge at her temple.",
    133: f"No cap on her head. She wears a {MASK} over her eyes, head bowed, and smooths its edge at her temple with her fingertips.",
    132: f"No cap on her head. She wears a {MASK} over her eyes, head bowed, and smooths its edge at her temple with her fingertips.",
    131: f"No cap on her head. She wears a {MASK} over her eyes and touches her temple with two fingers, as a salute; she looks at us through the mask.",
}


def main():
    name, parts = sys.argv[1], sys.argv[2:]
    frames = json.loads((FULL / "frames.json").read_text("utf-8"))
    out = ROOT / f"studio/outputs/last-fare/{name}-guides"
    out.mkdir(parents=True, exist_ok=True)
    concepts = {}

    def add(n, text, guide=None, prefix="frame"):
        concepts[f"{prefix}-{n}"] = {"title": ",".join(map(str, frames[str(n)]["sprite"])), "reference": str((guide or FULL / f"{n}.png").relative_to(ROOT)).replace("\\", "/"), "text": text + END}

    def king(n):
        f, side = frames[str(n)], 1024
        g, i = f["sprite"]
        sprites = import_module("ikemen_sff").read(Path("C:/Games/Pulp-Fight/chars/King/Sprite.sff"), {(g, i)}, None)
        im, (ax, ay) = sprites[g, i]
        guides = import_module("ikemen-guides")
        guides.LEGS |= LEGS
        im = guides.recolour(im, f"{g}-{i}")
        z = f["scale"] * KING
        size = round(im.width * z), round(im.height * z)
        solid = Image.new("RGB", im.size, (200, 200, 200))
        solid.paste(im, (0, 0), im)
        big = solid.resize(size, Image.NEAREST)
        for _ in range(3):  # rounds the pixels' corners, or the model draws them
            big = big.filter(ImageFilter.ModeFilter(9))
        pic = Image.new("RGB", (side, side), (200, 200, 200))
        at = round(f["axis"][0] - ax * z), round(f["axis"][1] - ay * z)
        pic.paste(big, at)
        if at[0] < 0 or at[1] < 0 or at[0] + big.width > side or at[1] + big.height > side:
            print("cut off:", n, at, big.size)
        pic.save(out / f"king-{n}.png")
        return out / f"king-{n}.png"

    def borrow(n, other):
        """Another frame's guide, at frame n's scale and with its axis where frame n has it"""
        a, b = frames[str(n)], frames[str(other)]
        k = a["scale"] / b["scale"]
        side = round(1024 * k)
        pic = Image.new("RGB", (1024, 1024), (200, 200, 200))
        pic.paste(Image.open(FULL / f"{other}.png").resize((side, side), Image.LANCZOS), tuple(round(p - q * k) for p, q in zip(a["axis"], b["axis"])))
        pic.save(out / f"borrowed-{n}.png")
        return out / f"borrowed-{n}.png"

    dalva, strengths = False, [1.5, 0.8]
    for p in parts:
        if p == "kick":
            for n, t in KICK.items():
                add(n, BACK + AWAY + t, king(n))
        elif p == "dalva":
            dalva = True
            for n, t in KICK.items():
                add(n, DALVA + t, king(n))
        elif p == "entrance":
            for n, t in ENTRANCE.items():
                add(n, WHO + t)
        elif p == "hold":  # the first try had her hand on her hair, not on the mask
            for n in (134, 135):
                add(n, WHO + f"No cap on her head. She is putting on a {MASK}: her raised hand holds it by its edge, fingers and thumb closed on it, and it sits askew, "
                    "not yet covering both eyes; we still see one bare eye and brow.", borrow(n, 133))
        elif p.startswith("strength:"):
            strengths = [float(v) for v in p[9:].split(",")]
        elif p.startswith("back:"):
            for n in p[5:].split(","):
                add(n, BACK + SIDE)
    if dalva:
        models = {"half": {"ckpt": "-", "cfg": 1.0, "char_lora": "dalva-v2.safetensors", "char_lora_strength": 0.5}}
    else:
        models = {f"s{round(s * 10)}": {"ckpt": "-", "cfg": 1.0, "char_lora": "bootleg-v1-250.safetensors", "char_lora_strength": s} for s in strengths}
    batch = {"name": f"last-fare/{name}", "workflow": "studio/workflows/qwen-edit-2511-charlora.api.json", "note": "Bootleg Dalva's second pass.", "batches_per_cell": 1,
             "steps": 4, "sampler": "euler", "scheduler": "simple", "negative": "", "seed": 918981675, "prefix": "", "batch_size": 4, "front": True, "models": models, "concepts": concepts}
    (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(concepts), "frames,", len(concepts) * len(models) * 4, "pictures")


if __name__ == "__main__":
    main()
