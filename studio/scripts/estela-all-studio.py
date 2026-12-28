"""Gathers Estela's chosen drawings for one studio run with the whole fighter. Runs locally.

Usage: python -X utf8 studio/scripts/estela-all-studio.py <cut folder from estela-all-cut.py> <out folder>
Reads layout.json, characters/estela/ikemen/{poses,picks,names}.json. picks: the try used for each sheet. Writes <out>/guides/{frames,names}.json
for studio-run.py create, and <out>/best/frame-<n>/<sheet>_<try>.png for studio-run.py send. The three black shapes of the entrance
(191) are made from her own drawings. Stops when a drawing of the count is missing.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT.parent / "jaime/research/ikemen")]
from character import Character

LF, HER = ROOT / "studio/outputs/last-fare", ROOT / "studio/characters/estela/ikemen"
BLACK = {(191, 0): (190, 0), (191, 2): (21, 0), (191, 3): (21, 1)}


def main():
    cut, out = Path(sys.argv[1]), Path(sys.argv[2])
    load = lambda p: json.loads(p.read_text("utf-8"))
    layout, poses, picks = load(LF / "estela-all-guides/layout.json"), load(HER / "poses.json"), load(HER / "picks.json")
    frames, files = {}, {}
    for name, o in layout.items():
        score = {tuple(d["sprite"]): d for d in load(cut / f"scores/{name}.json")[str(picks[name])]["drawings"]}
        for c in o["cells"]:
            k = tuple(c["sprite"])
            frames[k] = {"scale": score[k]["scale"], "axis": score[k]["axis"]}
            files[k] = (cut / f"{picks[name]}/{k[0]}-{k[1]}.png", f"{name}_{picks[name]}")
    for n, f in load(LF / "estela-15-guides/frames.json").items():  # Marco accepted try 1 of both moves
        k = tuple(f["sprite"])
        frames[k] = {"scale": f["scale"], "axis": f["axis"]}
        src = next((LF / f"estela-16-cut/one-sheet/frame-{n}").glob("*_1_.png"))
        files[k] = (src, src.stem.strip("_"))
    sprites = Character("C:/Games/Pulp-Fight/chars/cvsmature").images(set(BLACK))
    (out / "black").mkdir(parents=True, exist_ok=True)
    for k, mine in BLACK.items():
        im, (ax, ay) = sprites[k]
        scale = frames[mine]["scale"]
        a = np.array(Image.open(files[mine][0]).convert("RGBA"))
        a[..., :3] = 0
        ys, xs = np.nonzero(a[..., 3] > 128)
        # her middle and her feet where the old shape has them
        frames[k] = {"scale": scale, "axis": [round(float((xs.min() + xs.max()) / 2 - (im.width / 2 - ax) * scale), 1), round(float(ys.max() - (im.height - ay) * scale), 1)]}
        p = out / f"black/{k[0]}-{k[1]}.png"
        Image.fromarray(a, "RGBA").save(p)
        files[k] = (p, f"black_{mine[0]}-{mine[1]}")
    want = {tuple(map(int, x["sprite"].split("-"))) for x in poses["draw"]}
    if want != set(frames):
        sys.exit(f"not the same as the count: missing {sorted(want - set(frames))}, extra {sorted(set(frames) - want)}")
    same = {}
    for a, b in poses["same"].items():
        same.setdefault(tuple(map(int, b.split("-"))), []).append(list(map(int, a.split("-"))))
    (out / "guides").mkdir(exist_ok=True)
    result = {}
    for n, k in enumerate(sorted(frames), 1):
        result[str(n)] = {"sprite": list(k), **frames[k], **({"same": same[k]} if k in same else {})}
        to = out / f"best/frame-{n}"
        to.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(files[k][0], to / f"{files[k][1]}.png")
    (out / "guides/frames.json").write_text(json.dumps(result) + "\n", "utf-8")
    shutil.copyfile(HER / "names.json", out / "guides/names.json")
    print(len(result), "drawings,", sum(len(v) for v in same.values()), "copies")


if __name__ == "__main__":
    main()
