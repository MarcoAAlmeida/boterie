"""Generates the stage-1 hub map as a Tiled map (runs locally).

Writes studio/hub/public/maps/hub.tmj (Tiled JSON, opens in Tiled 1.12) plus the images it uses
in studio/hub/public/maps/tiles/: the Ninja Adventure floor tileset and cropped buildings and
trees (all CC0, pixel-boy). After this first draft, edit the map in Tiled directly; re-running
this script overwrites it.

Layers:
  ground     tile layer: grass, dirt paths (9-patch autotile), plaza
  objects    tile objects: houses and trees (property solid=true)
  doors      rectangles in front of each door: name, label, place (the scene to open:
             studio/hub/src/ink/<place>.ink); also "npc" points (characters standing on the map)
  spawn      one point object

Usage: python studio/scripts/make-hub-map.py
"""
import json
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
NA = ROOT / "studio/assets/ninja-adventure/Ninja Adventure - Asset Pack"
OUT = ROOT / "studio/hub/public/maps"
TILES = OUT / "tiles"
T = 16
W, H = 46, 30  # map size in tiles
ROAD_Y, SOUTH_Y = 13, 25  # first rows of the east-west road and the south road (2 rows each)

# TilesetFloor.png ids (0-based, 22 columns): plain grass + grass variants, dirt 9-patch
GRASS, GRASS_VAR = 264, [244, 245, 266, 267, 264, 264, 264, 264, 264, 264]
DIRT = {"tl": 154, "t": 155, "tr": 156, "l": 176, "c": 177, "r": 178, "bl": 198, "b": 199, "br": 200}

# crops (x, y, w, h) in source sheets
BUILDINGS = {
    "house-orange": ("Backgrounds/Tilesets/TilesetHouse.png", (0, 0, 64, 48)),
    "house-red": ("Backgrounds/Tilesets/TilesetHouse.png", (192, 0, 64, 48)),
    "shop-teal": ("Backgrounds/Tilesets/TilesetHouse.png", (256, 0, 48, 48)),
    "shop-green": ("Backgrounds/Tilesets/TilesetHouse.png", (304, 0, 64, 48)),
    "house-round": ("Backgrounds/Tilesets/TilesetHouse.png", (368, 0, 48, 48)),
    "house-beige": ("Backgrounds/Tilesets/TilesetHouse.png", (64, 0, 64, 48)),
    "house-wood": ("Backgrounds/Tilesets/TilesetHouse.png", (416, 0, 48, 48)),
    "hut-straw": ("Backgrounds/Tilesets/TilesetHouse.png", (48, 112, 48, 48)),
    "igloo": ("Backgrounds/Tilesets/TilesetHouse.png", (0, 176, 48, 48)),
    "tree-pine": ("Backgrounds/Tilesets/TilesetNature.png", (0, 0, 32, 32)),
    "tree-round": ("Backgrounds/Tilesets/TilesetNature.png", (96, 0, 32, 32)),
}

# places: building, tile position (top-left), door id, label, place (scene id)
# (labels are English fallbacks; the hub shows translated names from src/i18n/<lang>.json)
PLACES = [
    ("booth", (25, 8), "booth", "Info booth", "booth"),
    # north row (doors face the east-west road)
    ("house-red", (4, 4), "hiphop", "The Hip-Hop Stand", "hiphop"),
    ("house-wood", (12, 4), "metal", "The Metal Garage", "metal"),
    ("shop-teal", (21, 4), "gaming", "The Gaming Shed", "gaming"),
    ("shop-green", (30, 4), "eighties", "The 80s Stand", "eighties"),
    ("hut-straw", (38, 4), "techno", "The Techno Cave", "techno"),
    # south row (doors face the south road)
    ("house-beige", (4, 21), "classical", "The Classical Parlour", "classical"),
    ("house-orange", (12, 21), "studio", "jah's Studio", "studio"),
    ("igloo", (30, 21), "playground", "The Playground", "playground"),
    ("house-round", (38, 21), "arcade", "The Arcade", "arcade"),
]
# characters standing on the map: id, label, feet position (px), place (scene id)
NPCS = [("jah", "jah", (28 * T + 8, 11 * T + 14), "plaza")]
# the info booth is composed from TilesetHouse parts: a cloth counter with two banners
BOOTH = [((352, 320, 16, 32), (0, 0)), ((400, 320, 16, 32), (32, 0)), ((256, 256, 48, 32), (0, 16))]


def ground():
    dirt = [[False] * W for _ in range(H)]

    def rect(x0, y0, x1, y1):
        for y in range(y0, y1):
            for x in range(x0, x1):
                dirt[y][x] = True

    rect(16, 11, 30, 18)                 # plaza
    rect(3, ROAD_Y, W - 3, ROAD_Y + 2)   # east-west road
    rect(22, 17, 24, SOUTH_Y)            # north-south road, plaza to the south road
    rect(3, SOUTH_Y, W - 3, SOUTH_Y + 2)  # south road, in front of the south houses' doors
    for name, (bx, by), *_ in PLACES:  # a short path from each door to the roads
        if name == "booth":
            continue  # stands on the plaza
        bw, bh = BUILDINGS[name][1][2:]
        cx = bx + bw // T // 2
        door_y = by + bh // T
        rect(cx - 1, door_y, cx + 1, ROAD_Y if door_y < ROAD_Y else SOUTH_Y)
    data = []
    for y in range(H):
        for x in range(W):
            if not dirt[y][x]:
                data.append(GRASS_VAR[(x * 7 + y * 13) % len(GRASS_VAR)] + 1)
                continue

            def d(xx, yy):
                return 0 <= xx < W and 0 <= yy < H and dirt[yy][xx]
            n, s, e, w_ = d(x, y - 1), d(x, y + 1), d(x + 1, y), d(x - 1, y)
            key = ("t" if not n else "b" if not s else "") + ("l" if not w_ else "r" if not e else "")
            data.append(DIRT.get(key or "c", DIRT["c"]) + 1)
    return data, dirt


def main():
    TILES.mkdir(parents=True, exist_ok=True)
    shutil.copy(NA / "Backgrounds/Tilesets/TilesetFloor.png", TILES / "floor.png")
    shutil.copy(NA / "LICENSE.txt", TILES / "NinjaAdventure-LICENSE.txt")
    floor = Image.open(TILES / "floor.png")
    floor_cols, floor_rows = floor.width // T, floor.height // T

    obj_tiles, gid_of = [], {}
    first_obj = 1 + floor_cols * floor_rows
    for i, (name, (src, box)) in enumerate(BUILDINGS.items()):
        x, y, w, h = box
        Image.open(NA / src).convert("RGBA").crop((x, y, x + w, y + h)).save(TILES / f"{name}.png")
        obj_tiles.append({"id": i, "image": f"tiles/{name}.png", "imagewidth": w, "imageheight": h})
        gid_of[name] = first_obj + i
    house = Image.open(NA / "Backgrounds/Tilesets/TilesetHouse.png").convert("RGBA")
    booth = Image.new("RGBA", (48, 48))
    for (x, y, w, h), at in BOOTH:
        booth.alpha_composite(house.crop((x, y, x + w, y + h)), at)
    booth.save(TILES / "booth.png")
    obj_tiles.append({"id": len(obj_tiles), "image": "tiles/booth.png", "imagewidth": 48, "imageheight": 48})
    gid_of["booth"] = first_obj + len(obj_tiles) - 1
    SIZES = {**{k: v[1][2:] for k, v in BUILDINGS.items()}, "booth": (48, 48)}

    ground_data, dirt = ground()
    objects, doors, oid = [], [], 1
    for name, (bx, by), door, label, place in PLACES:
        w, h = SIZES[name]
        # Tiled tile objects are anchored bottom-left
        objects.append({"id": oid, "gid": gid_of[name], "x": bx * T, "y": by * T + h, "width": w, "height": h,
                        "name": door, "type": "building", "visible": True, "rotation": 0,
                        "properties": [{"name": "solid", "type": "bool", "value": True}]})
        oid += 1
        doors.append({"id": oid, "name": door, "type": "door", "x": bx * T + w / 2 - 16, "y": by * T + h,
                      "width": 32, "height": 16, "visible": True, "rotation": 0,
                      "properties": [{"name": "label", "type": "string", "value": label},
                                     {"name": "place", "type": "string", "value": place}]})
        oid += 1
    for nid, label, (x, y), place in NPCS:
        doors.append({"id": oid, "name": nid, "type": "npc", "point": True, "x": x, "y": y, "width": 0,
                      "height": 0, "visible": True, "rotation": 0,
                      "properties": [{"name": "label", "type": "string", "value": label},
                                     {"name": "place", "type": "string", "value": place}]})
        oid += 1
    # a ring of trees, with gaps left open only where nothing is needed
    for x in range(0, W, 2):
        for y in (0, H - 2):
            t = "tree-pine" if (x // 2) % 3 else "tree-round"
            objects.append({"id": oid, "gid": gid_of[t], "x": x * T, "y": (y + 2) * T, "width": 32, "height": 32,
                            "name": "", "type": "tree", "visible": True, "rotation": 0,
                            "properties": [{"name": "solid", "type": "bool", "value": True}]})
            oid += 1
    for y in range(2, H - 2, 2):
        for x in (0, W - 2):
            t = "tree-round" if (y // 2) % 2 else "tree-pine"
            objects.append({"id": oid, "gid": gid_of[t], "x": x * T, "y": (y + 2) * T, "width": 32, "height": 32,
                            "name": "", "type": "tree", "visible": True, "rotation": 0,
                            "properties": [{"name": "solid", "type": "bool", "value": True}]})
            oid += 1
    # filler trees on free grass: not on paths, buildings, doors or next to them
    busy = [row[:] for row in dirt]
    for name, (bx, by), *_ in PLACES:
        bw, bh = SIZES[name]
        for y in range(by - 1, by + bh // T + 2):
            for x in range(bx - 1, bx + bw // T + 1):
                if 0 <= x < W and 0 <= y < H:
                    busy[y][x] = True
    for _, _, (px, py), _ in NPCS:
        for y in range(py // T - 2, py // T + 2):
            for x in range(px // T - 2, px // T + 2):
                busy[y][x] = True
    fillers = []
    for y in range(2, H - 4, 2):
        for x in range(3, W - 4, 2):
            if (x * 31 + y * 17) % 3 == 0:
                continue
            near = [(x + dx, y + dy) for dx in (-1, 0, 1, 2) for dy in (-1, 0, 1, 2)]
            if not any(busy[yy][xx] for xx, yy in near if 0 <= xx < W and 0 <= yy < H):
                fillers.append((x, y))
    for (x, y) in fillers:
        objects.append({"id": oid, "gid": gid_of["tree-round"], "x": x * T, "y": (y + 2) * T, "width": 32,
                        "height": 32, "name": "", "type": "tree", "visible": True, "rotation": 0,
                        "properties": [{"name": "solid", "type": "bool", "value": True}]})
        oid += 1

    spawn = {"id": oid, "name": "spawn", "type": "spawn", "point": True, "x": 23 * T, "y": 16 * T,
             "width": 0, "height": 0, "visible": True, "rotation": 0}
    tmj = {
        "type": "map", "version": "1.10", "tiledversion": "1.12.2", "orientation": "orthogonal",
        "renderorder": "right-down", "infinite": False, "width": W, "height": H,
        "tilewidth": T, "tileheight": T, "nextlayerid": 5, "nextobjectid": oid + 1,
        "tilesets": [
            {"firstgid": 1, "name": "floor", "image": "tiles/floor.png", "imagewidth": floor.width,
             "imageheight": floor.height, "tilewidth": T, "tileheight": T, "columns": floor_cols,
             "tilecount": floor_cols * floor_rows, "margin": 0, "spacing": 0},
            {"firstgid": first_obj, "name": "objects", "columns": 0, "tilecount": len(obj_tiles),
             "tilewidth": 64, "tileheight": 48, "margin": 0, "spacing": 0, "grid": {"orientation": "orthogonal",
             "width": 1, "height": 1}, "tiles": obj_tiles},
        ],
        "layers": [
            {"id": 1, "name": "ground", "type": "tilelayer", "width": W, "height": H, "x": 0, "y": 0,
             "opacity": 1, "visible": True, "data": ground_data},
            {"id": 2, "name": "objects", "type": "objectgroup", "draworder": "topdown", "opacity": 1,
             "visible": True, "x": 0, "y": 0, "objects": objects},
            {"id": 3, "name": "doors", "type": "objectgroup", "draworder": "topdown", "opacity": 1,
             "visible": True, "x": 0, "y": 0, "objects": doors},
            {"id": 4, "name": "spawn", "type": "objectgroup", "draworder": "topdown", "opacity": 1,
             "visible": True, "x": 0, "y": 0, "objects": [spawn]},
        ],
    }
    (OUT / "hub.tmj").write_text(json.dumps(tmj, indent=1), encoding="utf-8", newline="\n")
    print(f"{OUT / 'hub.tmj'}: {W}x{H} tiles, {len(objects)} objects, {len(doors)} doors")


if __name__ == "__main__":
    main()
