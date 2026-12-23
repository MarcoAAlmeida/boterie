"""Exports Attrition portraits for jaime-games (runs locally).

Usage: python studio/scripts/export-attrition.py [<side>/<role> ...]   (default: every folder with a master)
For each studio/characters/attrition/desert/<side>/<role>/: neutral (neutral.png if present, else
master.png), talking, pleased, alarmed, grim -> background cut out (cutout.py, full frame kept so
expressions stay aligned for the mouth flap) -> 512x512 transparent WebP at
studio/characters/attrition/media/portraits/desert/<side>/<role>/<expression>.webp.
"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "studio/characters/attrition/desert"
OUT = ROOT / "studio/characters/attrition/media/portraits/desert"
spec = importlib.util.spec_from_file_location("cutout", ROOT / "studio/scripts/cutout.py")
cut = importlib.util.module_from_spec(spec); spec.loader.exec_module(cut)

# Background pockets enclosed by the figure, at 1024x1024 (found by listing enclosed near-white regions).
HOLES = {"qasr/fire-control": [(600, 390)], "dunes/intel": [(615, 798)], "qasr/barracks": [(624, 894)]}
EXPR = ["neutral", "talking", "pleased", "alarmed", "grim"]
dirs = [SRC / a for a in sys.argv[1:]] or sorted(d for d in SRC.glob("*/*") if (d / "master.png").exists())
for d in dirs:
    side, role = d.parent.name, d.name
    for e in EXPR:
        src = d / ("neutral.png" if e == "neutral" and (d / "neutral.png").exists() else "master.png" if e == "neutral" else f"{e}.png")
        if not src.exists():
            print("missing", side, role, e); continue
        im = cut.cutout(Image.open(src).convert("RGB"), crop=False, holes=HOLES.get(f"{side}/{role}", ())).resize((512, 512), Image.LANCZOS)
        out = OUT / side / role / f"{e}.webp"
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out, "WEBP", quality=90, method=6)
        print(out.relative_to(ROOT), out.stat().st_size // 1024, "KB")
