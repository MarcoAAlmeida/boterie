"""Gives Dalva the Hadouken hands: wrists together, palms forward, one hand up and one down. Runs locally, no GPU.
Usage: python -X utf8 studio/scripts/hadouken-hands.py guides   paints rough hands onto Marco's picks and writes the batch
       python -X utf8 studio/scripts/hadouken-hands.py finish   puts the best pair of hands on the picks, nothing else changes
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "studio/outputs/last-fare"
OUT = LF / "hadouken-hands"
KATA = "last-fare-kata-4/v2/{0}-3-throw/{0}-3-throw_0000{1}_.png"
# picture: file, the wrists of the upper and lower hand, hand length, box that may change
WORK = {
    "sheet": ("last-fare-ikemen-set-3/half/136-throw-push/136-throw-push_00001_.png",
              [((924, 178), (922, 206)), ((410, 674), (408, 702)), ((924, 674), (922, 702))], 54,
              [(780, 100, 1015, 285), (268, 598, 502, 782), (780, 598, 1015, 782)]),
    "a-moonlight": (KATA.format("a-moonlight", 2), [((1172, 372), (1170, 404))], 62, [(1105, 290, 1262, 490)]),
    "b-taxi": (KATA.format("b-taxi", 4), [((1176, 372), (1174, 404))], 62, [(1105, 290, 1262, 490)]),
    "c-dawn": (KATA.format("c-dawn", 4), [((1182, 362), (1180, 394))], 62, [(1110, 280, 1268, 480)]),
}
ROOMS = {"a-moonlight": 2, "b-taxi": 1, "c-dawn": 4}
SHAPE = ("Her two hands make the Hadouken shape: the wrists are pressed together and bent back, both palms face forward to the right, the upper hand has its "
         "fingers pointing straight up, the lower hand has its fingers pointing straight down, like an open mouth, seen from the side. ")


def gloves():
    """The pair of hands from the first round's taxi try 2, cut out inside its white line. The wrists meet at 24, 103."""
    im = Image.open(LF / "last-fare-hadouken-hands/v2/b-taxi/b-taxi_00002_.png").convert("RGB").crop((1150, 285, 1230, 485))
    a = np.array(im).astype(int)
    light = a.min(axis=2) > 120
    out, todo = np.zeros(light.shape, bool), [(0, 60), (199, 60), (100, 79)]
    while todo:
        y, x = todo.pop()
        if 0 <= y < 200 and 0 <= x < 80 and not out[y, x] and not light[y, x]:
            out[y, x] = True
            todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    keep = ~out & ~light & ~((a[..., 0] > 120) & (a[..., 2] < 90))
    keep[:, :13] = False  # the edges of the sleeves
    keep[98:107, :22] = False
    m = Image.fromarray((keep * 255).astype("uint8"))
    im.putalpha(m)
    return im


def guides():
    OUT.mkdir(parents=True, exist_ok=True)
    b = json.loads((ROOT / "studio/batches/last-fare-kata-4.json").read_text(encoding="utf-8"))
    concepts, pair = {}, gloves()
    for name, (f, wrists, size, _) in WORK.items():
        im = Image.open(LF / f).convert("RGB")
        room = Image.new("RGB", im.size, im.getpixel((5, 5)))
        if name in ROOMS:
            room = Image.open(sorted((LF / f"last-fare-kata-4-plates/v2/{name}").glob("*_.png"))[ROOMS[name] - 1]).convert("RGB").resize(im.size, Image.LANCZOS)
        for up, low in wrists:
            m = Image.new("L", im.size)
            end = low[0] + (74 if name == "sheet" else 66)
            ImageDraw.Draw(m).rectangle([low[0] - 14 if name == "sheet" else low[0] - 34, up[1] - 70, end, low[1] + 60], fill=255)
            im.paste(room, (0, 0), m)
            d = ImageDraw.Draw(im)
            back = 104 if name == "sheet" else 62
            for (x, y), c in ((up, (226, 184, 16)), (low, (255, 214, 20))):  # both sleeves, down to the wrists
                d.line([(x - back, y - 3 if (x, y) == up else y + 2), (x - 4, y)], fill=(12, 12, 16), width=round(size * .42) + 5)
                d.line([(x - back, y - 3 if (x, y) == up else y + 2), (x - 6, y)], fill=c, width=round(size * .42))
            k = size / 62
            g = pair.resize((round(pair.width * k), round(pair.height * k)), Image.LANCZOS)
            im.paste(g, (round(up[0] - 26 * k), round((up[1] + low[1]) / 2 - 103 * k)), g)
        im.save(OUT / f"{name}.png")
        what = ("This is an animation sheet of one fighter, dalvanina. Keep all four frames as they are. "
                if name == "sheet" else "Keep this picture exactly as it is: the room, the light, the ball, the man and the woman. ")
        concepts[name] = {"reference": (OUT / f"{name}.png").relative_to(ROOT).as_posix(), "text": (
            f"{what}Only repaint the woman's two forearms and gloves more finely, in the same place, size and shape: two slender arms in yellow jacket sleeves, "
            f"stretched out to the right. {SHAPE}She wears full black leather gloves that cover every fingertip, no skin shows on her hands. "
            + ("Dark outline, plain grey background." if name == "sheet" else "The blue light of the ball shines on the edges of the gloves.")
            + " No white outline around her. No text.")}
    b.update(name="last-fare/last-fare-hadouken-hands-2", note="Dalva's hands at the moment the ball leaves, in Ryu's shape.",
             workflow="studio/workflows/qwen-edit-2511-charlora.api.json", batches_per_cell=2, concepts=concepts)
    (ROOT / "studio/batches/last-fare-hadouken-hands-2.json").write_text(json.dumps(b, indent=1) + "\n", encoding="utf-8")


def glove(scale=1):
    """The upper hand of the second round's sheet 3, cut out. Its cuff starts at the left edge; the arm meets it at (0, y)."""
    im = Image.open(LF / "last-fare-hadouken-hands-2/v2/sheet/sheet_00003_.png").convert("RGB").crop((911, 112, 966, 194))
    a = np.array(im).astype(int)
    on = (np.abs(a - a[2, 2]).max(axis=2) > 30) & ~((a[..., 0] > 110) & (a[..., 2] < 90))
    im.putalpha(Image.fromarray((on * 255).astype("uint8")))
    return im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS), 64 * scale


def put(im, at, up, scale, light):
    """One glove on a wrist; in a dark room its edges catch the blue light of the ball."""
    g, y = glove(scale)
    if not up:
        g, y = g.transpose(Image.FLIP_TOP_BOTTOM), g.height - y
    x0, y0 = at[0], round(at[1] - y)
    if light:
        m = Image.new("L", im.size)
        m.paste(g.getchannel("A"), (x0 + 1, y0))
        rim = m.filter(ImageFilter.MaxFilter(3))
        ImageDraw.Draw(rim).rectangle([0, 0, at[0] + 14, im.height], fill=0)
        im.paste((92, 176, 232), (0, 0), rim.filter(ImageFilter.GaussianBlur(.6)))
    im.paste(g, (x0, y0), g)


def finish():
    """The Hadouken pair, put on in code: the model kept adding bare fingertips and white lines."""
    im = Image.open(LF / "last-fare-hadouken-hands-2/v2/sheet/sheet_00003_.png").convert("RGB")
    grey = im.getpixel((5, 5))
    d = ImageDraw.Draw(im)
    for box in ((909, 190, 1000, 240), (394, 630, 480, 740), (909, 688, 1000, 740), (936, 678, 1000, 692)):
        d.rectangle(box, fill=im.getpixel((box[2] + 5, box[1])) or grey)
    put(im, (396, 672), True, 1, False)
    for at in ((910, 211), (395, 705), (910, 706)):
        put(im, at, False, 1, False)
    im.save(OUT / "sheet-done.png")
    stance = {"a-moonlight": 2, "b-taxi": 4, "c-dawn": 4}
    for name in ROOMS:
        im = Image.open(LF / WORK[name][0]).convert("RGB")
        # the wall behind her old hands, from the picture where she stands in guard
        f = f"last-fare-kata-4/v2/{name}-1-stance/{name}-1-stance_0000{stance[name]}_.png" if name != "c-dawn" else "last-fare-kata-4b/v2/c-dawn-1-stance/c-dawn-1-stance_00001_.png"
        wall = Image.open(LF / f).convert("RGB")
        m = Image.new("L", im.size)
        e = ImageDraw.Draw(m)
        e.polygon([(1167, 356), (1178, 354), (1206, 318), (1236, 318), (1242, 350), (1236, 383), (1167, 383)], fill=255)
        e.polygon([(1144, 383), (1165, 380), (1226, 392), (1226, 418), (1204, 430), (1180, 424), (1158, 408), (1144, 408)], fill=255)
        im.paste(wall, (0, 0), m.filter(ImageFilter.GaussianBlur(1)))
        put(im, (1165, 369), True, 1.08, True)
        put(im, (1143, 395), False, 1.08, True)
        im.save(OUT / f"{name}-done.png")


if __name__ == "__main__":
    if sys.argv[1:2] == ["guides"]:
        guides()
    elif sys.argv[1:2] == ["finish"]:
        finish()
    else:
        sys.exit(__doc__)
