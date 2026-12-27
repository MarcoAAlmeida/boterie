"""Joins the warehouse kata clips into one looping film per room (runs where ffmpeg is: the pod).
Reads studio/outputs/last-fare/kata-film-2/<room>-<clip>-s<take>/*.png, writes films/<room>.mp4 and films/<room>-slow.mp4 there.
Usage: python3 studio/scripts/warehouse-join.py [<room>-<clip>=<take> ...]   (take 1 when not named)
The order is bob, charge, a short hold, throw, return. The first frame of a clip is the last of the one before, so it is dropped.
Each frame gets the still's colours first: the model shifts them a little within a clip, which would flicker at the joins."""
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "studio/outputs/last-fare/kata-film-2"
MOVES = ["bob", "charge", "throw", "return"]


def level(job):
    src, dst, stills, t = job
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        return
    a = np.array(Image.open(src).convert("RGB"), float)
    ends = [np.array(Image.open(ROOT / s).convert("RGB").resize((a.shape[1], a.shape[0]), Image.LANCZOS), float) for s in stills]
    still = ends[0] * (1 - t) + ends[1] * t
    room = np.zeros(a.shape[:2], bool)
    room[:180] = True  # roof and walls above the fighters
    for c in range(3):
        x, y = a[..., c][room], still[..., c][room]
        for _ in range(3):
            gain, off = np.polyfit(x, y, 1)
            near = np.abs(x * gain + off - y) < 16
            if near.sum() < 5000:
                break
            x, y = x[near], y[near]
        a[..., c] = a[..., c] * np.clip(gain, .8, 1.25) + np.clip(off, -15, 15)
    Image.fromarray(a.clip(0, 255).round().astype("uint8")).save(dst, compress_level=1)


def main():
    take = dict(a.split("=") for a in sys.argv[1:])
    clips = json.loads((ROOT / "studio/batches/last-fare-kata-film-2.json").read_text(encoding="utf-8"))["clips"]
    (DIR / "level").mkdir(exist_ok=True)
    (DIR / "films").mkdir(exist_ok=True)
    for room in sorted({k.rsplit("-", 1)[0] for k in clips}):
        files, jobs = [], []
        for m in MOVES:
            c = f"{room}-{m}"
            src = sorted((DIR / f"{c}-s{take.get(c, '1')}").glob("*.png"))
            if len(src) < clips[c]["frames"]:
                break
            dst = [DIR / "level" / f"{c}-s{take.get(c, '1')}-{i:03}.png" for i in range(len(src))]
            jobs += [(s, d, (clips[c]["start"], clips[c]["end"]), i / (len(src) - 1)) for i, (s, d) in enumerate(zip(src, dst))]
            files += dst[1:] + ([dst[-1]] * 4 if m == "charge" else [dst[-1]] * 2 if m == "throw" else [])
        else:
            with ProcessPoolExecutor(8) as pool:
                list(pool.map(level, jobs))
            for name, dur in ((room, 1 / 16), (f"{room}-slow", 1 / 8)):
                lst = DIR / "films" / f"{name}.txt"
                lst.write_text("".join(f"file '{f}'\nduration {dur}\n" for f in files))
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-r", "16", "-c:v", "libx264", "-crf", "15",
                                "-pix_fmt", "yuv420p", "-movflags", "+faststart", DIR / "films" / f"{name}.mp4"], check=True)
                lst.unlink()
            print(room, len(files), "frames")
            continue
        print(room, "is missing clips")


if __name__ == "__main__":
    main()
