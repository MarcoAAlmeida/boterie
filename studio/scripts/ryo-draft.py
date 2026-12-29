"""A rough cut of issue 2's opening from the stills alone: planned timing, the camera moves of ryo-film.py, dissolves inside a clip, hard cuts between clips, lines as subtitles, no sound. No GPU.

Usage: python -X utf8 studio/scripts/ryo-draft.py      -> outputs/last-fare/ryo-draft/draft/whole/draft.mp4
"""
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

film, ryo = import_module("film-join"), import_module("ryo-film")
ROOT = Path(__file__).resolve().parents[2]
ART, NEW = ROOT / "studio/characters/ryo/art", ROOT / "studio/outputs/last-fare"
W, H = 1344, 768
# first picture, last picture, seconds, second at which it changes, length of the change, subtitle (from second, text)
CLIPS = [("1-start", "1a", 4, 1.2, 1.2, None), ("1a", "1b", 3, 1.2, .5, None), ("2a", "2b", 4, 2.6, .12, None), ("3a", "4-end", 4, 1.6, .9, None), ("5-start", "3b", 1.5, 9, 1, None, "c5"), ("5-face-start", "5-face-end", 2, 1.5, .2, None, "c5b"), ("5-start", "3b", 1.8, 0, .12, None, "c5"),
         ("3c", "6-end", 2.5, 1.2, .4, None), ("4a", "4b", 5, 2.4, .5, (1, "Bah, que luz é essa nas tuas mãos?")), ("5a", "8-end", 2.5, 1, .5, None), ("5b", "9-end", 4.5, 2.6, .4, (.8, "Não é da sua conta."))]


def still(name):
    f = ART / f"opening-{name}.png"
    if not f.exists():
        f = sorted(NEW.glob(f"ryo-art-[79]-*/r[79]*/{name}/*.png"))[0]
    return Image.open(f).convert("RGB")


def main():
    font = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 38)
    frames = []
    n = 0
    for a, b, secs, at, change, line, *clip in CLIPS:
        n += not clip or clip == ["c5"] and at == 9
        first, last = still(a), still(b)
        start, end, _ = ryo.MOVES[clip[0] if clip else f"c{n}"]
        if b == "4-end":   # drawn closer: put it where it belongs in the wide shot
            wide = first.resize((1792, 1024))
            wide.paste(last.resize((1000, 571), Image.LANCZOS), (450, 400))
            last, end = wide, ryo.NEAR
        count = round(secs * film.FPS)
        for k in range(count):
            t, e = k / film.FPS, k / (count - 1)
            e = 0 if at == 9 else e * e * (3 - 2 * e)   # clip 5 before the close-up: the camera holds
            part = tuple(u + (v - u) * e for u, v in zip(start, end))
            m = min(1, max(0, (t - at) / change))
            p = Image.blend(ryo.framed(first, part), ryo.framed(last, part), m) if 0 < m < 1 else ryo.framed(last if m else first, part)
            if line and t >= line[0]:
                ImageDraw.Draw(p).text((W / 2, H - 60), line[1], font=font, fill="white", anchor="mm", stroke_width=4, stroke_fill="black")
            frames.append(np.asarray(p))
    out = NEW / "ryo-draft/face/whole/draft.mp4"
    film.write(str(out), frames, np.zeros((2, len(frames) * film.RATE // film.FPS), np.float32))


main()
