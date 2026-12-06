"""Copies and composes the stage-2 placeholder art for the hub (runs locally).

All sources are Ninja Adventure (pixel-boy, CC0). Placeholders only: the band's real art
comes in stage 6. Writes into studio/hub/public/:
  cast/<id>.png          38x38 Facesets used as dialogue portraits (jah, davvy, lira, pix)
  sprites/<id>-walk.png  64x64 walk sheets (columns down, up, left, right; 4 rows)
  sprites/<id>-idle.png  64x16 idle frames (same column order)
  scenes/<place>.png     160x90 room backdrops (one per place), drawn scaled in the scene overlay

Usage: python studio/scripts/make-hub-scenes.py
"""
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
NA = ROOT / "studio/assets/ninja-adventure/Ninja Adventure - Asset Pack"
OUT = ROOT / "studio/hub/public"

# the band (placeholders): id -> Ninja Adventure actor folder
CAST = {
    "jah": "Character/Lion",        # anthro lion, red mane
    "davvy": "Monster/Bear",        # bear (no walk sheet needed yet)
    "lira": "Character/Woman",      # plain human
    "pix": "Character/MaskRacoon",  # raccoon
}
# walking actors on the map: id -> actor folder (needs SeparateAnim/Walk.png and Idle.png)
WALKERS = {"jah": "Character/Lion", "player": "Character/Boy"}

TS = NA / "Backgrounds/Tilesets"
FLOOR = TS / "Interior/TilesetInteriorFloor.png"
ELEM = TS / "TilesetElement.png"

# backdrops: wall crop, floor crop (both tiled), furniture (crop box in TilesetElement, x, y on the backdrop)
FLOORS = {"beige": (0, 0, 64, 64), "tan": (176, 0, 64, 64), "orange": (0, 96, 64, 64), "green": (176, 96, 64, 64)}
WALLS = {"yellow": (0, 192, 64, 48), "dark": (176, 192, 64, 48)}
SHELF, SHELF2, DRAWER, TABLE, PLANT, DESK = (128, 112, 32, 32), (48, 112, 32, 32), (96, 112, 32, 32),     (160, 112, 32, 32), (0, 112, 16, 32), (32, 160, 48, 32)
# one placeholder room per place: wall, floor, props (box, x, y), optional tint (r, g, b multipliers)
SCENES = {
    "gaming": {"wall": "dark", "floor": "green", "props": [(SHELF, 12, 14), (SHELF2, 46, 14), (TABLE, 116, 14), (PLANT, 146, 14)]},
    "hiphop": {"wall": "dark", "floor": "orange", "props": [(DRAWER, 20, 14), (DRAWER, 56, 14), (PLANT, 140, 14)]},
    "studio": {"wall": "yellow", "floor": "tan", "props": [(DESK, 56, 14), (PLANT, 136, 14)]},
    "metal": {"wall": "dark", "floor": "tan", "props": [(SHELF2, 16, 14), (TABLE, 104, 14), (TABLE, 128, 14)], "tint": (0.85, 0.8, 0.8)},
    "techno": {"wall": "dark", "floor": "orange", "props": [(PLANT, 24, 14), (PLANT, 128, 14)], "tint": (0.55, 0.5, 0.75)},
    "classical": {"wall": "yellow", "floor": "beige", "props": [(SHELF, 16, 14), (SHELF, 48, 14), (PLANT, 140, 14)]},
    "eighties": {"wall": "yellow", "floor": "orange", "props": [(DESK, 20, 14), (SHELF2, 112, 14)], "tint": (1.0, 0.78, 0.95)},
    "playground": {"wall": "yellow", "floor": "beige", "props": [(PLANT, 16, 14), (PLANT, 72, 14), (PLANT, 128, 14)]},
    "arcade": {"wall": "dark", "floor": "tan", "props": [(TABLE, 24, 14), (TABLE, 104, 14)], "tint": (0.7, 0.7, 0.85)},
}
W, H, WALL = 160, 90, 46


def tile(dst, src, box, y0, y1):
    x, y, w, h = box
    patch = src.crop((x, y, x + w, y + h))
    for ty in range(y0, y1, h):
        for tx in range(0, W, w):
            dst.alpha_composite(patch.crop((0, 0, min(w, W - tx), min(h, y1 - ty))), (tx, ty))


def main():
    for d in ("cast", "sprites", "scenes"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    for cid, folder in CAST.items():
        shutil.copy(NA / "Actor" / folder / "Faceset.png", OUT / "cast" / f"{cid}.png")
    for wid, folder in WALKERS.items():
        for anim in ("Walk", "Idle"):
            shutil.copy(NA / "Actor" / folder / "SeparateAnim" / f"{anim}.png",
                        OUT / "sprites" / f"{wid}-{anim.lower()}.png")
    floor = Image.open(FLOOR).convert("RGBA")
    elem = Image.open(ELEM).convert("RGBA")
    for name, s in SCENES.items():
        img = Image.new("RGBA", (W, H), "#2e222f")
        tile(img, floor, WALLS[s["wall"]], 0, WALL)
        tile(img, floor, FLOORS[s["floor"]], WALL, H)
        for (x, y, w, h), px, py in s["props"]:
            img.alpha_composite(elem.crop((x, y, x + w, y + h)), (px, py))
        if "tint" in s:
            r, g, b, a = img.split()
            r, g, b = (ch.point(lambda v, k=k: min(255, int(v * k))) for ch, k in zip((r, g, b), s["tint"]))
            img = Image.merge("RGBA", (r, g, b, a))
        img.save(OUT / "scenes" / f"{name}.png")
    shutil.copy(NA / "LICENSE.txt", OUT / "cast" / "NinjaAdventure-LICENSE.txt")
    print("cast:", ", ".join(CAST), "| walkers:", ", ".join(WALKERS), "| scenes:", ", ".join(SCENES))


if __name__ == "__main__":
    main()
