"""Assembles a character sheet image from picked views (runs locally).

Usage: python studio/scripts/compose-sheet.py <spec.json>
spec: {"title": "...", "out": "studio/characters/<x>/sheet.png",
       "rows": [[["label", "path"], ...], ...]}
Each row is scaled to the same height, with a label under each picture. Missing paths are
drawn as an empty, labelled slot (e.g. a view still to be redone).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
H, PAD, LABEL = 640, 24, 44


def font(size):
    for name in ("georgia.ttf", "DejaVuSerif.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    spec = json.load(open(sys.argv[1], encoding="utf8"))
    f_label, f_title = font(26), font(44)
    rows = []
    for row in spec["rows"]:
        cells = []
        for label, path in row:
            p = ROOT / path
            if p.exists():
                im = Image.open(p).convert("RGBA")
                # transparent cut-outs go on the sheet colour, not black
                bg = Image.new("RGBA", im.size, "#efe9dc")
                im = Image.alpha_composite(bg, im).convert("RGB")
                im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
            else:
                im = Image.new("RGB", (round(H * 2 / 3), H), "#cfcac0")
                ImageDraw.Draw(im).text((20, H // 2), "to redo", fill="#555", font=f_label)
            cells.append((label, im))
        rows.append(cells)
    width = max(sum(im.width for _, im in r) + PAD * (len(r) + 1) for r in rows)
    height = 90 + sum(H + LABEL + PAD for _ in rows) + PAD
    sheet = Image.new("RGB", (width, height), "#efe9dc")
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 24), spec["title"], fill="#15110d", font=f_title)
    y = 90
    for r in rows:
        x = PAD
        for label, im in r:
            sheet.paste(im, (x, y))
            d.text((x + 4, y + H + 8), label, fill="#15110d", font=f_label)
            x += im.width + PAD
        y += H + LABEL + PAD
    out = ROOT / spec["out"]
    sheet.save(out, optimize=True)
    print(out, sheet.size)


main()
