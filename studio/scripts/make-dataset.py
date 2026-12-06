"""Builds the LoRA v1 dataset for @jah from the two picked images (runs locally).

Usage: python studio/scripts/make-dataset.py
Writes studio/outputs/jah/lora-v1-dataset/<name>.png + <name>.txt (caption) and
a contact sheet. Crops: full, upper body, head close-up; each also mirrored.
Captions start with the trigger word and describe only what varies, so the
fixed look (two-tone dreads, forehead dots, mint ears) binds to the trigger.
"""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
HERO = ROOT / "studio/characters/jah/hero"
OUT = ROOT / "studio/outputs/jah/lora-v1-dataset"
TRIGGER = "jahlion"

SOURCES = {
    "hero": {
        "file": "hero-anime-acoustic-guitar-4.png",
        "crops": {  # name: (box or None, framing words)
            "full": (None, "full body"),
            "upper": ((0, 40, 832, 900), "upper body"),
            "head": ((130, 60, 770, 700), "close-up, face"),
        },
        "caption": "lion, chibi, sitting, playing acoustic guitar, eyes closed, smile, beach, sunset, gradient sky",
    },
    "alt2": {
        "file": "alt2-anime-pipe-studio-13.png",
        "crops": {
            "full": (None, "full body"),
            "upper": ((0, 40, 832, 900), "upper body"),
            "head": ((160, 70, 720, 630), "close-up, face"),
        },
        # Its mane differs from the hero; left uncaptioned on purpose so @jah
        # blends both looks (Marco, 2026-11-17).
        "caption": "lion, sitting, smoking pipe, headphones around neck, music studio, open eyes, night",
    },
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for key, src in SOURCES.items():
        im = Image.open(HERO / src["file"]).convert("RGB")
        for crop, (box, framing) in src["crops"].items():
            c = im.crop(box) if box else im
            if max(c.size) < 1024:  # training buckets are about 1024 px
                s = 1024 / max(c.size)
                c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
            for flip in (False, True):
                name = f"{key}-{crop}{'-flip' if flip else ''}"
                (ImageOps.mirror(c) if flip else c).save(OUT / f"{name}.png")
                (OUT / f"{name}.txt").write_text(f"{TRIGGER}, {framing}, {src['caption']}\n")
                made.append(name)
    # contact sheet
    tw, th = 220, 300
    sheet = Image.new("RGB", (tw * 6, th * 2), "white")
    for i, n in enumerate(made):
        t = Image.open(OUT / f"{n}.png")
        t.thumbnail((tw, th))
        sheet.paste(t, ((i % 6) * tw, (i // 6) * th))
    sheet.save(OUT / "sheet.jpg", quality=85)
    print(f"{len(made)} images in {OUT}")


if __name__ == "__main__":
    main()
