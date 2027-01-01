"""Óscar's row of details, trimmed from the drawing that Marco called "much better" (row3p): waistcoat, jacket over the shoulder, shoe. Nothing is drawn again. Runs locally.
Marco, 2027-01-01: "give up on hat, for now" and "can't you just trim off existing details, which were good". Writes row3t/2.png in the session's folder."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import made
ROOT = Path(__file__).resolve().parents[2]; HIM = ROOT / "studio/characters/oscar"; H, TOP = 900, 62
first = HIM / "refs/sheet-row-3-first.png"
a = Image.open(first).convert("RGB")
grey = tuple(int(v) for v in np.median(np.asarray(a.crop((1340, 700, 1380, 1000))).reshape(-1, 3), axis=0))
# the arm in the pocket had a jacket sleeve below the elbow: the same paint, without its blue, so that it is the shirt's sleeve
S = [(1036, 322), (1046, 348), (1055, 374), (1067, 406), (1078, 424), (1095, 447), (1119, 480), (1132, 496), (1146, 488), (1152, 495), (1194, 453), (1197, 438), (1183, 414), (1166, 388), (1150, 362), (1141, 346), (1134, 328), (1090, 316)]
m = Image.new("L", (a.width * 4, a.height * 4)); ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in S], fill=255); m = m.resize(a.size, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(1))
p = np.asarray(a).astype(float); light = p @ np.array([.45, .4, .15]); light = np.clip(light * 1.08 + 12, 0, 250)[..., None] * np.array([1.01, 1.0, .965])
skin = np.clip((p[..., 0] - p[..., 2] - 45) / 30, 0, 1)[..., None]; w = np.asarray(m)[..., None] / 255 * (1 - skin)                     # the hand keeps its colour
b = Image.fromarray(np.clip(p * (1 - w) + light * w, 0, 255).round().astype("uint8"))
spot = Image.new("L", b.size); ImageDraw.Draw(spot).ellipse((1097, 437, 1135, 482), fill=255)     # its two buttons: covered with the cloth beside them
b.paste(b.transform(b.size, Image.Transform.AFFINE, (1, 0, 22, 0, 1, -20)), (0, 0), ImageChops.multiply(spot.filter(ImageFilter.GaussianBlur(3)), m))
parts = [a.crop((0, 124, 465, 124 + H)), b.crop((920, 44, 1335, 44 + H)), a.crop((1377, 40, 1792, 40 + H))]   # each starts below the throat or the chin
gap = (1792 - sum(p.width for p in parts)) // 4; W = Image.new("RGB", (1792, 1024), grey); x = gap
for p in parts: W.paste(p, (x, TOP)); x += p.width + gap
out = ROOT / "studio/outputs/pulp-fight/oscar-sheet-1/home1/row3t/2.png"; out.parent.mkdir(parents=True, exist_ok=True); W.save(out)
made.note(out, refs=[first], meta={"What": "three details trimmed from row 3 and put side by side; nothing drawn again"}); print(out.name, W.size, grey)
