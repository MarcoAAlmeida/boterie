"""Puts Marco's accepted new drawing of regular Dalva's kick (sprite 230,5) into her fighter. Runs locally.

Usage: python -X utf8 studio/scripts/dalva-kick-fix.py <Dalva folder>
The drawing gets the indexes of her own palette, so all her suits still work. The old file is kept as Sprite.before-kick.sff.
"""
import io
import json
import shutil
import struct
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
bootleg = import_module("bootleg-build")
KEY = (230, 5)


def main():
    path = Path(sys.argv[1]) / "Sprite.sff"
    keep = path.with_name("Sprite.before-kick.sff")
    if not keep.exists():
        shutil.copy2(path, keep)
    d = bytearray(keep.read_bytes())
    at, count, at_pal, pals, at_data, size, at_rest, rest = struct.unpack_from("<8I", d, 36)
    assert at_data + size == at_rest == len(d) and not rest, "unexpected layout"
    node = next(at + 28 * i for i in range(count) if struct.unpack_from("<2H", d, at + 28 * i) == KEY)
    fmt, depth, pal = d[node + 14], d[node + 15], struct.unpack_from("<H", d, node + 24)[0]
    first = struct.unpack_from("<I", d, at_pal + 8)[0]
    colours = np.frombuffer(bytes(d[at_data + first:at_data + first + 1024]), "uint8").reshape(256, 4)[:, :3]
    used = [i for i in range(1, 256) if colours[i].any() or i == 1]
    print("format", fmt, "depth", depth, "palette", pal, "colours", len(used))
    assert fmt == 10 and depth == 8 and pal == 0, "her sprite isn't an indexed PNG with the first palette"

    frame = json.loads((bootleg.LF / "bootleg-full-guides/frames.json").read_text("utf-8"))["185"]
    picture = bootleg.LF / "dalva-fixes/a/frame-185/try2.png"
    cell, (ax, ay) = bootleg.cut((picture, frame["scale"], frame["axis"]))
    n = round(1024 / frame["scale"])
    x0, y0 = (round(v * n / 1024) - a for v, a in zip(frame["axis"], (ax, ay)))
    seen = cell[..., 3] > 0
    h, w = seen.shape
    rgb = np.array(Image.open(picture).convert("RGB").resize((n, n), Image.BOX)).astype(int)[y0:y0 + h, x0:x0 + w]
    edge = seen & bootleg.pub.beside(~seen) & (rgb.max(-1) - rgb.min(-1) < 45)
    rgb[edge] = 0
    near = ((rgb[:, :, None] - colours[used].astype(int)[None, None]) ** 2 * np.array([3, 5, 2])).sum(-1).argmin(-1)
    im = Image.fromarray(np.where(seen, np.array(used)[near], 0).astype("uint8"), "P")
    im.putpalette(colours.tobytes())
    f = io.BytesIO()
    im.save(f, "PNG")
    new = struct.pack("<I", w * h) + f.getvalue()
    struct.pack_into("<4h", d, node + 4, w, h, ax, ay)
    struct.pack_into("<2I", d, node + 16, size, len(new))
    struct.pack_into("<2I", d, 56, size + len(new), at_rest + len(new))
    path.write_bytes(bytes(d) + new)
    print("230,5:", w, "x", h, "axis", ax, ay)


if __name__ == "__main__":
    main()
