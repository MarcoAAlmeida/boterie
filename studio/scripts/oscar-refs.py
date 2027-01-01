"""Shortens the tie in the accepted rows of Óscar's sheet, and leaves room under the shoes, so that the model has the right thing to copy: words alone didn't shorten it.
Rough on purpose: these are references only, the model paints everything again. Writes studio/characters/oscar/refs/sheet-row-<n>-short-tie.png."""
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import made
HIM = Path(__file__).resolve().parents[1] / "characters/oscar"; (HIM / "refs").mkdir(exist_ok=True)
SHIRT, GREY = (250, 244, 232), (212, 212, 212)

def green(im, box):
    """The tie inside the box, its white dots included."""
    m = Image.new("L", im.size); part = im.crop(box)
    m.paste(Image.frombytes("L", part.size, bytes(255 if g > r + 12 and g > b + 4 and r < 120 else 0 for r, g, b in part.getdata())), box[:2])
    return m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(9))      # closes the dots, and keeps 2 pixels of edge

def shorten(im, box, top, tip):
    """Keeps the tie down to a point at tip; below it there is only the shirt. Between top and tip it narrows from its full width."""
    m = green(im, box); px, mp = im.load(), m.load()
    for y in range(top, box[3]):
        xs = [x for x in range(box[0], box[2]) if mp[x, y]]
        if not xs: continue
        mid, half = (xs[0] + xs[-1]) / 2, (xs[-1] - xs[0]) / 2 * max(0, (tip - y) / (tip - top))
        for x in xs:
            if abs(x - mid) > half or y >= tip: px[x, y] = tuple(round(c * (.93 if abs(x - mid) < half + 8 else 1)) for c in SHIRT)

def erase(im, box, colour):
    m = green(im, box); im.paste(colour, (0, 0), m)

two = Image.open(HIM / "refs/sheet-row-2-first.png").convert("RGB")
for box in ((235, 655, 430, 1010), (700, 645, 885, 990), (1140, 645, 1318, 985)): shorten(two, box, 800, 868)
# the fighter: the flying tie goes (it came back as a scarf), and the short one of the third close-up lies on his chest instead
knot = green(two, (1140, 645, 1318, 880)).getbbox(); tie, hole = two.crop(knot), green(two, (1140, 645, 1318, 880)).crop(knot)
at = lambda *points: [(1470 + x / 6, 160 + y / 6) for x, y in points]                  # measured on an enlargement
erase(two, (1586, 180, 1700, 236), GREY); d = ImageDraw.Draw(two)
d.polygon(at((770, 370), (1075, 540), (1075, 625), (900, 625), (830, 420)), fill=GREY); d.polygon(at((680, 290), (770, 340), (835, 420), (905, 625), (790, 600)), fill=SHIRT)
d.polygon(at((520, 200), (680, 290), (795, 600), (820, 680), (590, 600), (500, 320)), fill=(0, 84, 24)); d.polygon(at((350, 290), (410, 200), (530, 300), (595, 560), (545, 775), (290, 390)), fill=SHIRT)
size = (round(tie.width * .28), round(tie.height * .28)); two.paste(tie.resize(size, Image.Resampling.LANCZOS), (1528, 193), hole.resize(size, Image.Resampling.LANCZOS))
one = Image.open(HIM / "refs/sheet-row-1-first.png").convert("RGB"); shorten(one, (325, 690, 540, 1024), 850, 915)
room = Image.new("RGB", one.size, GREY); small = one.resize((round(one.width * .94), round(one.height * .94)), Image.Resampling.LANCZOS); room.paste(small, (0, 14))
for n, im in ((1, room), (2, two)):
    f = HIM / f"refs/sheet-row-{n}-short-tie.png"; im.save(f); made.note(f, refs=[HIM / f"refs/sheet-row-{n}-first.png"], meta={"What": "reference only: the tie is shortened by the script"})

# Row 3, the details in poses. Marco: "much better, but can't accept the adams apple, and non-curved nose on hat detail"
three = Image.open(HIM / "refs/sheet-row-3-first.png").convert("RGB")
H = lambda *points: [(460 + x / 3, 220 + y / 3) for x, y in points]                    # measured on an enlargement of the hat picture

def push(im, moves):
    """Moves paint softly: (x, y, dx, dy, radius) each."""
    a = np.asarray(im).astype(float); h, w, _ = a.shape; Y, X = np.mgrid[0:h, 0:w].astype(float); sx, sy = X.copy(), Y.copy()
    for x, y, dx, dy, r in moves:
        g = np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * r * r)); sx -= dx * g; sy -= dy * g
    x0, y0 = np.clip(np.floor(sx), 0, w - 2).astype(int), np.clip(np.floor(sy), 0, h - 2).astype(int); fx, fy = np.clip(sx - x0, 0, 1)[..., None], np.clip(sy - y0, 0, 1)[..., None]
    return Image.fromarray(((a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy).round().astype("uint8"))

def soften(im, points, r):
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(points, fill=255); im.paste(im.filter(ImageFilter.GaussianBlur(r)), (0, 0), m.filter(ImageFilter.GaussianBlur(3)))

(bx, by), (tx, ty) = H((905, 400), (955, 545)); three = push(three, [(bx, by, 15, -2, 15), (tx, ty, -3, 8, 13)])     # the bump on the bridge, and the tip a little down
soften(three, H((300, 900), (440, 900), (440, 1080), (395, 1130), (330, 1080)), 9)                                  # the throat under the hat: smooth, and its front drawn in
ImageDraw.Draw(three).polygon(H((560, 934), (490, 938), (440, 965), (412, 1010), (402, 1060), (412, 1090), (428, 1078), (470, 1115), (620, 1100), (620, 950)), fill=GREY)
soften(three, [(150 + x / 6, y / 6) for x, y in ((640, 380), (1000, 380), (1060, 560), (850, 720), (700, 610))], 10)   # the throat above the waistcoat
d = Image.new("L", three.size); ImageDraw.Draw(d).polygon([(1040, 330), (1130, 318), (1198, 440), (1152, 498), (1075, 432)], fill=255)   # the arm in the pocket: a shirt sleeve, not a jacket
a, m = np.asarray(three).astype(float), np.asarray(d) > 0; lum = a.mean(2, keepdims=True); blue = (a[..., 2] > a[..., 0] + 4)[..., None] & m[..., None]
three = Image.fromarray(np.where(blue, np.clip(lum * np.array([1.12, 1.10, 1.06]), 0, 255), a).astype("uint8"))
f = HIM / "refs/sheet-row-3.png"; three.save(f); made.note(f, refs=[HIM / "refs/sheet-row-3-first.png"], meta={"What": "reference only: nose, throats and one sleeve corrected by the script"})

# Marco, 2027-01-01: "give up on hat, for now". The same row without the hat picture: waistcoat, jacket over the shoulder, shoe
rest = Image.new("RGB", three.size, GREY); x = 60
for left, right in ((0, 458), (930, 1345), (1390, 1792)): rest.paste(three.crop((left, 0, right, three.height)), (x, 0)); x += right - left + 145
g = HIM / "refs/sheet-row-3-no-hat.png"; rest.save(g); made.note(g, refs=[f], meta={"What": "reference only: row 3 without the hat picture"})
