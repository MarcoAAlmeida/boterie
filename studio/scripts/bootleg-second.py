"""Bootleg Dalva's second pass: the frames Marco rejected and those where the first pass turned her the wrong way.

Usage: python -X utf8 studio/scripts/bootleg-second.py <batch name> <part>...     parts: kick entrance hold face dalva dalva:<n>,<n>,... back:<n>,<n>,... trace:all or trace:<n>,<n>,... turn:<n>,<n>,... strength:<a>,<b>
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
        "250-1": [[(18, 42), (24, 38), (30, 31), (45, 18), (60, 0), (90, 0), (90, 140), (18, 140)]],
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
DALVA_FRONT = ("Redraw the fighter as dalvanina. " + SAME + "Fitted yellow uniform jacket buttoned shut, ending at the hips, no belt; yellow flat-topped peaked cap with a black visor over "
               "jet-black 1950s wavy hair; long dark navy trousers, black driving gloves, black low-heeled shoes. She has two arms and two legs. ")
WHO = ("Redraw the fighter as bootlegdalva. " + SAME + "Replace the yellow jacket, the wide blue trousers and the low shoes: she wears " + SUIT + ", buttoned shut with the collar "
       "turned up over a dark charcoal turtleneck. Jet-black 1950s waves to the shoulder. ")
BARE = "Her face is bare, without any mask: we see her eyes, brows, nose and red lips. "
MASK = "small stiff matte black eye mask with two almond eyeholes"
FRONT = WHO + "No cap or hat on her head. She wears a plain matte black mask band across her eyes with almond eyeholes. The jacket covers her waist: no bare skin. She has two arms and two legs. "
SPIN = " Her kicking leg is straight and high; her foot is stretched, the boot's toe pointing forward along the line of the leg, not up."
# frames traced from King because Dalva's own drawing is wrong (380 to 388, 407 and 451: hers is right, use turn): how we see her, and what to watch
TRACE = {
    183: (FRONT, "She leans far back on her standing leg, one arm folded over her head, the other hanging behind her; the other leg kicks straight out to the right at hip height."),
    185: (FRONT, "She leans back; the kicking leg is already coming down, below hip height, its foot low at the right."),
    200: (BACK + SIDE, " One arm hangs straight down behind her. Her leg kicks high to the upper right." + SPIN),
    201: (BACK + SIDE, " One arm hangs straight down behind her. Her leg kicks high to the upper right." + SPIN),
    211: (FRONT, "Her knee is raised to her chest and sharply bent: the shin and boot are folded back against the thigh, not stretched out."),
    212: (FRONT, SPIN), 213: (FRONT, SPIN), 214: (FRONT, SPIN), 354: (FRONT, SPIN),
    244: (FRONT, "She kneels on one knee, fist closed in front of her chin."),
    245: (FRONT, "She crouches low, head bowed, one arm raised with the fist closed."),
    246: (BACK + AWAY, " She crouches with one hand on the ground, the other arm raised, and one leg stretched out along the ground to the right."),
    247: (BACK + AWAY, " She crouches with one hand on the ground, the other arm raised, and one leg stretched out along the ground to the right."),
    309: (BACK + SIDE, " She strides to the right."), 311: (BACK + SIDE, " She strides to the right."),
    327: (BACK + SIDE, " She is in the air, one leg folded under her, the other kicking to the upper right."),
    328: (BACK + AWAY, " She is in the air, one leg folded under her, the other kicking to the upper right."),
    329: (BACK + AWAY, " She is in the air, turning; one leg is raised behind her arm."),
    330: (FRONT, "One leg is bent up behind her, the other is straight. Exactly two boots."),
    340: (FRONT, "She is curled in a tight ball in the air, knees to her chest, arms wrapped over them; her arms hide her face completely."),
    341: (FRONT, "She is curled in a tight ball in the air, upside down, both knees folded to her chest and both feet together; no leg is stretched."),
    343: (FRONT, "She comes down with one leg stretched to the lower right and the other knee at her chest; both forearms are crossed in front of her face."),
    344: (FRONT, "She comes down with one leg stretched to the lower right and the other knee at her chest; both forearms are crossed in front of her face."),
    362: (BACK + AWAY, " One arm hangs down, the other is raised. Her leg kicks high to the upper right." + SPIN),
    363: (BACK + AWAY, " One arm hangs down, the other is raised. Her leg kicks high to the upper right." + SPIN),
    364: (BACK + AWAY, " She is turning, bent forward, one arm folded at her side."),
    379: (BACK + AWAY, " She is turning, bent forward; one leg is raised to the left, one arm folded at her side."),
    380: (FRONT, "She jumps, one arm straight up beside her head, both knees bent. Her face is in profile."),
    381: (BACK + SIDE, " She is in the air, one arm stretched to the upper right, both knees bent."),
    382: (BACK + SIDE, " She is in the air, one arm raised over her head, the other stretched back to the left, both knees bent."),
    383: (BACK + AWAY, " She flies sideways, body level, one leg stretched to the upper right, one arm reaching down to the left."),
    384: (BACK + AWAY, " She is in the air, leaning down to the left, one arm reaching to the ground, one leg stretched to the upper right."),
    387: (BACK + SIDE, " She lands on one knee, one arm hanging straight down."),
    388: (BACK + SIDE, " She is in the air, one leg raised to the upper left behind her arm, the other folded under her."),
    407: (BACK + SIDE, " She stands on one leg, the other kicks low to the right."),
    451: (FRONT, "She is upside down in the air, rolling: head at the bottom, knees folded to her chest."),
    427: (FRONT, "She falls backwards."), 428: (BACK + AWAY, " She falls."), 429: (BACK + AWAY, " She falls."), 430: (FRONT, "She falls."), 438: (BACK + AWAY, " She falls."),  # texts: bootleg-third.py
    365: (BACK + AWAY, " She is turning; one leg is raised to the left, knee bent."),
}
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
        if (out / f"king-{n}.png").is_file():  # slow to make
            return out / f"king-{n}.png"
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
        elif p.startswith("dalva:"):  # the regular Dalva's drawings that were wrong, as in TRACE
            dalva = True
            for n in map(int, p[6:].split(",")):
                look, pose = TRACE[n]
                add(n, (DALVA_FRONT if look == FRONT else DALVA) + pose.replace("boot's", "shoe's").replace("boots", "shoes"), king(n))
        elif p == "entrance":
            for n, t in ENTRANCE.items():
                add(n, WHO + t)
        elif p == "hold":  # the first try had her hand on her hair, not on the mask
            for n in (134, 135):
                add(n, WHO + f"No cap on her head. She is putting on a {MASK}: her raised hand holds it by its edge, fingers and thumb closed on it, and it sits askew, "
                    "not yet covering both eyes; we still see one bare eye and brow.", borrow(n, 133))
        elif p.startswith("trace:"):
            for n in map(int, p[6:].split(",")) if p[6:] != "all" else TRACE:
                add(n, "".join(TRACE[n]), king(n))
        elif p.startswith("turn:"):  # Dalva's drawing is right; only the first pass's words were not
            for n in map(int, p[5:].split(",")):
                add(n, "".join(TRACE[n]))
        elif p == "face":  # the first pass turned her face into a black shape; King's is hidden, but Marco wants hers seen
            for n in (275, 276):
                add(n, FRONT + "Her head is in profile to the right: we see her nose, red lips and chin below the mask. The mask only covers a narrow band at her eyes.")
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
             "steps": 4, "sampler": "euler", "scheduler": "simple", "negative": "", "seed": 918981675, "prefix": "", "batch_size": 4, "front": not dalva, "models": models, "concepts": concepts}
    (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(concepts), "frames,", len(concepts) * len(models) * 4, "pictures")


if __name__ == "__main__":
    main()
