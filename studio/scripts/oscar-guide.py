"""Lays out nine of King's drawings on one page, 3x3, for the character swap that turns him into Óscar. Runs locally, no GPU.
Usage: python -X utf8 studio/scripts/oscar-guide.py [set ...]
Writes outputs/pulp-fight/oscar-guides/<set>.png and layout.json: where each drawing is and where its axis falls, for the cutting."""
import json, sys
from pathlib import Path
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import ikemen_sff, made
ROOT = Path(__file__).resolve().parents[2]; KING = ROOT.parent / "pulp-fight/game/chars/King"; OUT = ROOT / "studio/outputs/pulp-fight/oscar-guides"
CELL, SCALE, BG = 512, 4, (200, 200, 200)
SETS = {"high-kick": [(0, 0), (235, 0), (250, 0), (250, 1), (250, 2), (250, 3), (250, 4), (250, 5), (0, 3)]}
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / "layout.json"; layout = json.loads(f.read_text("utf-8")) if f.exists() else {}
    for name in sys.argv[1:] or SETS:
        sprites = ikemen_sff.read(KING / "Sprite.sff", set(SETS[name])); pic, cells = Image.new("RGB", (CELL * 3, CELL * 3), BG), []
        for i, k in enumerate(SETS[name]):
            im, (ax, ay) = sprites[k]; w, h = im.width * SCALE, im.height * SCALE; assert w <= CELL - 12 and h <= CELL - 20, (k, w, h)
            x, y = i % 3 * CELL + (CELL - w) // 2, i // 3 * CELL + CELL - 24 - h; big = im.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS); pic.paste(big, (x, y), big)
            cells.append({"sprite": k, "axis": [x + ax * SCALE, y + ay * SCALE]})
        pic.filter(ImageFilter.GaussianBlur(2)).save(OUT / f"{name}.png"); made.note(OUT / f"{name}.png", meta={"What": f"King's drawings {SETS[name]}, {SCALE} times larger and slightly blurred"})
        layout[name] = {"scale": SCALE, "cols": 3, "rows": 3, "cell": [CELL, CELL], "cells": cells}; print(name, pic.size)
    f.write_text(json.dumps(layout) + "\n", "utf-8")
