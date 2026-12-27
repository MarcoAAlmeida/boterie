"""Makes Bootleg Dalva's Hadouken from the exam's pictures: poses that are nearly the same in Dalva's drawings share one new drawing, placed where
each of them stands, so hands can't change between them; and the trousers get one charcoal in every frame.

Usage: python -X utf8 studio/scripts/bootleg-hold.py          the version Marco accepted, picked by eye
       python -X utf8 studio/scripts/bootleg-hold.py picks    the one bootleg-pick.py chose (hadouken-<1,2>-picked)
Writes studio/outputs/last-fare/bootleg-5/qwen/hadouken-<1,2>-hold/exam_00001_.png, for bootleg-moves-page.py.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

LAST = Path(__file__).resolve().parents[1] / "outputs/last-fare"
USE = {1: 1, 2: 3, 3: 3, 4: 4, 5: 6, 6: 6, 7: 7, 8: 8}  # frame: the picture it shows
SOURCE = "lora15", 0
CHARCOAL = np.array([60, 61, 64.])


def figure(a):
    return np.abs(a.astype(int) - np.median(a[:4].reshape(-1, 3), 0)).max(-1) > 25


def feet(n):
    """Where Dalva stands in guide n: the middle of her body and her lowest point"""
    m = figure(np.array(Image.open(LAST / f"bootleg-exam-guides/{n}.png").convert("RGB")))
    ys, xs = np.nonzero(m)
    return np.median(xs), ys.max()


def trousers(im):
    a = np.array(im).astype(float)
    lum, spread = a.mean(-1), a.max(-1) - a.min(-1)
    ys = np.nonzero(figure(a))[0]
    m = (lum > 38) & (lum < 125) & (spread < 40) & (a[..., 0] < a[..., 2] + 12)
    m[:int(ys.min() + .36 * (ys.max() - ys.min()))] = False
    big = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(21))  # not the thin shine on the boots
    m &= np.array(big) > 0
    a[m] = lum[m][:, None] / np.median(lum[m]) * CHARCOAL
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def main():
    cells, name, use = [], "hold", {n: (s, sorted((LAST / f"bootleg-exam-2/{SOURCE[0]}/frame-{s}").glob("*.png"))[SOURCE[1]]) for n, s in USE.items()}
    if sys.argv[1:] == ["picks"]:
        name, picks = "picked", json.loads((LAST / "bootleg-exam-2/picks.json").read_text("utf-8"))
        use = {int(n): (int(q.get("borrow", n)), LAST / "bootleg-exam-2" / q["file"]) for n, q in picks.items()}
    for n, (src, path) in use.items():
        im = Image.open(path).convert("RGB").resize((1024, 1024), Image.LANCZOS)
        im = trousers(im)
        if src != n:
            (x, y), (u, v) = feet(n), feet(src)
            moved = Image.new("RGB", im.size, im.getpixel((5, 5)))
            moved.paste(im, (round(x - u), round(y - v)))
            print(f"frame {n} uses picture {src}, moved {x - u:.0f}, {y - v:.0f}")
            im = moved
        cells.append(im.resize((512, 512), Image.LANCZOS))
    for half in (0, 1):
        sheet = Image.new("RGB", (1024, 1024))
        for i, c in enumerate(cells[half * 4:half * 4 + 4]):
            sheet.paste(c, (i % 2 * 512, i // 2 * 512))
        out = LAST / f"bootleg-5/qwen/hadouken-{half + 1}-{name}"
        out.mkdir(parents=True, exist_ok=True)
        sheet.save(out / "exam_00001_.png")


if __name__ == "__main__":
    main()
