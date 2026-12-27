"""Reads name, portrait and moving stance of every character in an IKEMEN GO folder. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ikemen-roster.py <game folder> <out folder>
Writes <n>-face.webp, <n>-stance.webp and roster.json: folder, name, author, number of drawings, size on disk,
and whether data/select.def lists the character. Needs the sibling jaime clone (research/ikemen/character.py).
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True  # some old pictures end a few bytes early, and the game shows them
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "jaime/research/ikemen"))
from character import Character, text  # noqa: E402


def one(job):
    n, folder, definition, listed, out = job
    row = {"n": n, "folder": folder.name, "listed": listed}
    try:
        c = Character(folder)
        if definition and (folder / definition).is_file():
            c.definition = folder / definition
            c.source = text(c.definition)
        row.update(name=c.value("displayname") or c.value("name"), author=c.value("author"), definition=c.definition.name)
        row["drawings"] = len({s for s in c.drawings() if s[0] < 6000})
        row["mb"] = round(sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) / 2**20)
        frames = [f for f in c.actions.get(0, []) if f["sprite"][0] >= 0][:40]
        pics = c.images({(9000, 0), (9000, 1), (0, 0)} | {f["sprite"] for f in frames})
        face = pics.get((9000, 1)) or pics.get((9000, 0))
        if face:
            face[0].save(out / f"{n}-face.webp", lossless=True)
            row["face"] = face[0].size
        frames = [f for f in frames if f["sprite"] in pics] or ([{"sprite": (0, 0), "offset": (0, 0), "ticks": 60}] if (0, 0) in pics else [])
        if frames:
            at = [(f["offset"][0] - pics[f["sprite"]][1][0], f["offset"][1] - pics[f["sprite"]][1][1], *pics[f["sprite"]][0].size) for f in frames]
            x0, y0 = min(a[0] for a in at), min(a[1] for a in at)
            size = max(a[0] + a[2] for a in at) - x0, max(a[1] + a[3] for a in at) - y0
            k = min(1, 700 / max(size))
            film = []
            for f, a in zip(frames, at):
                p = Image.new("RGBA", size)
                p.paste(pics[f["sprite"]][0], (a[0] - x0, a[1] - y0))
                film.append(p if k == 1 else p.resize((round(size[0] * k), round(size[1] * k)), Image.LANCZOS))
            film[0].save(out / f"{n}-stance.webp", save_all=True, append_images=film[1:], loop=0, lossless=True, method=0,
                         duration=[max(1, f["ticks"] if f["ticks"] > 0 else 60) * 1000 // 60 for f in frames])
            row["stance"] = film[0].size
    except Exception as e:  # a broken character is listed with its error, the rest go on
        row["error"] = f"{type(e).__name__}: {e}"[:200]
    return row


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    game, out = map(Path, sys.argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    listed = {}
    for line in text(game / "data/select.def").split("[ExtraStages]")[0].splitlines():
        entry = line.split(";")[0].split(",")[0].replace("slot = {", "").strip().replace("\\", "/")
        folder, _, definition = entry.partition("/")
        if folder:
            listed.setdefault(folder.lower(), definition)
    folders = sorted((f for f in (game / "chars").iterdir() if f.is_dir()), key=lambda f: f.name.lower())
    jobs = [(n, f, listed.get(f.name.lower(), ""), f.name.lower() in listed, out) for n, f in enumerate(folders)]
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(one, jobs))
    (out / "roster.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(rows), "folders,", sum("error" in r for r in rows), "not readable")
    for r in rows:
        print(r["n"], r["folder"], "|", r.get("name", ""), "|", r.get("drawings", ""), "|", "" if r["listed"] else "not on the selection screen", r.get("error", ""),
              "" if "stance" in r else "NO STANCE")


if __name__ == "__main__":
    main()
