"""Builds the LoRA v2 dataset for @jah from the kept LoRA v1 images (runs locally).

Usage: python studio/scripts/make-dataset-v2.py
Writes studio/outputs/jah/lora-v2-dataset/<name>.png + <name>.txt (caption), each
also mirrored, plus review.jpg (every original with its caption) for Marco.
Captions never name the mane colour: coral is canon (2026-11-18), so it binds
to the trigger word. They do name the view, so views can be asked for.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
KEEP = ROOT / "studio/characters/jah/keep"
OUT = ROOT / "studio/outputs/jah/lora-v2-dataset"
TRIGGER = "jahlion"
SKIP = {"portrait-00001.png"}  # teal/navy mane, off canon

SCENES = {  # LoRA v1 test scenes (prefix of the file name)
    "bass-stage": "playing bass guitar, standing, stage lights, concert, full body",
    "drums": "playing drum set, drumsticks, stage lights, concert",
    "turntables": "dj, at turntables, headphones on head, night club lights, upper body",
    "portrait": "smile, looking at viewer, upper body, simple background",
}
VIEWS = {  # views-v1 (prefix of the file name)
    "front": "front view, looking at viewer, full body, simple background, white background",
    "three-quarter": "three-quarter view, full body, simple background, white background",
    "side": "from side, profile, full body, simple background, white background",
    "back": "from behind, back view, facing away, tail, full body, simple background",
}


def caption_for(folder, name):
    table = VIEWS if folder == "views-v1" else SCENES
    key = next(k for k in sorted(table, key=len, reverse=True) if name.startswith(k))
    return f"{TRIGGER}, lion, chibi, {table[key]}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*"):
        old.unlink()
    items = []
    for folder in ("lora-v1-e09-s100", "lora-v1-e09-s80", "views-v1"):
        for p in sorted((KEEP / folder).glob("*.png")):
            if p.name in SKIP:
                continue
            tag = {"lora-v1-e09-s100": "s100", "lora-v1-e09-s80": "s80", "views-v1": "view"}[folder]
            name = f"{tag}-{p.stem.replace('-0000', '-')}"
            cap = caption_for(folder, p.name)
            im = Image.open(p).convert("RGB")
            for flip in (False, True):
                n = name + ("-flip" if flip else "")
                (ImageOps.mirror(im) if flip else im).save(OUT / f"{n}.png")
                (OUT / f"{n}.txt").write_text(cap + "\n", newline="\n")
            items.append((name, im, cap))
    # review sheet: originals only, name + caption under each
    try:
        font = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    tw, th, cap_h, cols = 300, 438, 70, 6
    rows = -(-len(items) // cols)
    sheet = Image.new("RGB", (tw * cols, (th + cap_h) * rows), "white")
    d = ImageDraw.Draw(sheet)
    for i, (name, im, cap) in enumerate(items):
        x, y = (i % cols) * tw, (i // cols) * (th + cap_h)
        t = im.copy()
        t.thumbnail((tw - 6, th))
        sheet.paste(t, (x + 3, y))
        words, lines, line = cap.split(", "), [name], ""
        for w in words:
            if len(line) + len(w) > 36:
                lines.append(line.rstrip(", "))
                line = ""
            line += w + ", "
        lines.append(line.rstrip(", "))
        for j, ln in enumerate(lines[:4]):
            d.text((x + 4, y + th + 2 + j * 16), ln, fill="black" if j else "darkred", font=font)
    sheet.save(OUT / "review.jpg", quality=85)
    print(f"{len(items)} originals, {len(items) * 2} training images in {OUT}")


if __name__ == "__main__":
    main()
