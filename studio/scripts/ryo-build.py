"""Builds Ryo Nakamura as a fighter of his own in Pulp Fight, from the drawings Marco accepted. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ryo-build.py <Ryu's folder> <folder to write> [--again]
Run ryo-gather.py first. --again replaces a folder this script wrote before. Moves, sounds and effects are Ryu's (vanilla); that folder is only read.
The build stops if one of Ryu's body drawings would be left.

A thrown fighter is shown at the scale in the thrower's animation file, and our fighters' drawings are 3.7 times the usual size. So:
  - Ryo's thrown animations are there twice: at the usual size for the old fighters, and +20000 at our scale for the fighters in OURS;
  - when an old fighter throws Ryo, state -4 shrinks him to our scale.
"""
import json
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HIS, GIVEN = ROOT / "studio/characters/ryo", ROOT / "studio/outputs/last-fare/ryo-build"
estela, pub = import_module("estela-build"), import_module("ikemen-pub")
SHARP, NL = estela.SHARP, "\r\n"
ALL = 1141  # pictures in Ryu's file, every one looked at: 626 bodies, 23 jokes nothing starts, 489 effects (with the punching bag), 3 portraits
JOKES = {7688, 7689, 9021, 19030}
OURS = ("Dalva", "Bootleg Dalva", "Estela Vidal", "Ryo Nakamura")  # fighters with drawings of 3.7 times the usual size
# sprite: picture, part of it to show (x, y, width), size and ground point in the game (as Estela's)
PORTRAITS = {(9000, 0): ("face", 190, 30, 660, (100, 100), (0, 0)), (9000, 1): ("bust-calm", 40, 0, 850, (480, 576), (0, 16)),
             (9000, 2): ("bust-win", 0, 0, 1024, (768, 708), (96, 148))}
one_of = lambda who: "(" + " || ".join(f'{who}name = "{n}"' for n in OURS) + ")"


def art(name):
    return Image.open(HIS / f"art/{name}.png").convert("RGB")


def draw(item):
    name, f = item
    return estela.drawing(GIVEN / f"best/{name}.png", f["scale"], f["axis"])


def super_picture():
    """The big picture of a level 2 or 3 super. The game adds it to a dark screen, so it fades to black at the edges."""
    im = art("super-fist")
    w = im.height * 4 // 3
    im = im.crop((im.width // 2 - w // 2, 0, im.width // 2 - w // 2 + w, im.height)).resize((1280, 960), Image.LANCZOS)
    a = np.array(im).astype(float)
    y, x = np.mgrid[:960, :1280]
    edge = np.minimum(np.minimum(x, 1279 - x) / 200, np.minimum(y, 959 - y) / 70).clip(0, 1)
    return Image.fromarray((a * edge[..., None]).round().astype(np.uint8)).convert("RGBA")


def animations(text, have, scale, thrown):
    """His scale on each of his frames; the animations of a thrown opponent are kept, and copied at our scale to +20000."""
    out, copies, filled = [], [], {}
    for part in re.split(r"(?mi)^(?=[ \t]*\[begin action)", text):
        m = re.match(r"(?i)\s*\[begin action\s+(-?\d+)", part)
        action = int(m[1]) if m else None
        if action in JOKES:
            continue
        lines = part.split("\n")
        rows = [(n, r) for n, l in enumerate(lines) if m and (r := estela.FRAME.match(l.rstrip("\r")))]
        keys = [tuple(int(v) for v in r[1].split(",")[:2]) for _, r in rows]
        good = [i for i, k in enumerate(keys) if k in have or k[0] < 0]
        for i, (n, r) in enumerate(rows):
            f, k = [v.strip() for v in r[1].split(",")], keys[i]
            if k not in have and k[0] >= 0 and good and any(q in scale for q in keys):
                k = keys[max((g for g in good if g < i), default=good[0])]
                f[:2] = map(str, k)
                filled.setdefault(action, []).append(keys[i])
            if k in scale or k == (7525, 0):
                f += [""] * (7 - len(f))
                size = [float(v or 1) for v in (f[7:9] + ["", ""])[:2]]
                f[7:9] = [f"{v * (scale[k] if k in scale else .5):.5f}" for v in size]
                lines[n] = ",".join(f) + r[2] + ("\r" if lines[n].endswith("\r") else "")
        if action in thrown:
            out.append(part)
            copies.append(re.sub(r"(?i)(begin action\s+)\d+", rf"\g<1>{action + 20000}", "\n".join(lines), count=1))
        else:
            out.append("\n".join(lines))
    return "".join(out).rstrip() + NL * 2 + "".join(copies).rstrip() + NL, filled


def throws(code):
    """The thrown animation at the opponent's own scale. Returns the code and the animations' numbers."""
    used = set()

    def one(m):
        a = int(m[2])
        if a // 1000 == 5:  # a falling animation every fighter has
            return m[0]
        used.add(a)
        return f"{m[1]}ifelse({one_of('')}, {a + 20000}, {a})"
    parts = re.split(r"(?m)(?=^\[)", code)
    for i, p in enumerate(parts):
        if re.search(r"(?mi)^type\s*=\s*changeanim2", p):
            parts[i] = re.sub(r"(?mi)^(value\s*=\s*)(\d+)(?=[ \t]*(?:;.*)?\r?$)", one, p)
    code = "".join(parts)
    for a in used:
        code = re.sub(rf"(?mi)^(trigger\w+\s*=\s*)anim = {a}(?=[ \t]*\r?$)", rf"\g<1>anim = {a} || anim = {a + 20000}", code)
    return code, used


def cut_in(code):
    """His eyes slide in behind him when a super starts, as with Bootleg Dalva and Estela; the big supers have their own full picture."""
    states = re.split(r"(?mi)(?=^\[statedef)", code)
    n = 0
    for i, s in enumerate(states):
        blocks = re.split(r"(?m)(?=^\[)", s)
        if re.search(r"(?mi)^stateno\s*=\s*75[12]0", s):
            continue
        for j, b in enumerate(blocks):
            if re.search(r"(?mi)^type\s*=\s*superpause", b):
                when = NL.join(x.rstrip() for x in b.splitlines() if re.match(r"(?i)trigger", x))
                blocks[j] = (f"[State 9200, Cut-in]{NL}type = Explod{NL}{when}{NL}anim = 9200{NL}ID = 9200{NL}postype = back{NL}pos = -66, 44{NL}"
                             f"vel = 1.5, 0{NL}sprpriority = -5{NL}removetime = 44{NL}supermovetime = 9999{NL}pausemovetime = 9999{NL}ownpal = 1{NL}{NL}") + b
                n += 1
        states[i] = "".join(blocks)
    return "".join(states), n


def main():
    src, out = (Path(a) for a in sys.argv[1:] if a != "--again")
    if out.exists() and ("--again" not in sys.argv or not (out / "Ryo.def").exists() or out.resolve() == src.resolve()):
        sys.exit(f"{out} is there already")
    frames = json.loads((GIVEN / "frames.json").read_text("utf-8"))
    plan = json.loads((HIS / "ikemen/full-run.json").read_text("utf-8"))
    sprites = ikemen_sff.read(src / "ryusprite.sff")
    if len(sprites) != ALL:
        sys.exit(f"{len(sprites)} pictures in Ryu's file, expected {ALL}")
    key = lambda k: tuple(map(int, k.split("-")))
    same, scale, ground = {}, {}, {k: a for k, (_, a) in sprites.items()}
    for a, b in plan["reuse"].items():
        if key(a)[0] in JOKES:
            continue
        same.setdefault(b, []).append(a)
    with ProcessPoolExecutor(6) as pool:
        drawn = list(pool.map(draw, frames.items(), chunksize=12))
    for name, (im, axis, s) in zip(frames, drawn):
        for k in map(key, [name, *same.pop(name, [])]):
            (x0, y0), (x, y) = ground[key(name)], ground[k]  # a copy may stand on another ground point
            sprites[k] = im, (axis[0] + round((x - x0) / s), axis[1] + round((y - y0) / s))
            scale[k] = s
    if same or (len(frames), len(scale)) != (582, 626):
        sys.exit(f"{len(frames)} drawings for {len(scale)} pictures, expected 582 for 626; without a drawing: {same}")
    sprites = {k: v for k, v in sprites.items() if k[0] not in JOKES and k not in ((7526, 0), (7527, 0))}  # and the big pictures of Evil and Master Ryu
    for k, (name, x, y, w, size, axis) in PORTRAITS.items():
        im = art(name)
        box = Image.new("RGB", (w, round(w * size[1] / size[0])), im.getpixel((12, 12)))
        box.paste(im, (-x, -y))
        sprites[k] = box.resize(size, Image.LANCZOS).convert("RGBA"), axis
    sprites[7525, 0] = super_picture(), (640, 480)
    eyes = art("super-eyes-brown")
    h = eyes.width * 9 // 16
    framed = Image.new("RGBA", (816, 466), (18, 14, 20, 255))
    framed.paste(eyes.crop((0, (eyes.height - h) // 2, eyes.width, (eyes.height - h) // 2 + h)).resize((800, 450), Image.LANCZOS), (8, 8))
    sprites[9200, 0] = framed, (0, 0)

    text = lambda name: (src / name).read_bytes().decode("latin-1")
    states, thrown = {}, set()
    for f in ("ryusystem.st", "ryunormal.st", "ryuspecial.st", "ryusuper.st", "ryuhelper.st", "ryuzss.zss", "inputs.zss"):
        states[f] = text(f"states/{f}")
        if f.endswith(".st"):
            states[f], used = throws(states[f])
            thrown |= used
    states["ryusuper.st"], n = cut_in(states["ryusuper.st"])
    print(n, "super starts show his eyes; thrown animations:", sorted(thrown))
    states["ryuhelper.st"] = states["ryuhelper.st"].replace("ifelse((root, var(1) = 3), 7527, ifelse((root, var(1) = 2), 7526, 7525))", "7525")
    if any(re.search(r"\b752[67]\b", s) for s in states.values()):
        sys.exit("the big pictures of Evil or Master Ryu are still used")
    # -4 runs always, also while another fighter has him
    states["ryusystem.st"] = estela.once(states["ryusystem.st"], "[Statedef -4]" + NL, "[Statedef -4]" + NL + NL + NL.join((
        "[State -4, His size when an old fighter throws him]", "type = angledraw", "trigger1 = !ishelper && animplayerno != playerno",
        *(f'trigger1 = stateowner, name != "{o}"' for o in OURS),
        f"scale = {scale[0, 0]:.5f}, {scale[0, 0]:.5f}", "ignorehitpause = 1")) + NL)
    states["ryusystem.st"] = estela.once(states["ryusystem.st"], "Master Ryu...", "Master Ryo...")
    air = text("ryuanim.air")
    if re.search(r"(?i)begin action (9200|2\d{4})\]", air):
        sys.exit("9200 or 2xxxx is taken")
    air, filled = animations(air, sprites.keys(), scale, thrown)
    air += f"{NL}[Begin Action 9200]{NL}9200,0, 0,0, 44,,,0.25,0.25{NL}"

    if out.exists():
        shutil.rmtree(out)
    (out / "states").mkdir(parents=True)
    for a, b in (("CONFIG.txt", "config.txt"), ("ryusound.snd", "Ryo.snd"), ("ryucns.cns", "Ryo.cns"), ("ryucmd.cmd", "Ryo.cmd"), ("README.txt", "Ryu-README.txt"),
                 ("ryuwin.mp3", "ryuwin.mp3"), ("movelists/normalmovelist.dat", "movelist.dat")):
        shutil.copyfile(src / a, out / b)
    for f, s in states.items():
        (out / "states" / f).write_bytes(s.encode("latin-1"))
    (out / "Ryo.air").write_bytes(air.encode("latin-1"))
    pub.write_sff(out / "Ryo.sff", sprites, [], [{}] * 12)
    own = text("normalryu.def")
    own = own[own.index("[Statedef 5900]"):]  # the start of a fight: vanilla Ryu's settings
    # the author's name stays: other fighters by the same author look for it to agree on shared rules
    head = f"""[Info]
name = "Ryo Nakamura"
displayname = "Ryo Nakamura"
lifebarname = "Ryo Nakamura"
portraitscale = {1 / SHARP}
versiondate = 12,29,2026
mugenversion = 1.1
ikemenversion = 0.99
author = "Phantom.of.the.Server" ; Marco's Ryo, on Ryu by Phantom.of.the.Server
pal.defaults = 1,2,3,4,5,6,7,8,9,10,11,12
localcoord = 320,240

[Files]
cmd = Ryo.cmd
cns = Ryo.cns
st1 = Ryo.def
st2 = states/ryusystem.st
st3 = states/ryunormal.st
st4 = states/ryuspecial.st
st5 = states/ryusuper.st
st6 = states/ryuhelper.st
st7 = states/ryuzss.zss
st8 = states/inputs.zss
st9 = config.txt
stcommon = common1.cns
sprite = Ryo.sff
anim = Ryo.air
sound = Ryo.snd
movelist = movelist.dat

"""
    (out / "Ryo.def").write_bytes((head.replace("\n", NL) + own).encode("latin-1"))
    print(f"{len(frames)} drawings for {len(scale)} pictures, {len(sprites) - len(scale) - 5} effects -> {out}, {(out / 'Ryo.sff').stat().st_size >> 20} MB")
    print("missing pictures filled in actions:", {a: len(v) for a, v in filled.items()})


if __name__ == "__main__":
    main()
