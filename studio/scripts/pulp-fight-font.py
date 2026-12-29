"""Turns a font file into a drawn font for Pulp Fight: each letter a picture, with a gradient and a dark outline. Runs locally.

Usage: python -X utf8 studio/scripts/pulp-fight-font.py <font.ttf> <game folder>/data/ikemen1/fonts/<Name> [height of a capital, 44]
Writes <Name>.sff and <Name>.def. The font file itself stays out of the game: Electrorocket (https://www.fontspace.com/electrorocket-font-f18000,
Neale Davidson, Pixel Sagas) may be embedded for non-commercial use, but not offered for download.
"""
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
write_sff = import_module("ikemen-build").write_sff
LETTERS = [c for c in map(chr, [*range(33, 127), *range(161, 256)]) if c != "\xad"]
TOP, BOTTOM, EDGE, DARK = (255, 252, 240), (214, 190, 150), 3, (16, 10, 14)
BIG = 4  # drawn this much larger, then reduced


def main():
    source, dest = Path(sys.argv[1]), Path(sys.argv[2])
    capital = int(sys.argv[3]) if len(sys.argv) > 3 else 44
    probe = ImageFont.truetype(str(source), 1000).getbbox("H", anchor="ls")
    font = ImageFont.truetype(str(source), round(capital * BIG * 1000 / -probe[1]))
    none = font.getmask("\uffff").getbbox(), bytes(font.getmask("\uffff"))
    letters = [c for c in LETTERS if (font.getmask(c).getbbox(), bytes(font.getmask(c))) != none and font.getmask(c).getbbox()]
    boxes = {c: font.getbbox(c, anchor="ls") for c in letters}
    wide = {c: font.getlength(c) for c in letters}
    # the bolts reach over the next letter: every picture has room for them, and the letters are set closer by as much
    room = round(max(max(-b[0], b[2] - wide[c]) for c, b in boxes.items()) / BIG) + EDGE + 2
    up, down = (round(f(b[i] for b in boxes.values()) / BIG) for f, i in ((min, 1), (max, 3)))
    base = -up + EDGE + 2
    high = base + down + EDGE + 4
    shade = np.linspace(0, 1, capital)[:, None]
    ramp = np.array(TOP) * (1 - shade) + np.array(BOTTOM) * shade
    ramp = np.vstack([np.tile(ramp[:1], (base - capital, 1)), ramp, np.tile(ramp[-1:], (high - base, 1))]).round().astype(np.uint8)
    pictures = {}
    for c in letters:
        w = round(wide[c] / BIG) + 2 * room
        ink = Image.new("L", (w * BIG, high * BIG))
        ImageDraw.Draw(ink).text((room * BIG, base * BIG), c, font=font, fill=255, anchor="ls")
        edge = ink.filter(ImageFilter.MaxFilter(2 * EDGE * BIG - 1)).filter(ImageFilter.GaussianBlur(BIG / 2))
        ink, edge = (np.asarray(m.resize((w, high), Image.LANCZOS), float) / 255 for m in (ink, edge))
        edge = np.maximum(edge, np.roll(edge, 2, 0))  # a little heavier below, like a shadow
        a = np.maximum(ink, edge)[..., None]
        face = np.repeat(ramp[:, None], w, 1)
        rgb = face * ink[..., None] + np.array(DARK) * (1 - ink[..., None])
        pictures[0, ord(c)] = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).round().astype(np.uint8), "RGBA"), (0, base - capital + 1)
    write_sff(dest.with_suffix(".sff"), pictures)
    dest.with_suffix(".def").write_text(
        f"; written by boterie's pulp-fight-font.py from {source.name}\n[FNT v2]\nfntversion = 2,00\nname = \"{dest.name}\"\n\n[Def]\nType = bitmap\n"
        f"BankType = palette\nSize = {round(font.getlength(' ') / BIG) + 2 * room},{capital}\nSpacing = {-2 * room},8\nOffset = 0,0\nFile = {dest.name}.sff\n", "utf-8")
    print(len(letters), "letters,", dest.with_suffix(".sff").stat().st_size // 1024, "KB, room", room, "not in it:", "".join(c for c in LETTERS if c not in letters))


if __name__ == "__main__":
    main()
