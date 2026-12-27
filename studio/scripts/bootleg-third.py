"""Bootleg Dalva's third pass: the 19 drawings Marco still rejects (the other 8 of his 27 are made from these).

Usage: python -X utf8 studio/scripts/bootleg-third.py
Writes studio/batches/bootleg-third-{a,b}.json and their guides. Uses the texts and King's guides of bootleg-second.py.
a: strength 1.5. b: strength 1.2, or another guide where there is one.
"""
import json
import shutil
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

two = import_module("bootleg-second")
ROOT, FULL = two.ROOT, two.FULL
OUT = ROOT / "studio/outputs/last-fare"
KINGS = OUT / "bootleg-second-d-guides"
BOOT, FAR = (18, 18, 22), 0.55
BACK, FRONT = two.BACK + two.SIDE, two.FRONT
AWAY = two.BACK + two.AWAY
SPIN = (" Side kick: her raised boot is turned on its side, the foot parallel to the ground. The foot is foreshortened and its rounded toe cap points straight at us, "
        "out of the picture. The toe does not point up.")
NEAR = " Her two arms: the arm nearest to us hangs down along her side, in front of her body, its hand low behind her; the other arm, on the far side of her body, is raised, partly hidden behind her head."
SHOULDER = (" Her near shoulder is pushed up high beside her face and hides her mouth and chin. The arm nearest to us hangs straight down from that shoulder, in front of her body, its hand low at the left. "
            "Her other hand is a fist beyond her face, close to the raised leg. Her leg kicks high to the upper right.")
FALL = " She is falling, upside down in the air: her head is the lowest part of her, her boots the highest."
# frame: text, guide a, guide b (d: Dalva's drawing, k: King's, p: painted by paint())
JOBS = {
    200: (BACK + SHOULDER, "d", "d"), 201: (BACK + SHOULDER, "d", "d"),
    211: (FRONT + "She stands on one leg. Her other knee points to the right at waist height and is folded completely: the shin, in its black boot, is folded back up against the thigh, and the boot's foot is "
          "beside her fists. The shin does not hang down.", "p", "d"),
    212: (FRONT + SPIN, "p", "d"), 213: (FRONT + SPIN, "p", "d"), 214: (FRONT + SPIN, "p", "d"),
    362: (BACK + NEAR + " Her leg kicks high to the upper right.", "p", "p"), 363: (BACK + NEAR + " Her leg kicks high to the upper right.", "p", "p"),
    364: (AWAY + " She is turning, bent forward. The arm nearest to us hangs down from her right shoulder, elbow bent, its hand in front of her hip; the other arm, beyond her body, holds its fist up in front of her face at the left.", "p", "p"),
    369: (BACK + " Her leg kicks to the upper right. One hand is in front of her hip.", "d", "d"),
    372: (BACK + " Her leg kicks straight to the right at hip height. One hand is in front of her hip.", "d", "d"),
    375: (BACK + " Her leg kicks to the lower right. One hand is in front of her hip.", "d", "d"),
    377: (BACK + " One knee is raised to the right, one fist raised in front of her.", "d", "d"),
    378: (AWAY + " She walks away, one fist raised.", "d", "d"),
    427: (FRONT + "She is falling backwards, her body arched in the air with the belly up. Her head hangs down at the lower left, lower than her hips and level with her feet, hair hanging, face upside down. Her arm lies along her body, its hand at her hip.", "d", "k"),
    428: (AWAY + FALL + " Her head is at the lower left. Her arms lie along her body.", "d", "k"),
    429: (AWAY + FALL + " Her body is straight, her arms along her sides, the back of her head towards us.", "d", "k"),
    430: (FRONT + "She has landed on her shoulders, rolled up upside down with her back on the ground: her hips are at the bottom right, both legs go straight up side by side, and one arm reaches up beside the legs. "
          "Her head is small, half hidden behind that arm at the lower left.", "k", "d"),
    438: (AWAY + " She is falling, stiff and leaning far back, her head at the upper left and her boots at the lower right. Her arm hangs along her body.", "d", "k"),
}
# painted on the guides, in 1024-pixel coordinates: far arms darker, near arms outlined, boots black
DARK = {362: [(330, 45), (460, 20), (460, 160), (395, 215), (330, 180)], 363: [(352, 60), (505, 60), (505, 215), (400, 215), (375, 165)],
        364: [(290, 145), (440, 145), (440, 215), (400, 265), (330, 345), (290, 345)]}
LINE = {362: [(330, 215), (300, 300), (262, 420), (235, 490)], 363: [(345, 200), (345, 260), (330, 380), (280, 470)],
        364: [(560, 190), (568, 270), (560, 335), (500, 400)]}


def paint(n, to):
    im = Image.open(KINGS / f"king-{n}.png" if n in DARK else FULL / f"{n}.png").convert("RGB")
    figure = Image.new("L", im.size)  # nothing is painted on the background, except a foot
    figure.putdata([0 if max(abs(c - 200) for c in p) < 8 else 255 for p in im.getdata()])
    if n in DARK:
        area = Image.new("L", im.size)
        ImageDraw.Draw(area).polygon(DARK[n], fill=255)
        im.paste(im.point(lambda v: round(v * FAR)), (0, 0), ImageChops.multiply(area, figure))
        line = Image.new("L", im.size)
        ImageDraw.Draw(line).line(LINE[n], fill=255, width=7, joint="curve")
        im.paste((20, 16, 8), (0, 0), ImageChops.multiply(line, figure))
    else:
        shin, foot = SHAPES[n]
        area = Image.new("L", im.size)
        ImageDraw.Draw(area).polygon(shin, fill=255)
        im.paste(BOOT, (0, 0), ImageChops.multiply(area, figure))
        ImageDraw.Draw(im).ellipse(foot, fill=BOOT, outline=(110, 110, 120), width=5)
    im.save(to)


# boots: the shin as a polygon, the foot seen from its toe as an ellipse
SHAPES = {211: [[(600, 178), (655, 170), (738, 262), (728, 305), (690, 285), (628, 232)], [(585, 150), (662, 212)]],
          213: [[(655, 215), (838, 90), (862, 172), (690, 265)], [(832, 92), (912, 212)]],
          212: [[(655, 215), (838, 90), (862, 172), (690, 265)], [(832, 92), (912, 212)]],
          214: [[(660, 268), (838, 232), (846, 312), (668, 355)], [(826, 222), (908, 332)]]}


def main():
    frames = json.loads((FULL / "frames.json").read_text("utf-8"))
    for which, strength in (("a", 1.5), ("b", 1.2)):
        name = f"bootleg-third-{which}"
        out = OUT / f"{name}-guides"
        out.mkdir(parents=True, exist_ok=True)
        concepts = {}
        for n, (text, *guides) in JOBS.items():
            kind = guides[which == "b"]
            to = out / f"{n}.png"
            if kind == "p":
                paint(n, to)
            elif kind == "d":
                shutil.copy2(FULL / f"{n}.png", to)
            else:
                shutil.copy2(OUT / f"bootleg-third-a-guides/king-{n}.png", to)
                if n == 430:  # King's waistcoat colour ran over the seat of the trousers
                    im = Image.open(to).convert("RGB")
                    blue = Image.new("RGB", im.size, (40, 52, 110))
                    seat = Image.new("L", im.size)
                    ImageDraw.Draw(seat).polygon([(440, 545), (520, 560), (655, 600), (645, 700), (575, 812), (505, 800), (462, 690)], fill=255)
                    px = [255 if r > 120 and b < 90 else 0 for r, g, b in im.getdata()]
                    yellow = Image.new("L", im.size)
                    yellow.putdata(px)
                    im.paste(blue, (0, 0), ImageChops.multiply(seat, yellow))
                    im.save(to)
            concepts[f"frame-{n}"] = {"title": ",".join(map(str, frames[str(n)]["sprite"])), "reference": str(to.relative_to(ROOT)).replace("\\", "/"), "text": text + two.END}
        s = 1.5 if which == "a" else strength
        batch = {"name": f"last-fare/{name}", "workflow": "studio/workflows/qwen-edit-2511-charlora.api.json", "note": "Bootleg Dalva's third pass.", "batches_per_cell": 1,
                 "steps": 4, "sampler": "euler", "scheduler": "simple", "negative": "", "seed": 918981675 + (which == "b"), "prefix": "", "batch_size": 4,
                 "models": {f"s{round(s * 10)}": {"ckpt": "-", "cfg": 1.0, "char_lora": "bootleg-v1-250.safetensors", "char_lora_strength": s}}, "concepts": concepts}
        (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
        print(name, len(concepts), "frames,", len(concepts) * 4, "pictures")


if __name__ == "__main__":
    main()
