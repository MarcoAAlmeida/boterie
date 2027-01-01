"""Shortens the tie in the accepted rows of Óscar's sheet, and leaves room under the shoes, so that the model has the right thing to copy: words alone didn't shorten it.
Rough on purpose: these are references only, the model paints everything again. Writes studio/characters/oscar/refs/sheet-row-<n>-short-tie.png."""
import sys
from pathlib import Path
from PIL import Image, ImageFilter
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

two = Image.open(HIM / "picks-1/sheet-row-2.png").convert("RGB")
for box in ((235, 655, 430, 1010), (700, 645, 885, 990), (1140, 645, 1318, 985)): shorten(two, box, 800, 868)
erase(two, (1606, 180, 1700, 236), GREY); erase(two, (1612, 236, 1660, 270), SHIRT)
one = Image.open(HIM / "picks-1/sheet-row-1.png").convert("RGB"); shorten(one, (325, 690, 540, 1024), 850, 915)
room = Image.new("RGB", one.size, GREY); small = one.resize((round(one.width * .94), round(one.height * .94)), Image.Resampling.LANCZOS); room.paste(small, (0, 14))
for n, im in ((1, room), (2, two)):
    f = HIM / f"refs/sheet-row-{n}-short-tie.png"; im.save(f); made.note(f, refs=[HIM / f"picks-1/sheet-row-{n}.png"], meta={"What": "reference only: the tie is shortened by the script"})
