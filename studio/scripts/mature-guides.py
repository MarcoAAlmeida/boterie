"""Mature's frames as 2x2 sheets of one move, to test whether they can become Estela. Runs locally, no GPU.

Usage: python studio/scripts/mature-guides.py C:/Games/Pulp-Fight/chars/cvsmature
Writes studio/outputs/last-fare/mature-guides/<move>.png and studio/batches/estela-5-moves.json.
"""
import json
import sys
from pathlib import Path

from PIL import Image

import ikemen_sff

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio/outputs/last-fare/mature-guides"
MOVES = {  # move: (four frames, what the pictures show)
    "stand": ([(0, 5), (0, 0), (0, 2), (0, 4)], "She stands in her fighting stance, turned a little to the right, both hands raised."),
    "slash": ([(210, 1), (210, 2), (210, 4), (210, 6)], "She lunges to the right and strikes with an open hand. In the third and fourth frames her arm is stretched out to the right."),
    "kick": ([(250, 1), (250, 2), (250, 3), (250, 4)], "She turns and kicks high to the right, standing on one leg."),
    "fall": ([(5030, 10), (5030, 20), (5030, 40), (5040, 10)], "She is hit and falls backwards; her head stays at the left. In the last frame she lies flat."),
}
CLOTHES = {
    "dress": "a fitted petrol-blue dress with long sleeves and a high collar, a wide black belt, a long skirt split high at the front exactly where the skirt in the picture is split, dark stockings, black heeled boots",
    "breeches": "a fitted petrol-blue riding jacket, a white neck scarf, tight cream riding breeches and tall black riding boots, and no skirt at all: paint background where the skirt was",
}


def main():
    folder = Path(sys.argv[1])
    sprites = ikemen_sff.read(folder / "cvsmature.sff", {k for f, _ in MOVES.values() for k in f}, (folder / "act004.act").read_bytes())
    OUT.mkdir(parents=True, exist_ok=True)
    concepts = {}
    for move, (frames, seen) in MOVES.items():
        ims = [sprites[k][0] for k in frames]
        scale = min(3.6, *(480 / max(im.size) for im in ims))
        sheet = Image.new("RGB", (1024, 1024), (200, 200, 200))
        for i, im in enumerate(ims):
            im = im.resize((im.width * 4, im.height * 4), Image.NEAREST).resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
            x, y = i % 2 * 512, i // 2 * 512
            sheet.paste(im, (x + (512 - im.width) // 2, y + 496 - im.height), im)
        sheet.save(OUT / f"{move}.png")
        for name, clothes in CLOTHES.items():
            concepts[f"{move}-{name}"] = {"reference": f"studio/outputs/last-fare/mature-guides/{move}.png", "text": (
                "This is an animation sheet: four frames of one fighter in one move. Redraw the fighter in all four frames as a severe, elegant "
                f"blonde lady in her late forties, slim, with short set golden-blonde 1950s hair and red lips, wearing {clothes}. {seen} "
                "Keep every frame in its place, with exactly the same pose, limbs, size and direction. Where the face is in profile or hidden, it stays so. "
                "Smooth clean lines, no pixels. 1950s pulp poster illustration, a few flat tones, dark outline. Plain light grey background, no shadow, no text.")}
    batch = {"name": "last-fare/estela-5-moves", "workflow": "studio/workflows/qwen-edit-2511.api.json",
             "note": "Can Mature's moves become Estela, with no LoRA? In a split dress and in breeches.", "show_reference": True, "batches_per_cell": 1, "batch_size": 2, "steps": 4,
             "sampler": "euler", "scheduler": "simple", "negative": "", "same_seeds": True, "prefix": "", "models": {"qwen": {"ckpt": "-", "cfg": 1.0}}, "concepts": concepts}
    (ROOT / "studio/batches/estela-5-moves.json").write_text(json.dumps(batch, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(concepts), "jobs ->", OUT)


if __name__ == "__main__":
    main()
