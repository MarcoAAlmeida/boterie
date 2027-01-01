"""Joins what Marco accepted into Óscar's character sheet: views, faces, details and kicks on one even grey. Runs locally; nothing is drawn again.
Writes sheet/<n>.png in the session's folder: oscar-join.py [n]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import made
ROOT = Path(__file__).resolve().parents[2]; RUN = ROOT / "studio/outputs/pulp-fight/oscar-sheet-1/home1"; GREY = np.array([212, 212, 212]); WIDE = 3584
used = {}

def background(near):
    """The grey that is joined to a wide open area of grey, so never a pale spot inside the clothes."""
    got = np.asarray(Image.fromarray((near * 255).astype("uint8")).filter(ImageFilter.MinFilter(25))) > 0
    for _ in range(200):
        before = got.sum()
        for turn in (0, 1):
            n, g = (near, got) if not turn else (near.T, got.T); stop = ~n; run = np.cumsum(stop.ravel()).reshape(n.shape) + np.arange(n.shape[0])[:, None]      # every unbroken run of grey in a line has its own number
            hit = np.zeros(run.max() + 1, bool); hit[run[g]] = True; g = hit[run] & n; got = g if not turn else g.T
        if got.sum() == before: break
    return got

def piece(name, box, scale=1.0, clear=()):
    """A part of an accepted picture; its background becomes the sheet's grey, without touching the pale cloth inside the figure. clear: places to wipe first."""
    f = RUN / name; used.setdefault(f); im = Image.open(f).convert("RGB"); a = np.asarray(im).astype(float)
    back = np.median(np.concatenate([a[:24].reshape(-1, 3)]), axis=0)
    for poly in clear: m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(poly, fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(1)))[..., None] / 255; a = a * (1 - m) + back * m
    a = a[box[1]:box[3], box[0]:box[2]]
    near = np.abs(a - back).max(2) < 13; keep = background(near)
    w = np.asarray(Image.fromarray((keep * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8))).astype(float)[..., None] / 255; out = Image.fromarray(np.clip(a * (1 - w) + GREY * w, 0, 255).round().astype("uint8"))
    return out.resize((round(out.width * scale), round(out.height * scale)), Image.Resampling.LANCZOS)

def row(parts, height, foot=False):
    """Parts side by side with equal spaces; foot: all stand on the same line."""
    im = Image.new("RGB", (WIDE, height), tuple(int(v) for v in GREY)); gap = (WIDE - sum(p.width for p in parts)) / (len(parts) + 1); assert gap > 10, gap; x = gap
    for p in parts: im.paste(p, (round(x), height - p.height if foot else (height - p.height) // 2)); x += p.width + gap
    return im

views = [piece("row1s/1.png", (0, 0, 592, 886), 1.1), piece("row1s/1.png", (592, 0, 1005, 1000), 1, [[(590, 900), (625, 900), (625, 1000), (590, 1000)]]), *(piece("row1s/1.png", b) for b in ((1035, 0, 1250, 1000), (1345, 0, 1652, 1000))), piece("row2d/2.png", (1357, 0, 1792, 1024), 1, [[(1618, 200), (1660, 200), (1660, 250), (1618, 250)]])]
faces = [piece("row2d/2.png", b, 1.12) for b in ((0, 0, 465, 872), (473, 0, 917, 872), (923, 0, 1350, 872))]
details = [piece("row3t/1.png", b) for b in ((124, 62, 589, 962), (713, 62, 1128, 962), (1252, 62, 1667, 962))]
kicks = [piece("kickb/1.png", (30, 0, 1010, 1024)), piece("kicks/1.png", (60, 0, 915, 1024)), piece("kickf/2.png", (190, 0, 940, 1024), 1, [[(379, 232), (442, 232), (442, 275), (412, 275), (387, 264), (382, 250)]]), piece("kickc/1.png", (150, 0, 890, 1024))]
rows = [row(views, 1060, True), row(faces + details, 1060), row(kicks, 1060, True)]
sheet = Image.new("RGB", (WIDE, sum(r.height for r in rows) + 60), tuple(int(v) for v in GREY)); y = 30
for r in rows: sheet.paste(r, (0, y)); y += r.height
n = sys.argv[1] if len(sys.argv) > 1 else "1"; out = RUN / f"sheet/{n}.png"; out.parent.mkdir(parents=True, exist_ok=True); sheet.save(out)
made.note(out, parts=list(used), meta={"What": "the accepted pictures joined into one sheet; nothing drawn again"}); print(out.name, sheet.size)
