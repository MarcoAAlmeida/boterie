"""Joins the two sheets of each of Bootleg Dalva's moves: today's Dalva and the try side by side, moving in step at half speed.

Usage: python -X utf8 studio/scripts/bootleg-moves.py <round, such as bootleg-2>
Reads studio/outputs/last-fare/<round>/qwen/<sheet>-<ref>/ and <round>-guides/; writes moving PNGs in <round>-full-moves/, for feedback-page.py.
"""
import json
import sys
from pathlib import Path

from PIL import Image

LAST = Path(__file__).resolve().parents[1] / "outputs/last-fare"
SIZE = .8  # of the game's drawing size


def frames(sheet, anim):
    """Each cell with its place around her axis, in game pixels, and its time"""
    im = Image.open(sheet).convert("RGB")
    im = im.resize((1024, 1024), Image.LANCZOS) if im.size != (1024, 1024) else im
    s = anim["scale"]
    for n, c in enumerate(anim["cells"]):
        x, y = n % 2 * 512, n // 2 * 512
        yield im.crop((x + 6, y + 6, x + 506, y + 506)), anim["left"] + (c["dx"] + 6) / s, anim["top"] + (c["dy"] + 6) / s, s, c["ticks"]


def main():
    rnd = sys.argv[1]
    guides, out = LAST / f"{rnd}-guides", LAST / f"{rnd}-full-moves"
    out.mkdir(parents=True, exist_ok=True)
    sheets = {f.name.split(".")[0]: json.loads(f.read_text("utf-8")) for f in sorted(guides.glob("*.anim.json"))}
    for move in dict.fromkeys(k.rsplit("-", 1)[0] for k in sheets if k[-1].isdigit()):
        parts = [k for k in sheets if k.rsplit("-", 1)[0] == move]
        own = [f for k in parts for f in frames(guides / f"{k}.png", sheets[k])]
        left, top = min(sheets[k]["left"] for k in parts), min(sheets[k]["top"] for k in parts)
        w = max(sheets[k]["left"] + sheets[k]["w"] / sheets[k]["scale"] for k in parts) - left
        h = max(sheets[k]["top"] + sheets[k]["h"] / sheets[k]["scale"] for k in parts) - top
        W, H = round(w * SIZE), round(h * SIZE)
        for ref in sorted({d.name[len(parts[0]) + 1:] for d in (LAST / rnd / "qwen").glob(f"{parts[0]}-*")}):
            tries = [sorted((LAST / rnd / "qwen" / f"{k}-{ref}").glob("*_000*.png")) for k in parts]
            for n, files in enumerate(zip(*tries), 1):
                new = [f for k, p in zip(parts, files) for f in frames(p, sheets[k])]
                pics = []
                for a, b in zip(own, new):
                    pic = Image.new("RGB", (W * 2 + 8, H), (90, 90, 90))
                    for i, (cell, x, y, s, _) in enumerate((a, b)):
                        half = Image.new("RGB", (W, H), cell.getpixel((3, 3)))
                        c = cell.resize((round(500 / s * SIZE), round(500 / s * SIZE)), Image.LANCZOS)
                        half.paste(c, (round((x - left) * SIZE), round((y - top) * SIZE)))
                        pic.paste(half, (i * (W + 8), 0))
                    pics.append(pic)
                pics[0].save(out / f"{move}-{ref}-try{n}.png", save_all=True, append_images=pics[1:], loop=0,
                             duration=[round(f[4] * 1000 / 60 * 2) for f in own])
    print(len(list(out.glob("*.png"))), "moving pictures ->", out)


if __name__ == "__main__":
    main()
