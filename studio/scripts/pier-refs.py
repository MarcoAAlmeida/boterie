"""References to paint picture 80 of the bible (the pier at dusk) again with Óscar in King's place. Rough on purpose: the model paints everything again. Runs locally.
Writes studio/characters/oscar/refs/: pier-with-oscar.png and fighter.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import made
ROOT = Path(__file__).resolve().parents[2]; HIM = ROOT / "studio/characters/oscar"; OLD = ROOT / "studio/outputs/last-fare/last-fare-ikemen-art-2/v2/b-sifu/b-sifu_00008_.png"; ROW = HIM / "picks-1/sheet-row-2.png"
im, row = Image.open(OLD).convert("RGB"), Image.open(ROW).convert("RGB")
a = np.asarray(im).astype(float); Y, X = np.mgrid[0:im.height, 0:im.width]; r, g, b = a[..., 0], a[..., 1], a[..., 2]; lum = a.mean(2)
def inside(*points): m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(points, fill=255); return np.asarray(m) > 0
vest = inside((364, 160), (400, 160), (434, 236), (456, 160), (488, 165), (493, 225), (478, 262), (490, 335), (474, 346), (434, 341), (400, 350), (368, 335), (378, 262), (362, 230)) & (r > 1.9 * g) & (r < 150)   # King's crimson clothes
legs = inside((378, 338), (486, 338), (502, 372), (560, 455), (584, 500), (596, 590), (613, 668), (584, 676), (553, 674), (540, 560), (522, 512), (436, 408), (398, 505), (330, 600), (306, 682), (278, 682), (252, 663), (296, 520), (318, 470), (352, 372))
waist = 340; red = vest | (legs & (Y > 335))
t = np.clip(lum / 62, .12, 1)[..., None]
green = np.array([2, 28, 14]) * (1 - t) + np.array([28, 120, 66]) * t; blue = np.array([96, 130, 178]) * (1 - t) + np.array([222, 236, 250]) * t
w = np.asarray(Image.fromarray((red * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))).astype(float)[..., None] / 255
im = Image.fromarray(np.clip(a * (1 - w) + np.where((Y < waist)[..., None], green, blue) * w, 0, 255).astype("uint8"))
# the head: wipe King's hair with sky, then put Óscar's head, collar and short tie in
d = ImageDraw.Draw(im); sky = im.crop((480, 45, 590, 160)).resize((112, 115)); im.paste(sky, (366, 45))
d = ImageDraw.Draw(im); d.polygon([(437, 156), (452, 163), (450, 186), (434, 182)], fill=(20, 92, 50))                                  # the other bow tie
z = .74; h = row.crop((1470, 15, 1625, 282)); k = np.asarray(h).astype(int); bg = np.median(k[:6].reshape(-1, 3), axis=0); m = (np.abs(k - bg).max(2) > 20)
yy, xx = np.mgrid[0:h.height, 0:h.width]; m &= (yy < 160) | ((xx > 15 + (yy - 160) * .35) & (xx < 120 - (yy - 200) * .1))                 # below the chin only collar, tie and the edge of the waistcoat
m = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(.7)); size = (round(h.width * z), round(h.height * z))
im.paste(h.resize(size, Image.Resampling.LANCZOS), (362, 42), m.resize(size, Image.Resampling.LANCZOS))
d = ImageDraw.Draw(im)
for shoe, toe, heel in (([(250, 680), (274, 684), (276, 700), (268, 722), (246, 721), (242, 704)], [(244, 706), (270, 708), (268, 722), (246, 721)], [(262, 684), (275, 684), (276, 700)]),
                        ([(572, 672), (600, 674), (632, 692), (650, 708), (640, 716), (606, 712), (572, 704)], [(620, 688), (650, 706), (642, 716), (612, 712)], [(570, 674), (584, 676), (588, 706), (572, 706)])):
    d.polygon(shoe, fill=(240, 234, 216)); d.polygon(toe, fill=(14, 74, 42)); d.polygon(heel, fill=(14, 74, 42))
# no letters on the roof sign, no signature
d.polygon([(664, 192), (697, 190), (700, 209), (662, 209)], fill=(250, 226, 120)); im.paste(im.crop((17, 700, 157, 752)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (1235, 700))
f = HIM / "refs/pier-with-oscar.png"; im.save(f); made.note(f, refs=[OLD, ROW], meta={"What": "reference only: King's clothes recoloured and Óscar's head put in"})
f = HIM / "refs/fighter.png"; row.crop((1357, 0, 1792, 1024)).save(f); made.note(f, refs=[ROW], meta={"What": "reference only: the fighting figure of row 2"})
