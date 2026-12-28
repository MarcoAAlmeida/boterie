"""Third pass, round c: the eight poses that redressing keeps getting wrong. The guide is already in Bootleg's colours, with her boots
painted on, so that the model has nothing to replace and keeps the arms and feet as they are.

Usage: python -X utf8 studio/scripts/bootleg-dressed.py     writes studio/batches/bootleg-third-{c,d}.json and their guides
"""
import json
from importlib import import_module

import numpy as np
from PIL import Image, ImageDraw

three = import_module("bootleg-third")
ROOT, OUT = three.ROOT, three.OUT
KEEP = ("Finish this drawing as bootlegdalva in clean comic style. Keep the pose exactly as drawn: the direction of her body, each arm and hand, each leg, and the shape and direction of each foot. "
        "Do not move or turn anything. She wears a fitted black leather jacket with a belt, dark oxblood-red leather gloves, slim matte charcoal trousers and shiny black knee-high boots with a low heel, "
        "a plain matte black mask band across her eyes, and jet-black 1950s waves to the shoulder. No cap or hat: draw her hair there. The jacket covers her waist: no bare skin. ")
SIDE = "We see her from her side and a little from behind. The arm nearest to us, with its whole sleeve from the shoulder to the glove, lies in front of her body and hangs down. "
FOOT = "Her raised foot is seen from its toe: a short, rounded, foreshortened boot tip pointing at us. It does not point up. "
# frame: words, the x beyond which the raised leg is a boot, extra shapes
JOBS = {200: (SIDE + "Her near shoulder is raised in front of her chin.", 625), 201: (SIDE + "Her near shoulder is raised in front of her chin.", 620),
        211: ("Her raised knee points right and her shin is folded back up against the thigh, the boot beside her fists. No leg hangs down.", None),
        212: (FOOT, None), 213: (FOOT, None), 214: (FOOT, None),
        362: (SIDE + "Her far arm is raised behind her head.", 660), 363: (SIDE + "Her far arm is raised behind her head.", 636)}
TOE = {212: (835, 88, 905, 200), 213: (835, 88, 905, 200), 214: (828, 218, 898, 326)}


def dress(n, toe=True):
    a = np.array(Image.open(OUT / f"bootleg-third-a-guides/{n}.png" if toe else three.FULL / f"{n}.png").convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    ys, xs = np.mgrid[:1024, :1024]
    yellow = (r > 70) & (g > 60) & (r - b > 45) & (r - g < 90) & (g > b + 30) & ~((r > 200) & (b > 90))
    blue = (b > r + 12) & (b > 45)
    boot = blue & (ys > 645)
    if edge := JOBS[n][1] or (not toe and 690):
        boot |= blue & (xs > edge) & (ys < 500)
    light = np.clip(r / 255, 0, 1)
    out = a.copy()
    out[yellow] = np.stack([26 + 62 * light ** 2, 26 + 62 * light ** 2, 32 + 66 * light ** 2], -1)[yellow]
    shade = np.clip(b / 130, 0, 1)
    out[blue] = np.stack([48 + 34 * shade, 50 + 36 * shade, 54 + 38 * shade], -1)[blue]
    out[boot] = np.stack([14 + 22 * shade] * 3, -1)[boot]
    cap = yellow & (ys < {211: 118, 212: 128, 213: 128, 214: 122}.get(n, 0))
    if n in (200, 201):
        cap = yellow & (ys < 215) & (xs > 255) & (g > 0) & ((ys < 175) | (xs > 300))
    out[cap] = (16, 16, 20)
    im = Image.fromarray(out.astype("uint8"))
    d = ImageDraw.Draw(im)
    if toe and n in TOE:
        x0, y0, x1, y1 = TOE[n]
        d.ellipse((x0, y0, x1, y1), fill=(20, 20, 24))
        d.chord((x0 + 8, y1 - 34, x1 - 8, y1 + 4), 0, 180, fill=(70, 70, 76))  # the sole, under the toe cap
        d.arc((x0 + 16, y0 + 18, x1 - 16, y1 - 40), 200, 290, fill=(200, 200, 206), width=5)  # shine
    return im


def main():
    frames = json.loads((three.FULL / "frames.json").read_text("utf-8"))
    base = json.loads((ROOT / "studio/batches/bootleg-third-a.json").read_text("utf-8"))
    for name, some, toe, strengths in (("c", list(JOBS), True, (1.2, 0.8)), ("d", list(TOE), False, (1.0,))):  # d: the foot as Dalva has it
        folder = OUT / f"bootleg-third-{name}-guides"
        folder.mkdir(exist_ok=True)
        concepts = {}
        for n in some:
            dress(n, toe).save(folder / f"{n}.png")
            words = JOBS[n][0] if toe else "Her raised boot hangs from the ankle with its toe down, as drawn; the toe never points up. "
            concepts[f"frame-{n}"] = {"title": ",".join(map(str, frames[str(n)]["sprite"])), "reference": f"studio/outputs/last-fare/{folder.name}/{n}.png", "text": KEEP + words + three.two.END}
        models = {f"s{round(s * 10)}": {"ckpt": "-", "cfg": 1.0, "char_lora": "bootleg-v1-250.safetensors", "char_lora_strength": s} for s in strengths}
        batch = base | {"name": f"last-fare/bootleg-third-{name}", "concepts": concepts, "models": models}
        (ROOT / f"studio/batches/bootleg-third-{name}.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
        print(name, len(concepts), "frames,", len(concepts) * len(models) * 4, "pictures")


def last(try_214, try_211, boot_213):
    """Round e, the last two: guides put together from her own tries. 255,9 gets the boot of 255,8; 255,6 gets its shin folded back."""
    folder = OUT / "bootleg-third-e-guides"
    folder.mkdir(exist_ok=True)
    k = 1024 / 784  # the points below were read on a 784-pixel view
    donor = Image.open(boot_213).convert("RGB")
    ink = np.array(donor).astype(int)
    mask = Image.fromarray((((ink.max(-1) < 165) | (ink.max(-1) - ink.min(-1) > 40)) * 255).astype("uint8"))
    keep = Image.new("L", donor.size, 0)
    ImageDraw.Draw(keep).polygon([(round(x * k), round(y * k)) for x, y in ((484, 140), (600, 60), (720, 60), (720, 170), (505, 192))], fill=255)
    mask = Image.composite(mask, Image.new("L", donor.size, 0), keep)
    top, to = (500 * k, 166 * k), (514 * k, 245 * k)
    turn = lambda im, back: im.rotate(-11, Image.BICUBIC, center=top, translate=(to[0] - top[0], to[1] - top[1]), fillcolor=back)
    im = Image.open(try_214).convert("RGB")
    ground = im.getpixel((6, 6))
    ImageDraw.Draw(im).rectangle((round(512 * k), round(120 * k), 1023, round(300 * k)), fill=ground)
    im.paste(turn(donor, ground), (0, 0), turn(mask, 0))
    im.save(folder / "214.png")
    im = Image.open(try_211).convert("RGB")
    d = ImageDraw.Draw(im)
    p = lambda *points: [(round(x * k), round(y * k)) for x, y in points]
    d.polygon(p((506, 78), (700, 60), (700, 200), (556, 186), (506, 182)), fill=ground)
    d.polygon(p((566, 212), (556, 188), (505, 128), (482, 126), (458, 146), (456, 168), (478, 190), (520, 200), (545, 208)), fill=(18, 18, 22), outline=(0, 0, 0), width=6)
    d.line(p((492, 142), (536, 188)), fill=(205, 205, 212), width=6)
    im.save(folder / "211.png")
    words = {214: "Her raised boot points away to the right and its toe hangs down, heel on top. The toe never points up. ",
             211: "Her raised knee points right. Her shin is folded back against her thigh, so the shiny black boot goes from the knee back to her fists. Nothing sticks out to the right of her knee. "}
    batch = json.loads((ROOT / "studio/batches/bootleg-third-d.json").read_text("utf-8"))
    batch |= {"name": "last-fare/bootleg-third-e", "concepts": {f"frame-{n}": {"title": f"255,{n - 205}", "reference": f"studio/outputs/last-fare/bootleg-third-e-guides/{n}.png", "text": KEEP + w + three.two.END} for n, w in words.items()}}
    (ROOT / "studio/batches/bootleg-third-e.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")


if __name__ == "__main__":
    main()
    last(OUT / "bootleg-third-d/s10/frame-214/frame-214_00003_.png", OUT / "bootleg-third-c/s12/frame-211/frame-211_00002_.png", OUT / "bootleg-third-a/../bootleg-best/g/frame-213/b4.png")
