"""Builds the training set of Bootleg Dalva's LoRA (runs locally): pairs of Dalva's drawing and Bootleg Dalva in the same pose.

Usage: python -X utf8 studio/scripts/make-dataset-bootleg.py            the candidates, and batches/bootleg-lora-set.json for feedback-page.py
       python -X utf8 studio/scripts/make-dataset-bootleg.py A1.2 ...   the training set, without the codes given (the ones Marco rejected)
Only frames in one and the same costume: slim matte charcoal trousers, tall shiny black boots, belted jacket, dark red gloves, curls to the
shoulder. Left out too: pointing fingers, clasped hands where hers are cupped, ribbon tails on the mask. The accepted kicks and falls with wide or shiny trousers, red cuffs or shoes are left out, or the LoRA would learn to change them.
Writes studio/outputs/last-fare/lora-bootleg-v1/{targets,control}/NNN.png + targets/NNN.txt. Trigger word: bootlegdalva.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
moves = import_module("bootleg-moves")
LAST, OUT, SET = moves.LAST, moves.LAST / "lora-bootleg-v1", moves.LAST / "bootleg-lora-set/frames"
# group: title, [(round, concept, try, cell, what the caption says)]
GROUPS = {
    "a-guard": ("On guard", [("2", "stance-1-face", 4, 1, "on guard, both fists up"), ("2", "stance-2-face", 2, 1, "on guard, both fists up"),
                             ("2", "kick-2-face", 2, 4, "on guard, both fists up"), ("2c", "hadouken-2-guard", 1, 4, "both fists near her chin, shouting")]),
    "b-kick": ("Kick", [("2", "kick-1-face", 2, n, t) for n, t in ((1, "crouching slightly, one knee up"), (2, "spinning, one knee up, seen from behind"), (3, "spinning kick, seen from behind, face hidden"), (4, "high kick to the right, seen from behind"))]
               + [("2", "kick-1-face", 3, 4, "high kick to the right, seen from behind")]
               + [("2", "kick-2-face", 2, n, t) for n, t in ((1, "high kick to the right"), (2, "one fist above her head, one knee up"), (3, "both fists above her head, one knee up"))]),
    "c-windup": ("Winding up", [("2c", "hadouken-1-guard", 1, 1, "one open hand near her chin, the other at her hip")]
                 + [("2c", "hadouken-1-guard", 2, n, t) for n, t in ((1, "one open hand near her chin, the other at her hip"),)]),
    "d-down": ("On the ground", [("2", "fall-2-face", 2, 3, "lying on her back"), ("2", "fall-2-face", 2, 4, "lying on her back"), ("2", "fall-2-face", 1, 4, "lying on her back"), ("2b", "fall-2-face", 2, 2, "falling on her back, both fists up")]),
    "e-entrance": ("Entrance", [("2c", "entrance-guard-cape", v, n, f"standing in a long black cape with a dark red lining, {t}") for v in (1, 2) for n, t in ((1, "one hand at her head"), (2, "one hand at the collar"))]),
}
# round 1's accepted pictures, from the waist up only: their trousers are shiny
CLOSE = [("A17.2-c-pose-hurt", "hurt", (.3, 0, .8, .5), "hurt, mouth open in pain"),
         ("A20.2-c-pose-win", "win", (.24, 0, .7, .46), "one hand on her hip, the other raised, a cool look"), ("B11.2-c-pose-hurt", "hurt", (.3, 0, .8, .5), "hurt, mouth open in pain")]


def cell(path, n):
    im = Image.open(path).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    x, y = (n - 1) % 2 * 512, (n - 1) // 2 * 512
    return im.crop((x + 2, y + 2, x + 510, y + 510)).resize((768, 768), Image.LANCZOS)


def pairs():
    for k, (title, items) in GROUPS.items():
        for j, (rnd, concept, t, n, words) in enumerate(items, 1):
            guide = "entrance" if concept.startswith("entrance") else concept.rsplit("-", 1)[0]
            yield k, title, j, cell(moves.nth(rnd, concept, t), n), cell(LAST / f"bootleg-2-guides/{guide}.png", n), words
    for j, (pick, guide, box, words) in enumerate(CLOSE, 1):
        ims = [Image.open(p).convert("RGB").resize((1024, 1024), Image.LANCZOS) for p in (ROOT / f"studio/characters/nina/bootleg/picks-1/{pick}.png", LAST / f"bootleg-guides/{guide}.png")]
        ims = [im.crop(tuple(round(v * 1024) for v in box)).resize((768, 768), Image.LANCZOS) for im in ims]
        yield "f-close", "Close-ups", j, *ims, "waist up, " + words


def main():
    out, concepts, n = set(sys.argv[1:]), {}, 0
    letters = {}
    for k, title, j, target, control, words in pairs():
        row = letters.setdefault(k, len(letters) + 1)
        concepts[k] = {"title": title, "text": ""}
        both = Image.new("RGB", (768 * 2 + 8, 768), (90, 90, 90))
        both.paste(control, (0, 0))
        both.paste(target, (776, 0))
        (SET / k).mkdir(parents=True, exist_ok=True)
        both.save(SET / k / f"{j:02d}.png")
        if sys.argv[1:] and f"A{row}.{j}" not in out:
            n += 1
            for part, im in (("targets", target), ("control", control)):
                (OUT / part).mkdir(parents=True, exist_ok=True)
                im.save(OUT / part / f"{n:03d}.png")
            (OUT / "targets" / f"{n:03d}.txt").write_text(f"Redraw the fighter as bootlegdalva, {words}, same pose, plain grey background.", "utf-8")
    (ROOT / "studio/batches/bootleg-lora-set.json").write_text(json.dumps({"name": "last-fare/bootleg-lora-set", "concepts": concepts,
        "note": "The pictures the LoRA would learn from: Dalva at the left, Bootleg in the same pose at the right. Reject any with the wrong hair, gloves, mask, trousers or boots."}, indent=1) + "\n", "utf-8", newline="\n")
    print(sum(1 for _ in SET.glob("*/*.png")), "candidates;", n, "in the training set")


if __name__ == "__main__":
    main()
