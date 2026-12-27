"""Shows a round of Bootleg Dalva at real game size (1280 x 720), in front of a stage, with today's Dalva on top.

Usage: python -X utf8 studio/scripts/bootleg-gamesize.py <round name> <model folder> <out name>
Reads studio/outputs/last-fare/<round>/<model>/<a|c>-pose-<pose>/ and the guides in bootleg-guides/; one picture per outfit and try.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "outputs/last-fare"
POSES = ["calm", "attack", "kick", "hurt", "fall", "ko", "win"]
GUIDE_SCALE = {"ko": 940 / 417}  # the guides are the game's drawings enlarged by this much; 2.3 unless noted


def cut(path):
    """The figure without its plain grey background, reached from the edges."""
    im = Image.open(path).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    a = np.array(im).astype(int)
    grey = np.median(np.concatenate([a[0], a[:, 0], a[:, -1]]), 0)
    near = Image.fromarray(((np.abs(a - grey).max(-1) < 16) * 255).astype(np.uint8))
    alpha = 255 - np.array(near.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(3)))
    return Image.merge("RGBA", (*im.split(), Image.fromarray(alpha)))


def main():
    rnd, model, name = sys.argv[1:]
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    plate = next(OUT.glob("last-fare-kata-4-plates/v2/c-dawn/c-dawn_00004_.png"), None)
    for outfit in "ac":
        for n in (0, 1):
            w = 380
            sheet = Image.new("RGB", (w * len(POSES), 920), (196, 150, 104))
            if plate:
                back = Image.open(plate).convert("RGB").resize((1600, 460 * 2))
                for x in range(0, sheet.width, 1600):
                    sheet.paste(back, (x, 0))
            for i, pose in enumerate(POSES):
                k = 1.05 / GUIDE_SCALE.get(pose, 2.3)
                new = sorted((OUT / rnd / model / f"{outfit}-pose-{pose}").glob("*_000*.png"))[n]
                for row, f in enumerate((OUT / f"bootleg-guides/{pose}.png", new)):
                    im = cut(f)
                    im = im.crop(im.getbbox())
                    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
                    sheet.paste(im, (w * i + (w - im.width) // 2, 455 * (row + 1) - im.height), im)
            sheet.save(out / f"{outfit}-try{n + 1}.png")


if __name__ == "__main__":
    main()
