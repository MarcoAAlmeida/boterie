"""Collects the chosen clip takes into the mini room's frame folders (runs locally, no GPU).

Usage:
  python studio/scripts/room_frames.py <out_dir>        e.g. ../jaime-games/games/atelier-room/public/tia

The loose frames go to studio/outputs/tia/room-frames/<anim>/ (for review); <out_dir> gets packed
spritesheets atlas-N.png + atlas-N.json (PixiJS format, 2048 px pages) and anims.json, so a phone
downloads a few files instead of a thousand.

Input: the processed clips from clip_sprites.py (studio/outputs/<batch>/px/<clip>/NN.png, one
shared crop box per clip, feet on the bottom row when she stands).
Output: frames per <anim>, and anims.json with frames, fps, loop and "ax", the
x of her body centre in the cell (the sprite's anchor, so switching animations doesn't shift her).

What it does per kind of clip:
  loop     take the frames as they are (clip_sprites already picked the loop)
  oneoff   drop the still frames at the start and end (first-last-frame clips stand for a while)
  jump     split at the feet's lift into rise, fall and land; rise and fall are moved down so the
           feet sit on the cell bottom (the game's physics owns the height)
  bump     start at the moment she touches the wall (her furthest point forward)
  turn     every 2nd frame, so the turn is quick
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops

OUT = Path(__file__).resolve().parents[1] / "outputs" / "tia"

# (anim name, batch, clip, kind, fps)
PICKS = [
    ("idle-e-1", "tia-wan-e-2", "idle-s7", "loop", 16),
    ("idle-e-2", "tia-wan-e-2", "idle-s21", "loop", 16),
    ("idle-e-3", "tia-wan-e-2", "idle-s42", "loop", 16),
    ("idle-w-1", "tia-wan-w-1", "idle-s7", "loop", 16),
    ("idle-w-2", "tia-wan-w-1", "idle-s21", "loop", 16),
    ("idle-w-3", "tia-wan-w-1", "idle-s42", "loop", 16),
    ("walk-e", "tia-wan-e-2", "walk-s7", "loop", 16),
    ("walk-w", "tia-wan-w-1", "walk-s7", "loop", 16),
    ("run-e", "tia-wan-e-2", "run-s7", "loop", 20),
    ("run-w", "tia-wan-w-1", "run-s7", "loop", 20),
    ("jump-e", "tia-wan-e-2", "jump-s42", "jump", 16),
    ("jump-w", "tia-wan-w-1", "jump-s7", "jump", 16),
    ("leap-e", "tia-wan-e-3", "runjump-s7", "jump", 16),
    ("leap-w", "tia-wan-w-1", "runjump-s7", "jump", 16),
    ("bump-e", "tia-wan-e-3", "bump-s7", "bump", 20),
    ("bump-w", "tia-wan-w-1", "bump-s7", "bump", 20),
    ("turn-front-1", "tia-wan-turn-1", "turn-front-s7", "turn", 30),
    ("turn-front-2", "tia-wan-turn-1", "turn-front-s42", "turn", 30),
    ("turn-back-1", "tia-wan-turn-1", "turn-back-s7", "turn", 30),
    ("turn-back-2", "tia-wan-turn-1", "turn-back-s21", "turn", 30),
    ("turn-back-3", "tia-wan-turn-1", "turn-back-s42", "turn", 30),
    ("slide-face-e", "tia-wan-slide-1", "slide-face-e-s7", "loop", 14),
    ("slide-face-w", "tia-wan-slide-1", "slide-face-w-s21", "loop", 14),
    ("slide-away-e", "tia-wan-slide-1", "slide-away-e-s21", "loop", 14),
    ("slide-away-w", "tia-wan-slide-1", "slide-away-w-s7", "loop", 14),
]
for d, b in (("e", "tia-wan-e-3"), ("w", "tia-wan-w-1")):
    for x in ("yawn", "look", "smooth", "sway"):
        PICKS.append((f"{x}-{d}", b, f"{x}-s7", "oneoff", 16))


def frames(batch, clip):
    return [Image.open(p).convert("RGBA") for p in sorted((OUT / batch / "px" / clip).glob("[0-9][0-9].png"))]


def diff(a, b):
    """Share of pixels that differ between two frames of the same size."""
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
    return d.histogram()[255] / (a.width * a.height)


def trim_still(fs, eps=0.012):
    """Drop frames at both ends that barely differ from the first / last frame (keep one of each)."""
    s = 0
    while s + 1 < len(fs) and diff(fs[s + 1], fs[0]) < eps:
        s += 1
    e = len(fs) - 1
    while e - 1 > s and diff(fs[e - 1], fs[-1]) < eps:
        e -= 1
    return fs[s:e + 1]


def lift(im):
    """Empty rows under the feet: 0 when she stands on the cell bottom."""
    box = im.getchannel("A").getbbox()
    return im.height - box[3] if box else 0


def grounded(im):
    """Move the figure down so the feet touch the cell bottom."""
    n = lift(im)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, n))
    return out


def split_jump(fs):
    lifts = [lift(f) for f in fs]
    up = [i for i, v in enumerate(lifts) if v > 2]
    take_off, touch = up[0], up[-1] + 1
    peak = max(range(take_off, touch), key=lambda i: lifts[i])
    rise = [grounded(f) for f in fs[max(0, take_off - 2):peak + 1]]  # the push-off, then up to the peak
    fall = [grounded(f) for f in fs[peak + 1:touch]]
    land = fs[touch:touch + 6]
    return rise, fall or [rise[-1]], land


def body_x(im):
    """x of the body centre: middle of the opaque pixels in the band from 55% to 75% of the height."""
    a = im.getchannel("A").load()
    xs = [x for y in range(int(im.height * 0.55), int(im.height * 0.75)) for x in range(im.width) if a[x, y]]
    return round(sum(xs) / len(xs)) if xs else im.width // 2


def save(out, name, fs, fps, loop):
    d = out / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for i, f in enumerate(fs):
        f.save(d / f"{i:02d}.png")
    box = fs[0].getchannel("A").getbbox()  # x0/x1: her left and right edge (a wall slide touches the wall there)
    return {"frames": len(fs), "fps": fps, "loop": loop, "ax": body_x(fs[0]), "x0": box[0], "x1": box[2],
            "w": fs[0].width, "h": fs[0].height}


def pack(frames_dir, anims, out, page=2048):
    """Shelf-pack every frame into 2048 px pages; one PixiJS spritesheet JSON per page."""
    for old in out.glob("atlas-*"):
        old.unlink()
    items = [(name, i, Image.open(frames_dir / name / f"{i:02d}.png")) for name, a in anims.items() for i in range(a["frames"])]
    pages, x, y, row = [[]], 0, 0, 0
    for name, i, im in items:
        if x + im.width > page:
            x, y, row = 0, y + row + 1, 0
        if y + im.height > page:
            pages.append([])
            x, y, row = 0, 0, 0
        pages[-1].append((name, i, im, x, y))
        x += im.width + 1
        row = max(row, im.height)
    for n, items in enumerate(pages):
        h = max(y + im.height for _, _, im, _, y in items)
        sheet = Image.new("RGBA", (page, h), (0, 0, 0, 0))
        data = {"frames": {}, "meta": {"image": f"atlas-{n}.png", "format": "RGBA8888", "size": {"w": page, "h": h}, "scale": 1}}
        for name, i, im, x, y in items:
            sheet.paste(im, (x, y))
            data["frames"][f"{name}/{i:02d}"] = {"frame": {"x": x, "y": y, "w": im.width, "h": im.height}, "rotated": False,
                                                 "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": im.width, "h": im.height},
                                                 "sourceSize": {"w": im.width, "h": im.height}}
        sheet.save(out / f"atlas-{n}.png", optimize=True)
        (out / f"atlas-{n}.json").write_text(json.dumps(data))
    return len(pages)


def main():
    atlas_dir = Path(sys.argv[1])
    atlas_dir.mkdir(parents=True, exist_ok=True)
    out = OUT / "room-frames"
    out.mkdir(parents=True, exist_ok=True)
    anims = {}
    for name, batch, clip, kind, fps in PICKS:
        fs = frames(batch, clip)
        if kind == "loop":
            anims[name] = save(out, name, fs, fps, True)
        elif kind == "oneoff":
            anims[name] = save(out, name, trim_still(fs), fps, False)
        elif kind == "turn":
            anims[name] = save(out, name, fs[::2], fps, False)
        elif kind == "bump":
            fs = trim_still(fs)
            east = name.endswith("-e")
            reach = [(f.getchannel("A").getbbox() or (0, 0, 0, 0)) for f in fs]
            n = int(len(fs) * 0.6)
            contact = max(range(n), key=lambda i: reach[i][2]) if east else min(range(n), key=lambda i: reach[i][0])
            anims[name] = save(out, name, fs[contact:], fps, False)
        elif kind == "jump":
            rise, fall, land = split_jump(fs)
            d = name[-1]
            base = name[:-2]
            anims[f"{base}-rise-{d}"] = save(out, f"{base}-rise-{d}", rise, fps, False)
            anims[f"{base}-fall-{d}"] = save(out, f"{base}-fall-{d}", fall, fps, False)
            anims[f"{base}-land-{d}"] = save(out, f"{base}-land-{d}", land, 24, False)
        a = anims.get(name) or anims[f"{name[:-2]}-rise-{name[-1]}"]
        print(f"{name:14s} {kind:6s} {a['frames']:3d} frames")
    pages = pack(out, anims, atlas_dir)
    (atlas_dir / "anims.json").write_text(json.dumps({"pages": pages, "anims": anims}, indent=1))
    print(f"{len(anims)} animations, {pages} atlas pages -> {atlas_dir} (loose frames in {out})")


if __name__ == "__main__":
    main()
