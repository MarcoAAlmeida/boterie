"""Óscar's side kicks, one figure each, put together from the drawings that came out well. Runs locally; nothing is drawn by the model here.
low:  the figure of "Low side kick, from King's number 2", version 2, without its close-up (which showed the other foot).
high: the figure of "High side kick, from King's number 5", version 2. Its kicking foot pointed up and its standing foot was flat; in King's drawing the
      heel is above the toes, and he stands on the ball of the foot. So the kicking foot is mirrored across the leg, and the standing foot comes from the low kick."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import made
RUN = Path(__file__).resolve().parents[2] / "studio/outputs/pulp-fight/oscar-sheet-1/home1"
low, high = (Image.open(RUN / k / "2.png").convert("RGB") for k in ("kicke", "kickf")); E = 4 / 3              # E: the points below were read on a picture of 1344x768
grey = tuple(int(v) for v in np.median(np.asarray(high.crop((950, 400, 1000, 900))).reshape(-1, 3), axis=0))

def area(points, size):
    m = Image.new("L", size); ImageDraw.Draw(m).polygon([(x * E, y * E) for x, y in points], fill=255); return m

def figure(im):
    """What is not grey background, with a soft edge."""
    a = np.asarray(im).astype(int); d = np.abs(a - np.median(a[:40, :40].reshape(-1, 3), axis=0)).max(2)
    return Image.fromarray((np.clip((d - 9) / 14, 0, 1) * 255).astype("uint8"))

# the kicking foot: lift it off, clear its place, and put it back mirrored across the line of the leg
foot = area([(570, 0), (680, 0), (680, 112), (628, 117), (618, 110), (590, 76), (570, 80)], high.size); cut = ImageChops.multiply(figure(high), foot)
(cx, cy), ang = (606 * E, 95 * E), np.deg2rad(-37); c, s = np.cos(2 * ang), np.sin(2 * ang)
M = (c, s, cx - c * cx - s * cy, s, -c, cy - s * cx + c * cy)
work = high.copy(); work.paste(grey, (0, 0), foot)
work.paste(high.transform(high.size, Image.Transform.AFFINE, M, Image.Resampling.BICUBIC), (0, 0), cut.transform(high.size, Image.Transform.AFFINE, M, Image.Resampling.BICUBIC))
ImageDraw.Draw(work).line([(792, 112), (801, 128), (806, 146)], fill=(176, 98, 44), width=9)                                                       # skin under the seam of the ankle
leg = ImageChops.multiply(figure(high), area([(540, 78), (590, 74), (628, 140), (590, 165), (540, 165)], high.size)); work.paste(high, (0, 0), leg)   # the turn-up stays in front
# the standing foot: from the low kick, mirrored
stand = area([(195, 690), (320, 690), (320, 768), (195, 768)], high.size); work.paste(grey, (0, 0), stand)
box = tuple(round(v * E) for v in (322, 668, 452, 760)); shoe = low.crop(box).transpose(Image.Transpose.FLIP_LEFT_RIGHT); mask = figure(low).crop(box).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
t, k = np.asarray(shoe).astype(int), np.array(mask); k[:24][t[:24, :, 2] > t[:24, :, 0] + 6] = 0; mask = Image.fromarray(k)                 # without the edge of the other trousers
at = (round(206 * E), round(676 * E) - 10); work.paste(shoe, at, mask)
hem = area([(246, 640), (336, 640), (334.5, 660), (333, 686), (290, 688.5), (249, 685.5), (248.5, 664)], high.size).filter(ImageFilter.GaussianBlur(.8)); work.paste(high, (0, 0), hem)
# the tie lies flat on the chest, which is turned away: nothing of it shows
tie = Image.new("L", high.size); ImageDraw.Draw(tie).polygon([(379, 232), (442, 232), (442, 275), (412, 275), (387, 264), (382, 250)], fill=255); work.paste(grey, (0, 0), tie.filter(ImageFilter.GaussianBlur(1)))
seam = Image.new("L", high.size); ImageDraw.Draw(seam).line([(792, 105), (804, 122), (817, 141)], fill=255, width=7); work.paste(work.filter(ImageFilter.MedianFilter(13)), (0, 0), seam.filter(ImageFilter.GaussianBlur(1)))
a, b = low.crop((100, 0, 945, 1024)), work.crop((190, 0, 940, 1024)); gap = (1792 - a.width - b.width) // 3
row = Image.new("RGB", (1792, 1024), grey); row.paste(a, (gap, 0), figure(a)); row.paste(b, (gap * 2 + a.width, 0), figure(b))
# the soft edge lets the grey through in the palest cloth: inside the figures, put the paint back whole
for im, x in ((a, gap), (b, gap * 2 + a.width)):
    inside = figure(im).point(lambda v: 255 if v > 0 else 0).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)); row.paste(im, (x, 0), inside.filter(ImageFilter.GaussianBlur(.8)))
out = RUN / "kicks/1.png"; out.parent.mkdir(parents=True, exist_ok=True); row.save(out)
made.note(out, refs=[RUN / "kicke/2.png", RUN / "kickf/2.png"], meta={"What": "two side kicks put side by side; the feet of the high one corrected by mirroring and trimming, nothing drawn again"}); print("kicks", row.size)
