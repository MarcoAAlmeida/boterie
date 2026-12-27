"""Joins the best sheets of Bootleg Dalva's motion test into whole moves: today's Dalva and the new one side by side, in step, at half speed.

Usage: python -X utf8 studio/scripts/bootleg-moves.py
Writes moving PNGs in studio/outputs/last-fare/bootleg-2-full-moves/, for feedback-page.py. In the entrance the cape flies off as its own drawing.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

LAST = Path(__file__).resolve().parents[1] / "outputs/last-fare"
OUT = LAST / "bootleg-2-full-moves"
SIZE = .8  # of the game's drawing size
# the stance is one drawing moved by bootleg-stance.py. move: one or two versions, each a list of (round, concept, number in the file name)
PICKS = {
    "1-stance": [[("3", "stance-1-one", v), ("3", "stance-2-one", v)] for v in (1, 2)],
    "2-kick": [[("2", "kick-1-face", 2), ("2b", "kick-2-face", 2)], [("2", "kick-1-outfit", 2), ("2b", "kick-2-outfit", 3)]],
    "3-knockdown": [[("2b", "fall-1-face", 1), ("2b", "fall-2-face", 2)], [("2b", "fall-1-outfit", 2), ("2b", "fall-2-outfit", 2)]],
    # version 1: bootleg-hold.py. The others: drawn one frame at a time, costume described: with the Bootleg LoRA (step 250) at 1 and 1.5, two tries each, and last without it
    "4-hadouken": [[("5", f"hadouken-{h}-hold", 1) for h in (1, 2)]] + [[("4", f"hadouken-{h}-{m}", v) for h in (1, 2)] for m, v in (("lora15", 1),)],
    "5-entrance": [[("2c", "entrance-guard-cape", 2)], [("2c", "entrance-guard-cape", 5)]],
}


def nth(rnd, concept, n):
    """The nth try, counted as on the contact sheets; ComfyUI's own numbers don't always start at 1"""
    files = sorted((LAST / f"bootleg-{rnd}/qwen/{concept}").glob("*_000*.png"))
    hit = [f for f in files if f.stem.endswith(f"_{n:05d}_")]
    return hit[0] if hit else files[n - 1]


def frames(sheet, anim):
    """Each cell with its place around her axis, in game pixels, and its time"""
    im = Image.open(sheet).convert("RGB")
    im = im.resize((1024, 1024), Image.LANCZOS) if im.size != (1024, 1024) else im
    s = anim["scale"]
    for n, c in enumerate(anim["cells"]):
        x, y = n % 2 * 512, n // 2 * 512
        yield im.crop((x + 6, y + 6, x + 506, y + 506)), anim["left"] + (c["dx"] + 6) / s, anim["top"] + (c["dy"] + 6) / s, s, c["ticks"]


def cape():
    im = Image.open(nth("2", "cape", 3)).convert("RGB")
    a = np.array(im).astype(int)
    grey = np.median(np.concatenate([a[0], a[:, 0]]), 0)
    mask = Image.fromarray(((np.abs(a - grey).max(-1) > 22) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    im.putalpha(mask)
    im = im.crop(im.getbbox())
    return im.resize((round(260 * SIZE), round(260 * SIZE * im.height / im.width)), Image.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    guide = {f.name.split(".")[0]: (f.parent, json.loads(f.read_text("utf-8"))) for r in ("2", "2b", "2c") for f in sorted((LAST / f"bootleg-{r}-guides").glob("*.anim.json"))}
    for move, versions in PICKS.items():
        for v, parts in enumerate(versions, 1):
            names = [c.rsplit("-", 1)[0] if not c.startswith("entrance") else "entrance" for _, c, _ in parts]
            an = [guide[k][1] for k in names]
            own = [f for k, a in zip(names, an) for f in frames(LAST / f"bootleg-2-guides/{k}.png", a)]
            new = [f for p, a in zip(parts, an) for f in frames(nth(*p), a)]
            left, top = min(a["left"] for a in an), min(a["top"] for a in an)
            right, low = (max(a[e] + a[z] / a["scale"] for a in an) for e, z in (("left", "w"), ("top", "h")))
            left, right, top = left - (60 if move == "5-entrance" else 25), right + 45, top - 20  # boots and cape reach past the old drawings
            flying = move == "5-entrance"
            W, H = round((right - left + (330 if flying else 0)) * SIZE), round((low - top) * SIZE)
            pics, times = [], []

            def show(a, b, ticks, extra=None):
                pic = Image.new("RGB", (W * 2 + 8, H), (90, 90, 90))
                for i, (cell, x, y, s, _) in enumerate((a, b)):
                    half = Image.new("RGB", (W, H), cell.getpixel((3, 3)))
                    half.paste(cell.resize((round(500 / s * SIZE),) * 2, Image.LANCZOS), (round((x - left) * SIZE), round((y - top) * SIZE)))
                    if i and extra:
                        half.paste(extra[0], extra[1], extra[0])
                    pic.paste(half, (i * (W + 8), 0))
                pics.append(pic)
                times.append(round(ticks * 1000 / 60 * 2))

            for n, (a, b) in enumerate(zip(own, new)):
                if flying and n >= 2:
                    c = cape()
                    for k in range(5):  # the cape leaves her hand, turns and drops out of the picture
                        t = (n - 2) * 5 + k
                        show(a, b, 3, (c.rotate(-7 * t, expand=True, resample=Image.BICUBIC), (round((150 + 38 * t) * SIZE), round((30 + 2.6 * t * t) * SIZE))))
                    if n == 3:
                        show(a, b, 24)
                else:
                    show(a, b, a[4])
            pics[0].save(OUT / f"{move}-version-{v}.png", save_all=True, append_images=pics[1:], loop=0, duration=times)
    print(len(list(OUT.glob("*.png"))), "moving pictures ->", OUT)


if __name__ == "__main__":
    main()
