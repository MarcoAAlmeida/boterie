"""Builds Estela as a fighter of her own in Pulp Fight, from the drawings on the studio page. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/estela-build.py <gathered drawings> <Mature's folder> <folder to write> [--again]
  gathered drawings: what estela-all-studio.py wrote (guides/frames.json and best/). --again replaces a folder this script wrote before.
Moves, sounds and effects are Mature's; that folder is only read. Her drawings keep up to SCALE times Mature's pixels, and the
animation file shrinks them again, as with Dalva. The build stops if one of Mature's body drawings would be left.
"""
import json
import re
import shutil
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HERS = ROOT / "studio/characters/estela"
pub = import_module("ikemen-pub")
SCALE = 3.7
SHARP = 4  # portraits have this many times the usual pixels; "portraitscale" shrinks them
ALL = 1792  # pictures in Mature's file, every one looked at: 404 bodies, 67 copies of them, 1318 effects, 3 portraits
# sprite: picture, part of it to show (x, y, width), size and ground point in the game (as Bootleg Dalva's)
PORTRAITS = {(9000, 0): ("face", 330, 0, 480, (100, 100), (0, 0)), (9000, 1): ("bust-calm", 80, 0, 830, (480, 576), (0, 16)),
             (9000, 2): ("bust-win", 270, 5, 540, (768, 708), (96, 148))}
FRAME = re.compile(r"^([ \t]*-?\d+[ \t]*,[ \t]*-?\d+[ \t]*,[^;\r\n]*?)([ \t]*(?:;[^\r\n]*)?)$")


def picture(name):
    """An accepted portrait or scene of estela-art.py."""
    batch, rest = json.loads((HERS / "pictures.json").read_text("utf-8"))[name].split("/", 1)
    im = Image.open(ROOT / f"studio/outputs/last-fare/estela-art-{batch}" / rest).convert("RGB")
    return im.crop((10, 10, im.width - 10, im.height - 10))  # the model's thin line along the edges


def cut_in(sprites, air, cns):
    """Her eyes slide in behind her when a super move starts, as with Bootleg Dalva."""
    im = picture("eyes")
    h = im.width * 9 // 16
    y = (im.height - h) // 2
    framed = Image.new("RGBA", (816, 466), (18, 14, 20, 255))
    framed.paste(im.crop((0, y, im.width, y + h)).resize((800, 450), Image.LANCZOS), (8, 8))
    if (9200, 0) in sprites or re.search(r"(?i)begin action 9200\]", air):
        sys.exit("9200 is taken")
    sprites[9200, 0] = framed, (0, 0)
    air += "\r\n\r\n[Begin Action 9200]\r\n9200,0, 0,0, 44,,,0.25,0.25\r\n"
    out, state, n = [], 0, 0
    for block in re.split(r"(?m)(?=^\[)", cns):
        if m := re.match(r"(?i)\[statedef\s+(-?\d+)", block):
            state = int(m[1])
        if 3000 <= state < 3200 and re.search(r"(?mi)^type\s*=\s*superpause", block):
            when = "\r\n".join(x.rstrip() for x in block.splitlines() if re.match(r"(?i)trigger", x))
            out.append(f"[State {state}, Cut-in]\r\ntype = Explod\r\n{when}\r\nanim = 9200\r\nID = 9200\r\npostype = back\r\npos = -66, 44\r\n"
                       "vel = 1.5, 0\r\nsprpriority = -5\r\nremovetime = 44\r\nsupermovetime = 9999\r\npausemovetime = 9999\r\nownpal = 1\r\n\r\n")
            n += 1
        out.append(block)
    print(n, "super starts show her eyes")
    return air, "".join(out)


def drawing(path, scale, axis):
    """Cropped, at most SCALE times Mature's size; and her ground point in it, and its scale in the game."""
    im = Image.open(path).convert("RGBA")
    k = min(scale, SCALE)
    if k < scale:
        a = np.array(im).astype(np.float32)
        a[..., :3] *= a[..., 3:] / 255
        size = (round(im.width * k / scale), round(im.height * k / scale))
        b = np.dstack([np.array(Image.fromarray(a[..., c]).resize(size, Image.BOX if k < scale / 2 else Image.LANCZOS)) for c in range(4)]).clip(0, 255)
        b[..., :3] /= np.maximum(b[..., 3:], 1) / 255
        im = Image.fromarray(b.clip(0, 255).round().astype(np.uint8), "RGBA")
        axis = [v * k / scale for v in axis]
    x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox()
    return im.crop((x0, y0, x1, y1)), (round(axis[0] - x0), round(axis[1] - y0)), 1 / k


def animations(text, have, scale):
    """Her scale on each of her frames; a frame whose picture is not in the file shows the nearest one before it (or after it)."""
    out, filled = [], {}
    for part in re.split(r"(?mi)^(?=[ \t]*\[begin action)", text):
        lines, action = part.split("\n"), re.match(r"(?i)\s*\[begin action\s+(-?\d+)", part)
        rows = [(n, m) for n, l in enumerate(lines) if action and (m := FRAME.match(l.rstrip("\r")))]
        keys = [tuple(int(v) for v in m[1].split(",")[:2]) for _, m in rows]
        good = [i for i, k in enumerate(keys) if k in have or k[0] < 0]
        hers = any(k in scale for k in keys)
        for i, (n, m) in enumerate(rows):
            f, k = [v.strip() for v in m[1].split(",")], keys[i]
            if k not in have and k[0] >= 0 and hers and good:
                k = keys[max((g for g in good if g < i), default=good[0])]
                f[:2] = map(str, k)
                filled.setdefault(int(action[1]), []).append(keys[i])
            if k in scale:
                if len(f) > 7:
                    sys.exit(f"action {action[1]} has a scale already")
                s = f"{scale[k]:.5f}"
                lines[n] = ",".join((f + ["", ""])[:7] + [s, s]) + m[2] + ("\r" if lines[n].endswith("\r") else "")
        out.append("\n".join(lines))
    return "".join(out), filled


def once(text, old, new):
    if text.count(old) != 1:
        sys.exit(f"{text.count(old)} times in the file, expected once: {old!r}")
    return text.replace(old, new)


def main():
    args = [a for a in sys.argv[1:] if a != "--again"]
    given, src, out = map(Path, args)
    if out.exists():
        if "--again" not in sys.argv or not (out / "Estela.def").exists() or out.resolve() == src.resolve():
            sys.exit(f"{out} is there already")
    frames = json.loads((given / "guides/frames.json").read_text("utf-8"))
    sprites = ikemen_sff.read(src / "cvsmature.sff", None, (src / "act004.act").read_bytes())
    if len(sprites) != ALL:
        sys.exit(f"{len(sprites)} pictures in Mature's file, expected {ALL}")
    scale, copies, ground = {}, 0, {k: axis for k, (_, axis) in sprites.items()}
    for n, f in frames.items():
        files = list((given / f"best/frame-{n}").glob("*.png"))
        if len(files) != 1:
            sys.exit(f"drawing {n}: {len(files)} pictures")
        im, axis, s = drawing(files[0], f["scale"], f["axis"])
        first = tuple(f["sprite"])
        for k in [first, *map(tuple, f.get("same", []))]:
            (x0, y0), (x, y) = ground[first], ground[k]  # a copy may stand on another ground point
            sprites[k] = im, (axis[0] + round((x - x0) / s), axis[1] + round((y - y0) / s))
            scale[k] = s
            copies += k != first
    if (len(frames), copies) != (404, 67):
        sys.exit(f"{len(frames)} drawings and {copies} copies, expected 404 and 67: an old one would show")
    for k, (name, x, y, w, size, axis) in PORTRAITS.items():
        im = picture(name)
        sprites[k] = im.crop((x, y, x + w, y + round(w * size[1] / size[0]))).resize(size, Image.LANCZOS).convert("RGBA"), axis

    text = lambda name: (src / name).read_bytes().decode("latin-1")
    air = text("cvsmature.air")
    # action 1001 is there twice: the slash as it is used, and an old ending whose pictures don't exist
    parts = re.split(r"(?mi)^(?=\[begin action)", air)
    old = [p for p in parts if re.match(r"(?i)\[begin action 1001\]", p)][1:]
    if len(old) != 1 or not re.search(r"(?m)^1001,0,", old[0]):
        sys.exit("the leftover copy of action 1001 is not where it was")
    parts.remove(old[0])
    air, filled = animations("".join(parts), sprites.keys(), scale)

    cmd = text("cvsmature.cmd")
    code = "".join(text(f) for f in ("cvsmature.cns", "groove.cns", "config.txt"))
    for state in (1200, 3200):  # the computer player may start these, but the moves were never finished
        if re.search(rf"(?i)\[statedef\s+{state}\]", code):
            sys.exit(f"state {state} exists")
        cmd, n = re.subn(rf"(?mi)^(value[ \t]*=[ \t]*{state}[ \t]*\r?\n)", r"\1triggerall = 0" + "\r\n", cmd)
        if n != 1:
            sys.exit(f"{n} starts of state {state}")

    air, cns = cut_in(sprites, air, text("cvsmature.cns"))

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for a, b in (("groove.cns",) * 2, ("config.txt",) * 2, ("cvsmature.snd", "Estela.snd"), ("README!!.txt", "Mature-README.txt")):
        shutil.copyfile(src / a, out / b)
    (out / "Estela.cns").write_bytes(cns.encode("latin-1"))
    (out / "Estela.air").write_bytes(air.encode("latin-1"))
    (out / "Estela.cmd").write_bytes(cmd.encode("latin-1"))
    shutil.copyfile(HERS / "ikemen/movelist.dat", out / "movelist.dat")
    pub.write_sff(out / "Estela.sff", sprites, [], [{}] * 12)
    # the author's name stays Warusaki3: other fighters by the same author look for it to agree on shared rules
    (out / "Estela.def").write_text(f"""[Info]
name = "Estela Vidal"
displayname = "Estela Vidal"
portraitscale = {1 / SHARP}
versiondate = 12,28,2026
mugenversion = 06,14,2003
author = "Warusaki3" ; Marco's Estela, on CVS Mature by tJ, which is based on Warusaki3's fighters
pal.defaults = 1,2,3,4,5,6,7,8,9,10,11,12
localcoord = 320,240

[Files]
cmd = Estela.cmd
cns = Estela.cns
st = Estela.cns
st1 = groove.cns
st2 = config.txt
stcommon = common1.cns
sprite = Estela.sff
anim = Estela.air
sound = Estela.snd
movelist = movelist.dat
""", "utf-8", newline="\r\n")
    print(f"{len(frames)} drawings, {copies} copies, {len(sprites) - len(scale) - 4} effects -> {out}")
    print("missing pictures filled in actions:", {a: len(v) for a, v in filled.items()})


if __name__ == "__main__":
    main()
