"""Mock-up: Dalva at in-game size (1280x720) beside Kung Fu Man, in three finishes. Runs locally.

Usage: python studio/scripts/ikemen_sff.py <kfm720.sff> studio/outputs/last-fare/ikemen-kfm720   (once)
       python studio/scripts/ikemen-mock-dalva.py
Writes studio/outputs/last-fare/ikemen-look-1/ and ikemen-look-1.html beside it.
"""
import colorsys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUTS = ROOT / "studio/outputs/last-fare"
OUT = OUTS / "ikemen-look-1"
HEIGHT, GROUND = 424, 668  # Kung Fu Man's standing height; where the feet go
FINISHES = [("A", "painted", "Her painted look, 255 colours"),
            ("B", "poster", "Flatter poster shading with a dark outline, 32 colours"),
            ("C", "pixel", "Pixel art like Kung Fu Man, 24 colours")]


def dalva():
    im = Image.open(ROOT / "studio/characters/nina/dataset/34-right.png").convert("RGB")
    w, h = im.size
    # the painted floor shadow, left of her shoes: paint it background
    ImageDraw.Draw(im).polygon([(0, 1000), (270, 1090), (284, 1140), (300, 1180), (330, 1215), (380, 1240), (380, h), (0, h)],
                               fill=(232, 232, 228))
    work, key = im.filter(ImageFilter.MedianFilter(5)), (255, 0, 255)
    edge = [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 8) for x in (0, w - 1)]
    for xy in edge:
        if work.getpixel(xy) != key:
            ImageDraw.floodfill(work, xy, key, thresh=70)
    a = Image.new("L", im.size)
    a.putdata([0 if p == key else 255 for p in work.getdata()])
    # keep the figure only: flood it from the middle of the jacket
    ImageDraw.floodfill(a, (400, 500), 128)
    a = a.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MinFilter(3))
    # her white collar touches the pale background and is keyed out with it: close those rows again
    _, top, _, bottom = a.getbbox()
    for y in range(top + round(0.197 * (bottom - top)), top + round(0.3 * (bottom - top))):
        x0, _, x1, _ = a.crop((0, y, w, y + 1)).getbbox()
        a.paste(255, (x0, y, x1, y + 1))
    im.putalpha(a)
    return im.crop(a.getbbox())


def reduce(im, colors):
    """Hard edges and one small palette, as the engine's indexed sprites need."""
    a = im.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    rgb = im.convert("RGB")
    # share the palette out by part, or the big yellow jacket takes it all and her skin goes yellow
    parts = {}
    for (r, g, b), v in zip(rgb.getdata(), a.getdata()):
        if v:
            h, sat, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            part = ("dark" if val < 0.3 else "white" if sat < 0.2 else "yellow" if 0.095 < h < 0.2 and sat > 0.62
                    else "red" if (h < 0.03 or h > 0.93) and sat > 0.6 else "cool" if 0.2 <= h <= 0.93 else "skin")
            parts.setdefault(part, []).append((r, g, b))
    share = {"dark": 0.22, "white": 0.1, "yellow": 0.28, "red": 0.08, "cool": 0.08, "skin": 0.24}
    pal = []
    for part, px in parts.items():
        strip = Image.new("RGB", (len(px), 1))
        strip.putdata(px)
        n = max(1, int(colors * share[part]))
        pal += [c for _, c in strip.quantize(n, method=Image.Quantize.MEDIANCUT).convert("RGB").getcolors(256)]
    table = Image.new("P", (1, 1))
    table.putpalette([v for c in (pal * 256)[:256] for v in c])
    q = rgb.quantize(palette=table, dither=Image.Dither.NONE).convert("RGB")
    q.putalpha(a)
    return q


def outline(im, px, color=(14, 14, 20, 255)):
    big = Image.new("RGBA", (im.width + 2 * px, im.height + 2 * px))
    big.paste(im, (px, px))
    under = Image.new("RGBA", big.size, color)
    under.putalpha(big.getchannel("A").filter(ImageFilter.MaxFilter(2 * px + 1)))
    return Image.alpha_composite(under, big)


def finish(src, kind):
    def size(h):
        return src.resize((round(src.width * h / src.height), h), Image.Resampling.LANCZOS)
    if kind == "painted":
        return reduce(size(HEIGHT), 255)
    if kind == "poster":
        smooth = src.copy()
        rgb = src.convert("RGB").filter(ImageFilter.MedianFilter(9))
        smooth = Image.merge("RGBA", (*rgb.split(), src.getchannel("A")))
        s = smooth.resize((round(src.width * (HEIGHT - 4) / src.height), HEIGHT - 4), Image.Resampling.LANCZOS)
        return outline(reduce(s, 31), 2)
    small = outline(reduce(size(HEIGHT // 3 - 2), 23), 1)
    return small.resize((small.width * 3, small.height * 3), Image.Resampling.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bg = Image.open(ROOT / "studio/storyboard/last-fare/v2/garage-out.png").convert("RGB")
    bg = bg.crop((0, 130, 1248, 832)).resize((1280, 720), Image.Resampling.LANCZOS)
    kfm = Image.open(OUTS / "ikemen-kfm720/0-0.png").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    src = dalva()
    rows = []
    for code, kind, text in FINISHES:
        d = finish(src, kind)
        d.save(OUT / f"{code}-{kind}.png")
        s = bg.copy()
        shade = Image.new("L", s.size)
        dr = ImageDraw.Draw(shade)
        for x in (400, 800):
            dr.ellipse((x - 95, GROUND - 14, x + 95, GROUND + 12), fill=150)
        s.paste((0, 0, 0), mask=shade.filter(ImageFilter.GaussianBlur(5)))
        s.paste(d, (400 - d.width // 2, GROUND - d.height), d)
        s.paste(kfm, (800 - kfm.width // 2, GROUND - kfm.height), kfm)
        s.save(OUT / f"{code}-screen.png")
        rows.append(f'<h2>{code}. {text}</h2><img src="ikemen-look-1/{code}-screen.png" width="1280" height="720">')
    (OUTS / "ikemen-look-1.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Dalva in IKEMEN: look 1</title>'
        "<style>body{background:#17171c;color:#eee;font:16px sans-serif;margin:24px}img{display:block}</style>"
        "<h1>Dalva at real game size (1280×720)</h1><p>Same pose in all three. It is her standing picture, "
        "not a fighting stance yet.</p>" + "".join(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
