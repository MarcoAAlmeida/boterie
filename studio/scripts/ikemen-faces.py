"""Repairs blank faces on Dalva's picked fighter drawings without touching her pose (runs locally).

  python -X utf8 studio/scripts/ikemen-faces.py make <frame> ...   cuts those heads out, enlarges them, four to a
        sheet, in studio/outputs/last-fare/ikemen-faces/, and writes studio/batches/last-fare-ikemen-faces-1.json
  python -X utf8 studio/scripts/ikemen-faces.py clean <frame> ...  the same, but starting from the faces that
        ikemen-transplant.py put in: ikemen-faces-2/ and last-fare-ikemen-faces-2.json. This is the one that
        works: asked to finish an empty face, the model adds lips and little else, or turns her to the front.
Upside-down heads are turned upright on the sheet. heads.json says where every head came from.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "studio/outputs/last-fare"
OUT = LF / "ikemen-faces"
NINA = ROOT / "studio/characters/nina/ikemen"
HEAD = 116  # px of the 512 px cell


def head_of(frame):
    """Middle of the head in the 512 px cell, from King's gold hair and skin."""
    k = Image.open(LF / f"ikemen-king/{frame}.png").convert("RGBA")
    a = np.array(k).astype(int)
    r, g, b, v = a[..., 0], a[..., 1], a[..., 2], a[..., 3] > 0
    ys, xs = np.nonzero(v & (r > 200) & (g > 150) & (g < 235) & (b < 190) & (r - b > 50))
    return (512 - round(k.width * 3.7)) // 2 + np.median(xs) * 3.7, (512 - round(k.height * 3.7)) // 2 + np.median(ys) * 3.7


def picked(frame):
    """The picked drawing of a frame: file, cell number, and whether the sheet is turned."""
    picks = dict(re.findall(r"^(\S+): (\d)", (NINA / "picks.txt").read_text(encoding="utf-8"), re.M))
    for set_no in (1, 2):
        f = LF / f"ikemen-set{'' if set_no == 1 else '-2'}/sheets.json"
        for s in json.loads(f.read_text()) if f.exists() else []:
            if frame in s["new"] and s["sheet"] in picks:
                files = sorted((LF / f"last-fare-ikemen-set-{set_no}/half" / s["sheet"]).glob("*_.png"))
                return files[int(picks[s["sheet"]]) - 1], s["cells"].index(frame), s["turned"]
    raise SystemExit(f"{frame} has no pick")


def cell(frame):
    path, i, turned = picked(frame)
    im = Image.open(path).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    c = im.crop((i % 2 * 512, i // 2 * 512, i % 2 * 512 + 512, i // 2 * 512 + 512))
    return c.rotate(180) if turned else c


TEXT = ("Four close-ups of the same woman, dalvanina, from a comic. Her face is unfinished. Finish only the face in each picture: draw her nose, "
        "closed red lips and chin with thin dark lines, in the direction her head already points. The visor's shadow hides her eyes. Keep "
        "the cap, hair, jacket, gloves, outlines, colours and position of everything exactly as they are. Plain light grey background.")


CLEAN = ("Four close-ups of the same woman, dalvanina, from a comic. Redraw each picture with clean lines, keeping her head, cap, hair, arms, size, "
         "position and the direction she looks exactly as they are. Her face is a rough sketch: draw it properly in the same place, with "
         "a clear dark eyebrow and eye in the shadow of the visor, a strong nose with a shadow beside it, full red lips and a firm jaw, a fierce, "
         "focused look. Bold black lines and a few flat tones, 1950s pulp comic. Plain light grey background.")


def main():
    global OUT
    clean, frames = sys.argv[1] == "clean", sys.argv[2:]
    if clean:
        OUT = LF / "ikemen-faces-2"
    OUT.mkdir(parents=True, exist_ok=True)
    concepts, heads = {}, {}
    for n in range(0, len(frames), 4):
        four = (frames[n:n + 4] * 4)[:4]
        sheet = Image.new("RGB", (1024, 1024), (200, 200, 200))
        for i, f in enumerate(four):
            x, y = head_of(f)
            box = [int(x - HEAD / 2), int(y - HEAD / 2)]
            h = cell(f).crop((*box, box[0] + HEAD, box[1] + HEAD)).resize((504, 504), Image.LANCZOS)
            if clean:
                h = Image.open(LF / f"ikemen-transplant/{f}.png").resize((504, 504), Image.LANCZOS)
            sheet.paste(h, (i % 2 * 512 + 4, i // 2 * 512 + 4))
            heads.setdefault(f, {"sheet": f"{n // 4 + 1:02}", "cell": i, "box": box})
        name = f"{n // 4 + 1:02}"
        sheet.save(OUT / f"{name}.png")
        concepts[name] = {"reference": f"studio/outputs/last-fare/{OUT.name}/{name}.png", "text": CLEAN if clean else TEXT}
    (OUT / "heads.json").write_text(json.dumps(heads, indent=1), encoding="utf-8")
    batch = json.loads((ROOT / "studio/batches/last-fare-ikemen-set-1.json").read_text(encoding="utf-8"))
    no = 2 if clean else 1
    batch.update(name=f"last-fare/last-fare-ikemen-faces-{no}", note="Blank faces on picked drawings, finished on enlarged heads.", concepts=concepts)
    (ROOT / f"studio/batches/last-fare-ikemen-faces-{no}.json").write_text(json.dumps(batch, indent=1) + "\n", encoding="utf-8")
    print(len(heads), "heads on", len(concepts), "sheets")


if __name__ == "__main__":
    main()
