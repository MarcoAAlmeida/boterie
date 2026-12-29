"""Stills for Bootleg Dalva's training film (MiniMax H3, 864x480): the gym from three sides, her missing views, and opening pictures.

Usage: python -X utf8 studio/scripts/bootleg-gym.py     writes studio/batches/bootleg-gym.json and its references
Everything starts from pictures Marco accepted, so the ink and the colours stay. A picture comes out in the shape of its reference.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
from importlib import import_module

art = import_module("bootleg-art")
REFS = ROOT / "studio/outputs/last-fare/bootleg-gym-references"
S10 = ROOT / "studio/outputs/last-fare/bootleg-art-studio/s10"
PAIRS = ROOT / "studio/outputs/last-fare/bootleg-art-references"
GYM = ("an abandoned harbour warehouse used as a secret boxing gym: a heavy leather punching bag hanging from a chain on a steel beam, an old boxing ring with sagging ropes, "
       "wooden crates, iron weights, worn mats on a cracked concrete floor, tall broken skylights with shafts of pale yellow light and dust. ")
INK = "Bold ink lines, 1950s crime comic colours, deep black hard shadows, blue-grey walls and pale yellow light, full painted background. No text, no letters. "
EMPTY = "Replace the picture with an empty place seen in a wide view, nobody in it, no person, no crowd: " + GYM
SAME = "Redraw the same woman in the same clothes, whole body from head to boots, on a plain flat light grey background, standing in a relaxed fighting stance. "
HERE = "Redraw her inside " + GYM + "No crowd, she is alone. Wide film frame, her whole body visible. "
# id: title, source, words
WIDE = {
    "gym-front": ("The gym, from the front", "guard-ring", EMPTY + "The punching bag hangs in the centre, the ring stands behind it. " + INK),
    "gym-side": ("The gym, from the side", "guard-ring", EMPTY + "Seen from the side: the punching bag at the left, a long brick wall with tall windows behind, the ring far at the right. " + INK),
    "gym-back": ("The gym, looking at the door", "guard-ring", EMPTY + "Seen from the ring: the punching bag in front, behind it a big closed sliding steel door, stacked crates and hanging hooks. " + INK),
    "open-gloves": ("Opening: she tightens her gloves", "guard-ring", HERE + "She stands beside the punching bag and pulls her glove tight, eyes down, calm. " + INK),
    "open-guard": ("Opening: fists up at the bag", "guard-door", HERE + "Indoors, no rain, no neon sign. She faces the punching bag with both fists up, ready to strike. " + INK),
    "open-kick": ("Key moment: the kick on the bag", "kick-bar", HERE + "Instead of a chair she kicks the heavy punching bag, which swings away on its chain, dust flying. " + INK),
}
HER = {
    "her-front": ("Her, front", "a-guard-02", SAME + "Seen exactly from the front. "),
    "her-side": ("Her, side", "a-guard-02", SAME + "Seen exactly from the side, in profile. "),
    "her-three-quarter-back": ("Her, three-quarter back", "b-kick-04", SAME + "Seen from behind at a three-quarter angle: the back of the leather jacket, the belt, the waves of her hair and the knot of the mask. "),
    "her-back": ("Her, back", "b-kick-04", SAME + "Seen exactly from behind: her face isn't visible, only the back of her hair with the knot of the mask, the back of the belted leather jacket, trousers and boots. "),
}


def wide(source):
    """The accepted square picture on a 16:9 canvas: its own edges, stretched, fill the sides, so nothing of her is cut."""
    im = Image.open(next((S10 / source).glob(f"*{art_pick[source]}"))).convert("RGB")
    out = Image.new("RGB", (1820, 1024))
    side = (1820 - 1024) // 2
    out.paste(im.crop((0, 0, 128, 1024)).transpose(Image.FLIP_LEFT_RIGHT).resize((side, 1024), Image.LANCZOS), (0, 0))
    out.paste(im.crop((896, 0, 1024, 1024)).transpose(Image.FLIP_LEFT_RIGHT).resize((side, 1024), Image.LANCZOS), (side + 1024, 0))
    out.paste(im, (side, 0))
    return out


picks = json.loads((ROOT / "studio/characters/nina/bootleg/pictures.json").read_text("utf-8"))
art_pick = {k: v.split(f"{k}_")[1] for k, v in picks.items()}

if __name__ == "__main__":
    REFS.mkdir(exist_ok=True)
    concepts = {}
    for name, (title, source, words) in (WIDE | HER).items():
        to = (REFS if name in WIDE else PAIRS) / f"{source}.png"
        if name in WIDE:
            wide(source).save(to)
        concepts[name] = {"title": title, "reference": to.relative_to(ROOT).as_posix(), "text": words + ("" if name.startswith("gym") else art.WHO)}
    batch = json.loads((ROOT / "studio/batches/bootleg-art.json").read_text("utf-8")) | {
        "name": "last-fare/bootleg-gym", "note": "For the training film.", "seed": 20261228, "concepts": concepts}
    batch["models"]["s10"]["label"] = "Bootleg LoRA"
    (ROOT / "studio/batches/bootleg-gym.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(concepts), "pictures wanted,", len(concepts) * batch["batch_size"], "tries")
