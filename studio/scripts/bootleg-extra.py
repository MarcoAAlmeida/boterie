"""The seven poses that the count of 467 missed (5920 and 5930, falling from a throw). Writes studio/batches/bootleg-extra.json, its guides
and frames.json (picture pixels per sprite pixel, and the ground point), numbered from 468.

Usage: python -X utf8 studio/scripts/bootleg-extra.py <Pulp Fight's chars/Dalva>
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
KEYS = [(5920, 0), (5920, 1), (5920, 2), (5920, 3), (5930, 0), (5930, 1), (5930, 2)]
folder = ROOT / "studio/outputs/last-fare/bootleg-extra-guides"
folder.mkdir(exist_ok=True)
sprites = ikemen_sff.read(Path(sys.argv[1]) / "Sprite.sff")
full = json.loads((ROOT / "studio/batches/bootleg-full.json").read_text("utf-8"))
ground = Image.open(ROOT / "studio/outputs/last-fare/bootleg-full-guides/1.png").convert("RGB").getpixel((4, 4))
text = next(iter(full["concepts"].values()))["text"]
frames, concepts = {}, {}
for n, k in enumerate(KEYS, 468):
    im, (ax, ay) = sprites[k]
    s = min(2.3, 940 / max(im.size))
    big = im.convert("RGBA").resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (1024 - big.width) // 2, (1024 - big.height) // 2
    pic = Image.new("RGB", (1024, 1024), ground)
    pic.paste(big, (x, y), big)
    pic.save(folder / f"{n}.png")
    frames[n] = {"sprite": k, "scale": s, "axis": [x + ax * s, y + ay * s]}
    concepts[f"frame-{n}"] = {"title": f"{k[0]},{k[1]}", "reference": f"studio/outputs/last-fare/bootleg-extra-guides/{n}.png", "text": text}
(folder / "frames.json").write_text(json.dumps(frames), "utf-8")
full |= {"name": "last-fare/bootleg-extra", "concepts": concepts, "batch_size": 4}
(ROOT / "studio/batches/bootleg-extra.json").write_text(json.dumps(full, indent=1) + "\n", "utf-8", newline="\n")
print(full["models"], text)
