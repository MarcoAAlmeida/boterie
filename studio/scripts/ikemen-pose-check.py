"""Compares each picture of an IKEMEN pose batch with the guide it was made from. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-pose-check.py <batch.json> <out.html>
Overlap is the area shared by the two silhouettes over their joint area, best match within a small shift:
100% is King's exact outline. Dalva's jacket, hair and cap are bulkier than King's, so 100% isn't the goal.
Pictures made from a turned guide are turned back first. Writes a page to pick from, and overlap.csv.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
N = 256


def outline(im):
    a = np.asarray(im.convert("RGB").resize((N, N), Image.BOX)).astype(int)
    edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    return np.abs(a - np.median(edge, axis=0)).max(axis=2) > 32


def overlap(a, b):
    best = 0
    for dy in range(-12, 13, 3):
        for dx in range(-12, 13, 3):
            c = np.roll(b, (dy, dx), (0, 1))
            best = max(best, (a & c).sum() / max(1, (a | c).sum()))
    return best


def main():
    batch = json.loads(Path(sys.argv[1]).read_text())
    page = Path(sys.argv[2]).resolve()
    src = ROOT / "studio/outputs" / batch["name"]
    up = src / "upright"
    up.mkdir(exist_ok=True)
    rows = []
    html = ['<!doctype html><meta charset="utf-8"><title>Dalva: hard poses</title><style>body{background:#1e1e24;color:#eee;font:15px '
            "sans-serif;margin:24px}.r{display:flex;gap:10px;flex-wrap:wrap;margin:6px 0 26px}figure{margin:0;font-size:13px;color:#bbb;"
            "text-align:center}img{height:300px}</style><h1>Dalva in King's hardest poses</h1><p>First picture in each row: King. "
            "The percentage is how much of the outline matches his. Pick by code, such as 3.2.</p>"]
    for r, (name, c) in enumerate(batch["concepts"].items(), 1):
        guide = Image.open(ROOT / c["reference"])
        turned = name.endswith("-turned")
        shown = Path(c["reference"].replace("-turned", "-king").replace("-grey", "-king"))
        base = Image.open(ROOT / shown)
        rel = lambda p: Path(p).resolve().relative_to(page.parent).as_posix()
        html.append(f"<h3>{r}. {name}</h3><div class=r><figure><img src='{rel(ROOT / shown)}'><br>King</figure>")
        k = 0
        for m in batch["models"]:
            for f in sorted((src / m / name).glob("*.png")):
                k += 1
                im = Image.open(f).convert("RGB")
                if turned:
                    im = im.rotate(180)
                out = up / f"{r:02}-{k}-{name}-{m}.png"
                im.save(out)
                v = overlap(outline(base), outline(im))
                rows.append([f"{r}.{k}", name, m, f"{v:.2f}"])
                html.append(f"<figure><img src='{rel(out)}'><br><b>{r}.{k}</b> {m.split('-')[-1]} {v:.0%}</figure>")
        html.append("</div>")
        guide.close()
    page.write_text("\n".join(html), encoding="utf-8")
    with (src / "overlap.csv").open("w", newline="") as fh:
        csv.writer(fh).writerows([["code", "pose", "lora", "overlap"], *rows])
    for x in rows:
        print(*x)


if __name__ == "__main__":
    main()
