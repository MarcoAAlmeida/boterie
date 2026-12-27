"""Gives Dalva's fighter a real palette and adds Pub Dalva, her second version. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-pub.py <Dalva folder from ikemen-hadouken.py> <Dalva folder to write>
Both versions share the sounds and code; each has its own .def file and drawings file. IKEMEN 0.99 ignores
separate .act files for this kind of drawings file, so the suits are palettes 1,1 to 1,12 inside PubSprite.sff,
and that file also has her portraits in oxblood.
Pub Dalva: four suits, chosen by the button that selects her, and no limit on Hadouken balls.
In data/select.def they share one square:
    slot = {
         Dalva, stages/kfm.def, previous=d, next=w
         Dalva/PubDalva.def, stages/kfm.def, previous=d, next=w
    }
"""
import io
import re
import shutil
import struct
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

suits = import_module("ikemen-suits")
move = import_module("ikemen-hadouken")
PUB = ["B", "A", "G", "H"]  # light, medium and heavy punch, light kick
ORDER = PUB + ["B", "A"] + PUB + ["B", "A"]  # the 12 colours: x y z a b c, then the same with start


def beside(m):
    p = np.pad(m, 1)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def clean_outline(im):
    """Takes off what was left of the light grey background around her: at the edge, light grey goes
    and darker grey becomes outline. Greys inside the drawing (gloves, shoes, buttons) stay."""
    a = np.array(im)
    code = a[..., 0].astype(np.int32) << 16 | a[..., 1].astype(np.int32) << 8 | a[..., 2]
    light, dark = np.isin(code, [0xAFB0AA, 0x8C8D88]), np.isin(code, [0x686864, 0x474745])
    for _ in range(2):
        a[light & (a[..., 3] > 0) & beside(a[..., 3] == 0)] = 0
    a[dark & (a[..., 3] > 0) & beside(a[..., 3] == 0)] = (4, 3, 5, 255)
    return Image.fromarray(a)


def oxblood(im):
    """A painted portrait with the yellow of her suit turned to oxblood; skin, lips and background stay"""
    a = np.array(im.convert("RGBA")).astype(float)
    h, s, v = (np.array(c).astype(float) / 255 for c in im.convert("RGB").convert("HSV").split())
    near = np.clip((h - .08) / .02, 0, 1) * np.clip((.21 - h) / .03, 0, 1) * np.clip((s - .15) / .15, 0, 1)
    lum = (a[..., :3] @ (.3, .59, .11) / 255)[..., None]
    red = np.clip(lum / .55, 0, 1) * (138, 28, 42) + np.clip((lum - .72) / .28, 0, 1) * (90, 70, 70)
    a[..., :3] = a[..., :3] * (1 - near[..., None]) + red * near[..., None]
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), "RGBA")


def write_sff(path, sprites, colours, wardrobe):
    """SFF v2: her drawings 8-bit with the palettes 1,1 1,2 ... (one per suit in wardrobe), the rest in full colour"""
    lut = np.zeros(1 << 24, np.uint8)  # colour -> its place in the palette, 0 = not hers
    for i, (r, g, b) in enumerate(colours, 1):
        lut[r << 16 | g << 8 | b] = i
    pals = [(bytes(4) + b"".join(bytes((*t.get(c, c), 255)) for c in colours)).ljust(1024, b"\0") for t in wardrobe]
    pal = pals[0]
    data = bytearray(b"".join(pals))
    nodes, mine = b"", 0
    for (g, i), (im, (ax, ay)) in sorted(sprites.items()):
        f = io.BytesIO()
        a = np.array(im)
        seen = a[..., 3] > 0
        out = lut[a[..., 0].astype(np.int32) << 16 | a[..., 1].astype(np.int32) << 8 | a[..., 2]] * seen
        hard = (a[..., 3][seen] == 255).all()  # a palette has no half-transparent pixels
        if hard and out[seen].all() and len(np.unique(out[seen])) > 1 and g != 9000:
            p = Image.fromarray(out, "P")
            p.putpalette(b"".join(pal[k:k + 3] for k in range(0, len(pal), 4)).ljust(768, b"\0"))
            p.save(f, "PNG", bits=8, optimize=False)
            kind, depth, size = 10, 8, im.width * im.height
            mine += 1
        else:
            im.save(f, "PNG")
            kind, depth, size = 12, 32, im.width * im.height * 4
        d = struct.pack("<I", size) + f.getvalue()
        nodes += struct.pack("<4H2hH2B2I2H", g, i, im.width, im.height, ax, ay, 0, kind, depth, len(data), len(d), 0, 0)
        data += d
    at_pal = 512 + len(nodes)
    at_data = at_pal + 16 * len(pals)
    head = b"ElecbyteSpr\0" + bytes([0, 1, 0, 2]) + b"\0" * 20
    head += struct.pack("<8I", 512, len(sprites), at_pal, len(pals), at_data, len(data), at_data + len(data), 0)
    path.write_bytes(head.ljust(512, b"\0") + nodes
                     + b"".join(struct.pack("<4H2I", 1, i + 1, 256, i, 1024 * i, 1024) for i in range(len(pals))) + bytes(data))
    return mine


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = map(Path, sys.argv[1:])
    if (src / "PubDalva.def").exists() or src.resolve() == out.resolve():
        sys.exit("give a Dalva without Pub Dalva, and another folder to write")
    sprites = ikemen_sff.read(src / "Sprite.sff")
    colours = sorted({c[:3] for _, c in sprites[0, 0][0].getcolors(1 << 24) if c[3]}
                     | {c[:3] for k, (im, _) in sprites.items() if k[0] in (20, 200, 220, 1300, 1400)
                        for _, c in im.getcolors(1 << 24) if c[3]})
    if not set(suits.JACKET + suits.TROUSERS) <= set(colours) or len(colours) > 40:
        sys.exit(f"unexpected colours: {len(colours)}")
    shutil.copytree(src, out, dirs_exist_ok=True)
    hers = set(colours)
    for k, (im, axis) in sprites.items():
        few = im.getcolors(64)  # None: more than 64 colours, so not one of her drawings
        if few and k[0] != 9000 and {c[:3] for _, c in few if c[3]} <= hers:
            sprites[k] = (clean_outline(im), axis)
    mine = write_sff(out / "Sprite.sff", sprites, colours, [{}])
    pub_sprites = {k: (oxblood(im), axis) if k[0] == 9000 else (im, axis) for k, (im, axis) in sprites.items()}
    write_sff(out / "PubSprite.sff", pub_sprites, colours, [suits.swap(s) for s in ORDER])

    d = move.text(src / "Dalva.def")
    pub = move.swap(d, "= Sprite.sff", "= PubSprite.sff")
    pub = move.swap(pub, '"Dalva"', '"Pub Dalva"', 2)
    keys = "[Palette Keymap]\n" + "".join(f"{b}{n} = {i + 1 + (6 if n else 0)}\n" for n in ("", 2) for i, b in enumerate("xyzabc"))
    pub, k = re.subn(r"^\[Palette Keymap\]\n(?:\w+ = \d+\n)+", keys, pub, flags=re.M)
    if k != 1:
        sys.exit("no button list in Dalva.def")
    move.save(out / "PubDalva.def", pub)

    cmd = move.text(src / "Command.cmd")
    rule = re.search(r"^\[State -1, Hadouken\]\n.*?\n\n", cmd, re.M | re.S)[0]
    move.save(out / "Command.cmd", move.swap(cmd, rule, move.swap(rule, "triggerAll = !var(39)", 'triggerAll = !var(39) || Name = "Pub Dalva"')))
    # the game knows which colour was picked, but the fighter has to put it on at the start of each round
    system = move.text(src / "States/System.st")
    start = "[StateDef 5900]\ntype = S\n\n"
    move.save(out / "States/System.st", move.swap(system, start, start + """[State 5900, Pub Dalva's Suit]
type = RemapPal
trigger1 = Name = "Pub Dalva"
source = 1, 1
dest = 1, PalNo

"""))
    print(f"{mine} drawings share {len(colours)} colours; Pub Dalva has {len(PUB)} suits -> {out}")


if __name__ == "__main__":
    main()
