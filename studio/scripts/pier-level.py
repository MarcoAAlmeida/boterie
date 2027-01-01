"""Reference for the pier at dusk with Óscar as tall as Dalva: he is cut out of the rejected picture, made smaller (the torso more than the legs), given the sheet's head, and his
arm is raised; her kick comes down to his palm. Rough on purpose: the model paints everything again. Runs locally. Writes studio/characters/oscar/refs/pier-level.png"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import made
ROOT = Path(__file__).resolve().parents[2]; HIM = ROOT / "studio/characters/oscar"; OLD = ROOT / "studio/outputs/pulp-fight/pier-1/home1/face/2.png"; ROW = HIM / "picks-1/sheet-row-2.png"
old = Image.open(OLD).convert("RGB"); W, H = old.size
ARM = [(322, 180), (400, 203), (466, 193), (518, 160), (520, 75), (547, 75), (557, 150), (546, 182), (490, 245), (470, 262), (345, 264), (318, 255), (312, 205)]
TOP = [(203, 158), (175, 185), (140, 195), (115, 240), (85, 300), (88, 325), (110, 362), (135, 355), (190, 300), (195, 340), (185, 380), (172, 432), (300, 436), (338, 415), (328, 360), (340, 262), (335, 215), (322, 180), (290, 176), (250, 190)]
LOW = [(185, 405), (165, 460), (130, 540), (95, 660), (60, 770), (32, 850), (28, 885), (2, 930), (10, 962), (50, 957), (65, 900), (98, 895), (112, 850), (165, 720), (255, 560), (275, 530), (330, 590), (385, 680), (415, 850), (440, 885), (435, 920), (520, 944), (554, 937), (542, 915), (492, 885), (501, 850), (472, 680), (442, 590), (380, 520), (350, 450), (336, 405)]
HEAD = [(180, 90), (190, 40), (250, 14), (305, 30), (316, 75), (308, 130), (295, 180), (203, 180), (195, 110)]
LEG = [(620, 66), (637, 75), (627, 128), (640, 178), (700, 243), (765, 308), (800, 338), (864, 373), (900, 380), (905, 470), (885, 520), (865, 520), (828, 480), (760, 422), (690, 347), (640, 277), (610, 226), (614, 196), (590, 168), (568, 160), (570, 148), (588, 140), (594, 100)]
COAT = [(858, 380), (950, 366), (975, 420), (978, 560), (900, 560), (893, 470), (856, 457)]
def mask(pts, grow=0, soft=1):
    m = Image.new("L", old.size); ImageDraw.Draw(m).polygon([(x + 300, y + 40) for x, y in pts], fill=255)
    return (m.filter(ImageFilter.MaxFilter(grow * 2 + 1)) if grow else m).filter(ImageFilter.GaussianBlur(soft))
def put(im, pts, pivot, to, scale, turn=0):                                       # cuts a piece out, turns and scales it round `pivot`, and puts that point at `to`
    a = math.radians(turn); c, s = math.cos(a) / scale, math.sin(a) / scale; px, py = pivot[0] + 300, pivot[1] + 40; t = (c, s, px - c * to[0] - s * to[1], -s, c, py + s * to[0] - c * to[1])
    im.paste(old.transform(old.size, Image.Transform.AFFINE, t, Image.Resampling.BICUBIC), (0, 0), mask(pts).transform(old.size, Image.Transform.AFFINE, t, Image.Resampling.BICUBIC))
# the empty pier: rows of sky, sea and planks are joined across Óscar; what was behind her leg is the mirrored left side
a = np.asarray(old).astype(float); hole = np.zeros((H, W), bool)
for p in (ARM, TOP, LOW, HEAD): hole |= np.asarray(mask(p, 9, 0)) > 0
hole[:256] |= np.asarray(mask(LEG, 9, 0))[:256] > 0                                 # her foot is sky, not taxi
for y in range(H):
    e = np.flatnonzero(np.diff(np.r_[0, hole[y].astype(int), 0]))
    for l, r in zip(e[::2], e[1::2]):
        A, B = a[y, max(0, l - 14):l].mean(0) if l else a[y, r:r + 14].mean(0), a[y, r:r + 14].mean(0); t = np.linspace(0, 1, r - l)[:, None]; a[y, l:r] = A * (1 - t) + B * t
im = Image.fromarray(a.astype("uint8")); mirror = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(im.size, Image.Transform.AFFINE, (1, 0, -(1818 - W + 1), 0, 1, 0))
im.paste(mirror, (0, 0), mask(LEG, 9, 2))
im.paste(im.crop((962, 200, 1056, 236)), (862, 202))                                     # what was left of her shoe
put(im, LEG, (870, 470), (1170, 510), 1, -14); ImageDraw.Draw(im).polygon([(1130, 515), (1200, 495), (1202, 600), (1178, 600), (1166, 566)], fill=(16, 20, 48)); im.paste(old, (0, 0), mask(COAT))
# Óscar: waist at (589, 534)
waist = (589, 534)
put(im, LOW, (250, 430), waist, .88); put(im, ARM, (330, 215), (waist[0] + 62, waist[1] - 170), .80, -float(sys.argv[1]) if len(sys.argv) > 1 else -21); put(im, TOP, (250, 430), waist, .80)
row = Image.open(ROW).convert("RGB"); h = row.crop((1470, 15, 1625, 282)); k = np.asarray(h).astype(int); m = np.abs(k - np.median(k[:6].reshape(-1, 3), axis=0)).max(2) > 20
yy, xx = np.mgrid[0:h.height, 0:h.width]; m &= (yy < 160) | ((xx > 15 + (yy - 160) * .35) & (xx < 120 - (yy - 200) * .1)); z = .78; size = (round(h.width * z), round(h.height * z))
m = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(.7)); im.paste(h.resize(size, 1), (waist[0] - 62, waist[1] - 324), m.resize(size, 1))
f = HIM / "refs/pier-level.png"; im.save(f); made.note(f, refs=[OLD, ROW], meta={"What": "reference only: Óscar made as tall as Dalva, her kick lowered to his palm"})
