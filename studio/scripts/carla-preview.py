"""Turns a carla-capture.py run into one preview video: RGB | depth | segmentation side by side.

Usage: C:/Users/marco/pub/carla/venv/Scripts/python studio/scripts/carla-preview.py <run-name> [--fps 24]
Writes studio/outputs/last-fare/carla/<run-name>/preview.mp4 (H.264, plays in any browser).
"""
import argparse
from pathlib import Path

import imageio.v2 as imageio
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--fps", type=int, default=24)
    a = ap.parse_args()
    d = ROOT / "studio" / "outputs" / "last-fare" / "carla" / a.run
    names = sorted(p.name for p in (d / "rgb").glob("*.png"))
    with imageio.get_writer(d / "preview.mp4", fps=a.fps, codec="libx264", quality=8,
                            macro_block_size=16) as w:
        for n in names:
            tiles = [imageio.imread(d / k / n)[..., :3] for k in ("rgb", "depth", "seg")]
            w.append_data(np.concatenate(tiles, axis=1))
    print(f"{len(names)} frames -> {d / 'preview.mp4'}")


if __name__ == "__main__":
    main()
