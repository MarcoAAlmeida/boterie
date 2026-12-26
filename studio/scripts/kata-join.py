"""Joins the kata clips into films and measures whether King and Dalva move together (runs where ffmpeg is: the pod).

Reads studio/outputs/last-fare/kata-film-1/<clip>-s<take>/*.png, writes studio/outputs/last-fare/kata-film-1/films/*.mp4.
Every frame gets the colours of the still picture first: the model shifts them a little within each clip, which flickers
at the joins. Each clip starts on the picture the one before ended on, so that first frame is dropped at every join.
Usage: python3 studio/scripts/kata-join.py [clip=take ...]   (take 1 when not named)
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

DIR = Path(__file__).resolve().parents[2] / "studio/outputs/last-fare/kata-film-1"
# "+": every second frame, twice as fast (clips asked for at that speed came out smeared)
PUNCH, KICK = ["2-punch", "3-punch-back"], ["4-knee", "5-kick", "6-kick-back"]
STILL = DIR.parent / "kata-film/punch-1.png"
FILMS = {"punch": ["bob", *PUNCH], "kick": ["bob", *KICK], "punch-fast": ["bob", *[c + "+" for c in PUNCH]],
         "kick-fast": ["bob", *[c + "+" for c in KICK]]}
FILMS["kata"] = FILMS["punch"] + FILMS["kick"] + FILMS["punch-fast"] + FILMS["kick-fast"][1:]
SPLIT = 0.5  # King stands left of this, Dalva right


def sync(files):
    """How many frames Dalva is behind King (+) or ahead (-), from how far each is from their own first picture."""
    a = np.stack([np.array(Image.open(f).convert("L").resize((320, 172)), float) for f in files])
    m = int(320 * SPLIT)
    move = [np.abs(np.diff(x, axis=0)).mean(axis=(1, 2)) for x in (a[:, :, :m], a[:, :, m:])]
    k, d = [(v - v.mean()) / (v.std() + 1e-6) for v in move]
    best = max(range(-5, 6), key=lambda s: np.mean(k[max(0, -s):len(k) - max(0, s)] * d[max(0, s):len(d) + min(0, s)]))
    return best, float(np.mean(k * d)), [round(float(v.mean()), 2) for v in move]


def level(job):
    """One frame with its background matched to the still: a gain and an offset per colour, from sky, sea and planks."""
    src, dst = job
    still = np.array(Image.open(STILL).convert("RGB").resize((1280, 688), Image.LANCZOS), float)
    a = np.array(Image.open(src).convert("RGB"), float)
    fixed = np.zeros(a.shape[:2], bool)
    fixed[:150], fixed[:, :170], fixed[:, 1130:] = True, True, True
    for c in range(3):
        x, y = a[..., c][fixed], still[..., c][fixed]
        for _ in range(3):  # what doesn't fit (a foot, a wave) is left out the next time
            gain, off = np.polyfit(x, y, 1)
            near = np.abs(x * gain + off - y) < 14
            x, y = x[near], y[near]
        a[..., c] = a[..., c] * gain + off
    Image.fromarray(a.clip(0, 255).round().astype("uint8")).save(dst, compress_level=1)


def main():
    take = dict(a.split("=") for a in sys.argv[1:])
    (DIR / "films").mkdir(exist_ok=True)
    clips = {c: sorted((DIR / f"{c}-s{take.get(c, 1)}").glob("*.png")) for c in ["bob", *PUNCH, *KICK]}
    jobs = [(f, DIR / "level" / f"{c}-{i:03}.png") for c, fs in clips.items() for i, f in enumerate(fs)]
    (DIR / "level").mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        list(pool.map(level, jobs))
    clips = {c: [d for f, d in jobs if f in fs] for c, fs in clips.items()}
    for c, f in clips.items():
        if len(f) > 8:
            lag, same, move = sync(f)
            print(f"{c}: {len(f)} frames, Dalva {lag:+d} frames from King, likeness {same:.2f}, movement King {move[0]} Dalva {move[1]}")
    for name, parts in FILMS.items():
        if not all(clips[c.rstrip("+")] for c in parts):
            print(name, "is missing clips")
            continue
        files = [f for i, c in enumerate(parts) for f in clips[c.rstrip("+")][2 if c[-1] == "+" else 1 if i else 0::2 if c[-1] == "+" else 1]]
        lst = DIR / "films" / f"{name}.txt"
        lst.write_text("".join(f"file '{f}'\nduration 0.0625\n" for f in files))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-r", "16", "-c:v", "libx264",
                        "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", DIR / "films" / f"{name}.mp4"], check=True)
        lst.unlink()
        print(name, f"{len(files) / 16:.1f} s")


if __name__ == "__main__":
    main()
