"""Second pass of Bootleg Dalva's motion test: the knockdown and the end of the kick, from guides with dark trousers (in the first
pass the knockdown kept the blue ones) and with the arms described frame by frame. Run after bootleg-guides.py, which it reads."""
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = (ROOT / f"studio/outputs/last-fare/bootleg-{n}-guides" for n in ("2", "2b"))
ARMS = (" Top left: her left arm is bent behind her head, the other fist in front of her chest, one leg kicking straight out to the right. Top right: one fist high above "
        "her head, the other raised beside her face, one knee up. Bottom left: both fists high above her head, one knee up. Bottom right: both fists raised in front of her face.")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = json.loads((ROOT / "studio/batches/bootleg-2.json").read_text("utf-8"))
    keep = {}
    for k, c in b["concepts"].items():
        name = k.rsplit("-", 1)[0]
        if name not in ("fall-1", "fall-2", "kick-2"):
            continue
        a = np.array(Image.open(SRC / f"{name}.png").convert("RGB")).astype(int)
        blue = (a[..., 2] > a[..., 0] + 14) & (a[..., 2] > a[..., 1] + 10)
        lum = a.mean(-1)
        a[blue] = np.stack([lum * .75, lum * .75, lum * .82], -1)[blue]
        Image.fromarray(a.astype(np.uint8)).save(OUT / f"{name}.png")
        shutil.copy(SRC / f"{name}.anim.json", OUT)
        shutil.copy(ROOT / c["reference2"], OUT)
        text = c["text"].replace("Replace the yellow uniform and cap:", "Replace the yellow jacket, the cap, the wide trousers and the low shoes in all four drawings:")
        if name == "kick-2":
            text = text.replace("In all four her chest is towards us.", "In all four her chest is towards us." + ARMS)
        keep[k] = {**c, "text": text, "title": c["title"] + ", second pass", "reference": c["reference"].replace("bootleg-2-", "bootleg-2b-"),
                   "reference2": c["reference2"].replace("bootleg-2-", "bootleg-2b-")}
    b.update(name="last-fare/bootleg-2b", concepts=keep, seed_base=20261227, note="The knockdown and the end of the kick again, from guides with dark trousers.")
    (ROOT / "studio/batches/bootleg-2b.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")
    print(list(keep))


if __name__ == "__main__":
    main()
