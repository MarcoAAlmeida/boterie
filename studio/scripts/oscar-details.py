"""Óscar's row of details, trimmed from the drawing that Marco called "much better" (row3p): waistcoat, jacket over the shoulder, shoe. Nothing is drawn again. Runs locally.
Marco, 2027-01-01: "give up on hat, for now" and "can't you just trim off existing details, which were good". Writes row3t/1.png in the session's folder."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import made
ROOT = Path(__file__).resolve().parents[2]; HIM = ROOT / "studio/characters/oscar"; H, TOP = 900, 62
first, fixed = HIM / "refs/sheet-row-3-first.png", HIM / "refs/sheet-row-3.png"                  # the second one differs here only by the white sleeve, from oscar-refs.py
a, b = Image.open(first).convert("RGB"), Image.open(fixed).convert("RGB")
grey = tuple(int(v) for v in np.median(np.asarray(a.crop((1340, 700, 1380, 1000))).reshape(-1, 3), axis=0))
spot = Image.new("L", b.size); ImageDraw.Draw(spot).ellipse((1097, 437, 1135, 482), fill=255)     # two jacket buttons left on the shirt sleeve: covered with the cloth beside them
b.paste(b.transform(b.size, Image.Transform.AFFINE, (1, 0, -26, 0, 1, -34)), (0, 0), spot.filter(ImageFilter.GaussianBlur(3)))
cuff = Image.new("L", b.size); ImageDraw.Draw(cuff).polygon([(1140, 400), (1172, 396), (1190, 440), (1158, 462)], fill=255)   # blue specks left on the cuff
calm = b.filter(ImageFilter.MedianFilter(15)).convert("L"); calm = Image.merge("RGB", [calm.point(lambda v, k=k: min(255, round(v * k))) for k in (1.01, 1.0, .97)])
b.paste(calm, (0, 0), cuff.filter(ImageFilter.GaussianBlur(3)))
parts = [a.crop((0, 124, 465, 124 + H)), b.crop((920, 44, 1335, 44 + H)), a.crop((1377, 40, 1792, 40 + H))]   # each starts below the throat or the chin
gap = (1792 - sum(p.width for p in parts)) // 4; W = Image.new("RGB", (1792, 1024), grey); x = gap
for p in parts: W.paste(p, (x, TOP)); x += p.width + gap
out = ROOT / "studio/outputs/pulp-fight/oscar-sheet-1/home1/row3t/1.png"; out.parent.mkdir(parents=True, exist_ok=True); W.save(out)
made.note(out, refs=[first, fixed], meta={"What": "three details trimmed from row 3 and put side by side; nothing drawn again"}); print(out.name, W.size, grey)
