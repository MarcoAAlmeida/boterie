"""Gathers the drawings of Ryo that Marco accepted, with transparent edges, for ryo-build.py. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ryo-gather.py <marks.json>       marks.json: from "studio-run.py marks ryo-full"
Cuts the accepted tries again from their sheets and stops if one differs from the picture Marco saw. Writes outputs/last-fare/ryo-build/{best/<sprite>.png, frames.json}
and characters/ryo/ikemen/picks.json (which try of each drawing).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
LF, HIS = ROOT / "studio/outputs/last-fare", ROOT / "studio/characters/ryo/ikemen"
OUT = LF / "ryo-build"
load = lambda p: json.loads(Path(p).read_text("utf-8"))
flat = lambda im: np.array(Image.alpha_composite(Image.new("RGBA", im.size, (200, 200, 200, 255)), im).convert("RGB")).astype(int)


def main():
    marks = {int(m["item"].split("/")[1]): m for m in load(sys.argv[1])}
    plan = load(HIS / "full-run.json")
    draw = plan["draw"]
    if set(marks) != set(range(1, len(draw) + 1)) or any(m["verdict"] != "accept" or not m["pick"] for m in marks.values()):
        sys.exit("not every drawing is accepted")
    picks = {}
    for n, m in marks.items():
        folder, name = re.fullmatch(r"tries/\d+/(\w+)-(\w+\.png)", m["pick"]).groups()
        picks[n] = folder, name, int(name.rsplit("_", 2)[1])
    work = Path(tempfile.mkdtemp(dir=LF, prefix="ryo-gather-"))
    rgba = work / "rgba"
    rgba.mkdir()
    os.environ["STUDIO_RGBA"] = str(rgba)
    cut = import_module("ryo-all-cut")
    number = {tuple(map(int, k.split("-"))): i for i, k in enumerate(draw, 1)}
    jobs, home = [], {}
    for folder in sorted({p[0] for p in picks.values()}):
        r = folder[5:] if folder != "words" else ""
        layout = load(LF / (f"ryo-guides/all/layout-redo{r}.json" if r else "ryo-guides/all/layout.json"))
        for name, o in layout.items():
            here = {number[tuple(c["sprite"])] for c in o["cells"] if not c.get("filler")}
            mine = [n for n in here if picks[n][0] == folder]
            for t in {picks[n][2] for n in mine}:
                f = next(f for f in LF.glob(f"ryo-{f'redo{r}' if r else 'all'}-*/words/{name}/*.png") if int(f.stem.strip("_").split("_")[-1]) == t)
                jobs.append((name, o, f, t, number, work / folder))
                home |= {n: f"{f.parent.parent.parent.name}_{name}_{draw[n - 1]}_{t}.png" for n in mine if picks[n][2] == t}
    with ProcessPoolExecutor(6) as pool:
        list(pool.map(cut.sheet, jobs))
    frames = load(LF / "ryo-guides/ryo-all/frames.json")
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "best").mkdir(parents=True)
    done, worst = {}, 0
    for n, k in enumerate(draw, 1):
        im = Image.open(rgba / home[n])
        seen = np.array(Image.open(LF / f"ryo-all-cut/{picks[n][0]}/frame-{n}/{picks[n][1]}").convert("RGB")).astype(int)
        worst = max(worst, np.abs(flat(im) - seen).max())
        shutil.copyfile(rgba / home[n], OUT / f"best/{k}.png")
        done[k] = {"scale": frames[str(n)]["scale"], "axis": frames[str(n)]["axis"]}
    # the stance, the Hadouken and the throw, accepted the day before
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "studio/scripts/ryo-cut.py"), "ryo-9-words", "words"], check=True, stdout=subprocess.DEVNULL)
    first = {"-".join(map(str, f["sprite"])): (n, f) for n, f in load(LF / "ryo-guides/ryo-9-words/frames.json").items()}
    for k, t in load(HIS / "picks-moves.json")["picks"].items():
        n, f = first[k]
        im = next(rgba.glob(f"ryo-9-words-*_{k}_{t}.png"))
        worst = max(worst, np.abs(flat(Image.open(im)) - np.array(Image.open(LF / f"ryo-9-words-cut/words/frame-{n}/words_{t:05}_.png").convert("RGB")).astype(int)).max())
        shutil.copyfile(im, OUT / f"best/{k}.png")
        done[k] = {"scale": f["scale"], "axis": f["axis"]}
    if worst > 2:
        sys.exit(f"a drawing is not the one Marco saw: {worst}")
    want = set(draw) | set(plan["approved"])
    if set(done) != want:
        sys.exit(f"missing {sorted(want - set(done))}")
    (OUT / "frames.json").write_text(json.dumps(done) + "\n", "utf-8")
    (HIS / "picks.json").write_text(json.dumps({"run": "ryo-full", "picks": {draw[n - 1]: "/".join(picks[n][:2]) for n in sorted(picks)}}, indent=1) + "\n", "utf-8")
    shutil.rmtree(work)
    print(len(done), "drawings, largest difference from what Marco saw:", worst)


if __name__ == "__main__":
    main()
