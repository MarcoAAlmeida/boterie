"""Reads sprites from an IKEMEN GO / M.U.G.E.N SFF v1 or v2 file (runs locally).

Usage: python studio/scripts/ikemen_sff.py <file.sff> <out_dir> [group ...]
Writes <group>-<item>.png (transparent) for every sprite, or only for the groups given, and
axis.json: the point of each picture that sits on the ground under the character.
Formats: v1 (PCX) and v2 (raw, RLE8, RLE5, LZ5, PNG).
"""
import io
import json
import struct
import sys
from pathlib import Path

from PIL import Image


def lz5(src, size):
    out = bytearray()
    ct, bit, i, rb, rbc = src[0], 0, 1, 0, 0
    while len(out) < size:
        d = src[i]
        i += 1
        if ct >> bit & 1:  # copy from earlier output
            if d & 0x3F == 0:
                dist = (d << 2 | src[i]) + 1
                n = src[i + 1] + 3
                i += 2
            else:
                rb |= (d & 0xC0) >> rbc
                rbc += 2
                n = (d & 0x3F) + 1
                if rbc < 8:
                    dist = src[i] + 1
                    i += 1
                else:
                    dist, rb, rbc = rb + 1, 0, 0
            for _ in range(n):
                out.append(out[-dist])
        elif d & 0xE0 == 0:  # long run of one colour
            out += bytes([d]) * (src[i] + 8)
            i += 1
        else:
            out += bytes([d & 0x1F]) * (d >> 5)
        bit += 1
        if bit == 8 and len(out) < size:
            ct, bit = src[i], 0
            i += 1
    return bytes(out[:size])


def rle8(src, size):
    out, i = bytearray(), 0
    while len(out) < size and i < len(src):
        d, n = src[i], 1
        i += 1
        if d & 0xC0 == 0x40:
            n, d = d & 0x3F, src[i]
            i += 1
        out += bytes([d]) * n
    return bytes(out[:size]).ljust(size, b"\0")


def rle5(src, size):
    out, i = bytearray(), 0
    while len(out) < size and i + 1 < len(src):
        run, d = src[i], src[i + 1]
        count, color = d & 0x7F, 0
        i += 2
        if d & 0x80:
            color = src[i]
            i += 1
        out += bytes([color]) * (run + 1)
        for _ in range(count):
            out += bytes([src[i] & 0x1F]) * ((src[i] >> 5) + 1)
            i += 1
    return bytes(out[:size]).ljust(size, b"\0")


def indexed(im, palette=None):
    if palette:
        im.putpalette(palette)
    rgba = im.convert("RGBA")
    rgba.putalpha(im.point([0] + [255] * 255, "L"))
    return rgba


def pcx(d):
    """One 8-bit PCX picture. Pillow refuses some old files whose last run goes past the end of a line."""
    x0, y0, x1, y1 = struct.unpack_from("<4H", d, 4)
    w, h, line = x1 - x0 + 1, y1 - y0 + 1, struct.unpack_from("<H", d, 66)[0]
    out, i = bytearray(), 128
    while len(out) < line * h and i < len(d):
        n, v = 1, d[i]
        i += 1
        if v >= 0xC0 and i < len(d):
            n, v = v & 0x3F, d[i]
            i += 1
        out += bytes([v]) * n
    out = out.ljust(line * h, b"\0")
    return Image.frombytes("P", (w, h), b"".join(bytes(out[r * line:r * line + w]) for r in range(h)))


def read_v1(b, only, act):
    """Old files: PCX pictures. Those that share the character's palette take it from act
    (the .act file of the chosen colour), as the game does."""
    n, at = struct.unpack_from("<2I", b, 20)
    rows, last = [], None
    for _ in range(n):
        if at + 32 > len(b):
            break
        nxt, ln, ax, ay, g, it, link, same = struct.unpack_from("<2I2h3HB", b, at)
        data = b[at + 32:nxt if nxt > at else len(b)]
        if ln:
            own = len(data) > 769 and data[-769] == 12
            if own and not same:
                last = data[-768:]
            rows.append((g, it, ax, ay, data, last))
        else:
            _, _, _, _, data, pal = rows[link] if link < len(rows) else (0, 0, 0, 0, None, None)
            rows.append((g, it, ax, ay, data, pal))
        if nxt <= at:
            break
        at = nxt
    main = next((r[5] for r in rows if r[:2] == (0, 0)), None)
    out = {}
    for g, it, ax, ay, data, pal in rows:
        if not data or (only is not None and (g, it) not in only) or (g, it) in out:
            continue
        im = pcx(data)
        if act and pal is main:
            pal = b"".join(act[c:c + 3] for c in range(765, -1, -3))  # .act files are stored backwards
        out[g, it] = (indexed(im, pal or bytes(v for v in range(256) for _ in range(3))), (ax, ay))
    return out


def read(path, only=None, act=None):
    """{(group, item): (RGBA image, (axis x, axis y))}; only: a set of (group, item) to decode;
    act: the bytes of a palette file, for v1 files"""
    b = Path(path).read_bytes()
    if b[:11] == b"ElecbyteSpr" and b[15] == 1:
        return read_v1(b, only, act)
    if b[:11] != b"ElecbyteSpr" or b[15] != 2:
        raise ValueError(f"{path} is not SFF v2")
    so, sn, po, pn, lo, _, to, _ = struct.unpack_from("<8I", b, 36)
    pals = []
    for k in range(pn):
        _, _, _, link, ofs, n = struct.unpack_from("<4H2I", b, po + 16 * k)
        pals.append(pals[link] if n == 0 else b[lo + ofs:lo + ofs + n])
    rows = [struct.unpack_from("<4H2hH2B2I2H", b, so + 28 * k) for k in range(sn)]
    out = {}
    for row in rows:
        g, it, ax, ay = row[0], row[1], row[4], row[5]
        if (only is not None and (g, it) not in only) or (g, it) in out:
            continue
        while row[10] == 0 and rows[row[6]] is not row:
            row = rows[row[6]]
        _, _, w, h, _, _, _, fmt, _, ofs, n, pal, flags = row
        start = (to if flags & 1 else lo) + ofs
        data = b[start:start + n]
        if fmt in (10, 11, 12):
            im = Image.open(io.BytesIO(data[4:]))
            if im.mode != "P":
                out[g, it] = (im.convert("RGBA"), (ax, ay))
                continue
        else:
            unpack = {0: lambda d, _: d, 2: lambda d, z: rle8(d[4:], z), 3: lambda d, z: rle5(d[4:], z),
                      4: lambda d, z: lz5(d[4:], z)}[fmt]
            im = Image.frombytes("P", (w, h), unpack(data, w * h))
        p = pals[pal]
        out[g, it] = (indexed(im, b"".join(p[c:c + 3] for c in range(0, len(p), 4)).ljust(768, b"\0")), (ax, ay))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    dest, groups = Path(sys.argv[2]), {int(g) for g in sys.argv[3:]}
    dest.mkdir(parents=True, exist_ok=True)
    axis = {}
    for (g, it), (im, ax) in read(sys.argv[1]).items():
        if not groups or g in groups:
            im.save(dest / f"{g}-{it}.png")
            axis[f"{g}-{it}"] = ax
    (dest / "axis.json").write_text(json.dumps(axis, indent=1))
    print(f"{len(axis)} sprites -> {dest}")
