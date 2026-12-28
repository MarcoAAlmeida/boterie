"""Builds Bootleg Dalva as a fighter of her own in Pulp Fight, from the 467 drawings Marco accepted. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/bootleg-build.py <Pulp Fight's chars/Dalva> <folder to write> [portraits folder]
Moves, sounds and effects are the regular Dalva's; that folder is only read. The accepted tries are in
studio/characters/nina/bootleg/picks.json. The portraits folder has face.png, big.png and win.png (sprites 9000,0 to 9000,2).
"""
import hashlib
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
LF = ROOT / "studio/outputs/last-fare"
build, pub = import_module("ikemen-build"), import_module("ikemen-pub")


def drawing(n, pick):
    folder, name = pick.split("-", 1)
    return next(p for r in ("bootleg-best", "bootleg-full") if (p := LF / r / folder / f"frame-{n}" / name).exists())


def cut(job):
    """One picture to a transparent sprite: the grey ground goes, also between her arms and legs, and specks go too."""
    path, scale, axis = job
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    edge = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    ground = np.median(edge, axis=0)
    grey = (np.abs(a - ground).max(-1) < 34) & (a.max(-1) - a.min(-1) < 22)
    solid = ~grey
    for i, p in enumerate(build.parts(grey)):
        if i and len(p[0]) < 350:  # small light spots inside her are shine
            solid[p] = True
    body = build.parts(solid)
    keep = np.zeros(solid.shape, bool)
    for p in body:
        if len(p[0]) >= .01 * len(body[0][0]):
            keep[p] = True
    # trousers and leather came out grey in some drawings and bluish in others: one neutral, slightly cool grey for all
    lo, hi = a.min(-1), a.max(-1)
    dull = (hi - lo < 38) & (a[..., 2] >= a[..., 0] - 4) & (hi < 215)
    mean = a.mean(-1)
    a[dull] = np.stack([mean, mean + 1, mean + 5], -1)[dull]
    size = round(1024 / scale)
    k = keep.astype(float)
    small = lambda x: np.array(Image.fromarray(x.astype(np.float32)).resize((size, size), Image.BOX))
    cover = small(k)
    rgb = np.stack([small(a[..., c] * k) for c in range(3)], -1) / np.maximum(cover, 1e-3)[..., None]
    seen = cover > .5
    ys, xs = np.nonzero(seen)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = np.dstack([rgb.clip(0, 255).round(), seen * 255]).astype("uint8")[y0:y1, x0:x1]
    f = size / 1024
    return out, (round(axis[0] * f - x0), round(axis[1] * f - y0))


def main():
    src, out = map(Path, sys.argv[1:3])
    if out.exists():
        sys.exit(f"{out} is there already")
    picks = json.loads((ROOT / "studio/characters/nina/bootleg/picks.json").read_text("utf-8"))
    frames = json.loads((LF / "bootleg-full-guides/frames.json").read_text("utf-8"))
    sprites = ikemen_sff.read(src / "BootlegSprite.sff")
    jobs = [(str(drawing(n, p["pick"])), frames[n]["scale"], frames[n]["axis"]) for n, p in picks.items()]
    with ProcessPoolExecutor(4) as pool:
        cells = list(pool.map(cut, jobs, chunksize=8))
    pixels = np.concatenate([c[c[..., 3] > 0][::37, :3] for c, _ in cells])
    warm = pixels[pixels.max(-1).astype(int) - pixels.min(-1) > 40]  # skin, lips and gloves get their share
    colours = set()
    for px, n in ((pixels, 60), (warm, 60)):
        strip = Image.fromarray(px[None]).quantize(n, method=Image.Quantize.MEDIANCUT).convert("RGB")
        colours |= {c for _, c in strip.getcolors(256)}
    colours = sorted(colours)
    strip = Image.new("P", (1, 1))
    strip.putpalette((b"".join(bytes(c) for c in colours) + bytes(colours[0]) * (256 - len(colours))))
    key = lambda im: hashlib.md5(im.tobytes()).digest() + bytes(str(im.size), "ascii")
    old, new = {}, {}
    for (n, p), (c, axis) in zip(picks.items(), cells):
        k = tuple(p["sprite"])
        rgb = Image.fromarray(c[..., :3]).quantize(palette=strip, dither=Image.Dither.NONE).convert("RGB")
        new[k] = (Image.fromarray(np.dstack([np.array(rgb), c[..., 3]])), axis)
        old.setdefault(key(sprites[k][0]), k)
    twins = 0
    for k, (im, (x, y)) in list(sprites.items()):  # sprites that show the same picture from another ground point
        if k not in new and (t := old.get(key(im))):
            (tx, ty), (pic, (ax, ay)) = sprites[t][1], new[t]
            new[k] = (pic, (ax + x - tx, ay + y - ty))
            twins += 1
    # nothing of the old Dalva may be left: every other picture in her clothes' colours stops the build
    hers = {c[:3] for k in old.values() for _, c in sprites[k][0].getcolors(1 << 24) if c[3]}
    shown = {tuple(map(int, m)) for m in re.findall(r"^[ \t]*(\d+)[ \t]*,[ \t]*(\d+)[ \t]*,", (src / "Anim.air").read_bytes().decode("latin-1"), re.M)}
    left = []
    for k, (im, _) in sprites.items():
        few = im.getcolors(64)
        body = few and im.height > 60 and sum(n for n, c in few if c[3] and c[:3] in hers) > .9 * sum(n for n, c in few if c[3])
        if k not in new and (body or k in ((190, 7), (190, 8), (190, 9))):
            if k in shown:
                left.append(k)
            else:
                new[k] = new[0, 0]  # in no animation: her stance, so that the old drawing cannot turn up
    if left and "--unfinished" not in sys.argv:
        sys.exit(f"the old Dalva still shows in {left}; nothing written")
    print("still the old Dalva:", left or "nowhere")
    sprites.update(new)
    if len(sys.argv) > 3:
        for i, name in enumerate(("face", "big", "win")):
            im, axis = sprites[9000, i]
            sprites[9000, i] = (Image.open(Path(sys.argv[3]) / f"{name}.png").convert("RGBA").resize(im.size, Image.LANCZOS), axis)
    shutil.copytree(src, out, ignore=shutil.ignore_patterns("*Sprite.sff", "*.def"))
    mine = pub.write_sff(out / "Sprite.sff", sprites, colours, [{}] * 12)
    d = (src / "BootlegDalva.def").read_bytes().decode("latin-1")
    (out / "Bootleg.def").write_bytes(d.replace("BootlegSprite.sff", "Sprite.sff").encode("latin-1"))
    print(f"{len(picks)} drawings, {twins} sprites that repeat one, {mine} in {len(colours)} colours -> {out}")


if __name__ == "__main__":
    main()
