"""Builds the jah-v3a bootstrap dataset from Marco's picks of the jah-v3-clean batch (runs locally).

Picks: studio/lora/jah-v3a/picks.json, {"jah01": "d35/0", "jah02": "d50/1", ...}: crop -> model/image
index (0 or 1, the order in the contact sheet). Captions come from prep-v3-sources.py: trigger
"jahlion" + pose/view/expression, never his looks. Each image is also mirrored.
Writes studio/outputs/jah/lora-v3a-dataset/<name>.png + .txt and review.jpg.

Usage: python studio/scripts/make-dataset-v3a.py
"""
import json
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "studio/outputs/jah/jah-v3-clean"
OUT = ROOT / "studio/outputs/jah/lora-v3a-dataset"
TRIGGER = "jahlion"

CAPTIONS = {}  # read from prep-v3-sources.py, the single source of the captions
for line in (ROOT / "studio/scripts/prep-v3-sources.py").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line.startswith('"jah') and '": "' in line:
        k, v = line.split('": "', 1)
        CAPTIONS[k.strip('"')] = v.rstrip('",')

picks = json.loads((ROOT / "studio/lora/jah-v3a/picks.json").read_text(encoding="utf-8"))
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("*"):
    old.unlink()
thumbs = []
for crop, pick in picks.items():
    model, idx = pick.split("/")
    files = sorted((SRC / model / crop).glob("*.png"))
    im = Image.open(files[int(idx)]).convert("RGB")
    cap = f"{TRIGGER}, {CAPTIONS[crop]}, full body".replace(", tall", "")
    for suffix, img in (("", im), ("-m", ImageOps.mirror(im))):
        img.save(OUT / f"{crop}{suffix}.png")
        (OUT / f"{crop}{suffix}.txt").write_text(cap, encoding="utf-8", newline="\n")
    t = im.copy()
    t.thumbnail((200, 290))
    ImageDraw.Draw(t).text((4, 4), crop, fill="black")
    thumbs.append(t)

sheet = Image.new("RGB", (210 * 8, 300 * ((len(thumbs) + 7) // 8)), "white")
for i, t in enumerate(thumbs):
    sheet.paste(t, ((i % 8) * 210, (i // 8) * 300))
sheet.save(OUT / "review.jpg", quality=88)
print(f"{len(picks)} picks -> {2 * len(picks)} images in {OUT}")
