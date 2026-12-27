"""Makes the smear frames of Bootleg's spinning kicks (1231 and 1201,8) from the same kick drawn whole in the frame beside them.

Usage: python -X utf8 studio/scripts/smear-spin.py <folder to write>
Each picture is moved so that its axis falls where the smear frame has it. Lines are measured on the 512-pixel picture, past the glove on her hip.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

kick = import_module("smear-kick")
OUT = Path(__file__).resolve().parents[2] / "studio/outputs/last-fare"
A, B = "bootleg-third-a/s15", "bootleg-third-b/s12"
# whole kick: its pictures, hip, ankle, half the band
WHOLE = {369: ([(A, 1), (A, 4)], (263, 160), (414, 101), 40), 372: ([(A, 1), (A, 4)], (247, 189), (431, 181), 36),
         375: ([(A, 1), (B, 2)], (243, 209), (410, 277), 36), 360: ([("bootleg-full/a", 1)], (232, 187), (418, 239), 38)}
SMEARS = {368: (369, 0.02), 370: (369, 0.1), 371: (372, 0.02), 373: (372, 0.1), 374: (375, 0.02), 376: (375, 0.1), 361: (360, 0.1)}  # from, how thin

if __name__ == "__main__":
    frames = json.loads((OUT / "bootleg-full-guides/frames.json").read_text("utf-8"))
    for n, (whole, thread) in SMEARS.items():
        pictures, hip, ankle, reach = WHOLE[whole]
        kick.THREAD = thread
        dx, dy = (round(p - q) for p, q in zip(frames[str(n)]["axis"], frames[str(whole)]["axis"]))
        for i, (folder, t) in enumerate(pictures, 1):
            im = kick.smear(Image.open(OUT / folder / f"frame-{whole}/frame-{whole}_{t:05}_.png"), hip, ankle, reach)
            ground = tuple(int(v) for v in np.median(np.array(im)[:20, :20].reshape(-1, 3), axis=0))
            moved = Image.new("RGB", im.size, ground)
            moved.paste(im, (dx, dy))
            to = Path(sys.argv[1]) / f"frame-{n}/from-{whole}-{i}.png"
            to.parent.mkdir(parents=True, exist_ok=True)
            moved.save(to)
