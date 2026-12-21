"""frames/<anim>/*.png + anim.json -> <out>/<char>.png + <char>.json

The JSON is the PixiJS spritesheet format (the same as TexturePacker's PixiJS export):
"frames", "animations" (name -> frame list) and "meta". Our own settings (fps, loop, next,
motion) go under the extra key "boterie"; PixiJS ignores it, the game reads it from sheet.data.

Usage: python studio/scripts/pack-atlas.py [character] [out]
  character: default jah
  out: default ../jaime-games/games/jah-platformer/public/atlas (jaime-games cloned beside boterie)
"""
import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
char = sys.argv[1] if len(sys.argv) > 1 else "jah"
ANIM = ROOT / "characters" / char / "anim"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT.parents[1] / "jaime-games" / "games" / "jah-platformer" / "public" / "atlas"
cfg = json.loads((ANIM / "anim.json").read_text(encoding="utf-8"))
CW, CH = cfg["cell"]
ax, ay = cfg.get("anchor", [0.5, 1])

names, images, animations = [], [], {}
for anim in cfg["animations"]:
    files = sorted((ANIM / "frames" / anim).glob("*.png"))
    if not files:
        print(f"warning: no frames for {anim}")
        continue
    animations[anim] = []
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGBA")
        if im.size != (CW, CH):
            sys.exit(f"{f}: size {im.size}, expected {(CW, CH)}")
        key = f"{anim}_{i}"
        names.append(key)
        images.append(im)
        animations[anim].append(key)

cols = math.ceil(math.sqrt(len(images)))
rows = math.ceil(len(images) / cols)
PAD = 1  # empty pixel between cells, so neighbours never bleed in
W, H = cols * (CW + PAD), rows * (CH + PAD)
sheet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
frames = {}
for i, (key, im) in enumerate(zip(names, images)):
    x, y = (i % cols) * (CW + PAD), (i // cols) * (CH + PAD)
    sheet.paste(im, (x, y))
    frames[key] = {
        "frame": {"x": x, "y": y, "w": CW, "h": CH},
        "rotated": False,
        "trimmed": False,
        "spriteSourceSize": {"x": 0, "y": 0, "w": CW, "h": CH},
        "sourceSize": {"w": CW, "h": CH},
        "anchor": {"x": ax, "y": ay},
    }

OUT.mkdir(parents=True, exist_ok=True)
sheet.save(OUT / f"{char}.png")
data = {
    "frames": frames,
    "animations": animations,
    "meta": {"image": f"{char}.png", "format": "RGBA8888", "size": {"w": W, "h": H}, "scale": "1"},
    "boterie": {k: v for k, v in cfg.items() if k != "animations"}
    | {"animations": {k: v for k, v in cfg["animations"].items() if k in animations}},
}
(OUT / f"{char}.json").write_text(json.dumps(data, indent=1), encoding="utf-8", newline="\n")
print(f"{len(images)} frames -> {OUT / (char + '.png')} ({W}x{H})")
