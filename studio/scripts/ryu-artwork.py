"""Gathers all of Ryu's artwork in Pulp Fight for the studio page: what Ryo has to replace. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/ryu-artwork.py C:/Games/Pulp-Fight
Writes studio/outputs/last-fare/ryu-artwork/now/<group>/*.png|mp4 and batches/ryu-artwork.json (for studio-run.py pictures; nothing to draw).
Stops if a picture in Ryu's file is in none of the groups, so that nothing is left out in silence.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
import ikemen_sff  # noqa: E402

GAME = Path(sys.argv[1])
RYU, LF = GAME / "chars/ryu", ROOT / "studio/outputs/last-fare"
OUT = LF / "ryu-artwork/now"
PARTS = [("a-basics", "Poses: basics, jumps, guard", 0, 179), ("b-wins", "Poses: entrances, wins, taunts", 180, 199), ("c-normals", "Poses: punches and kicks", 200, 299),
         ("d-special-poses", "Poses: special entrances", 350, 359), ("e-dodges", "Poses: dodges, rolls, power charge", 700, 799), ("f-throws", "Poses: throws", 800, 899),
         ("g-specials", "Poses: special moves", 1000, 2999), ("h-supers", "Poses: super moves", 3000, 4999), ("i-hits", "Poses: hit, falling, dizzy, other fighters' effects", 5000, 99999)]
FONT = ImageFont.load_default(15)


def contact(sprites, keys, cols=12, cell=170, ground=(200, 200, 200)):
    """Every picture at the same scale (smaller ones are not enlarged beyond it), with its number."""
    k = min(1.5, (cell - 10) / max(max(sprites[x][0].width, sprites[x][0].height) for x in keys))
    cols = min(cols, max(4, len(keys)))
    out = Image.new("RGB", (cols * cell, -(-len(keys) // cols) * (cell + 18)), ground)
    d = ImageDraw.Draw(out)
    for i, x in enumerate(keys):
        im = sprites[x][0].convert("RGBA")
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS if k < 1 else Image.NEAREST)
        cx, cy = i % cols * cell, i // cols * (cell + 18)
        out.paste(im, (cx + (cell - im.width) // 2, cy + 18 + cell - 5 - im.height), im)
        d.text((cx + 4, cy + 2), f"{x[0]},{x[1]}", (20, 20, 20) if ground[0] > 128 else (240, 240, 240), FONT)
    return out


def main():
    shutil.rmtree(OUT, ignore_errors=True)  # only what this script writes
    s = ikemen_sff.read(RYU / "ryusprite.sff", None, (RYU / "ryupalettes/default.act").read_bytes())
    p = json.loads((ROOT / "studio/characters/ryo/ikemen/poses.json").read_text("utf-8"))
    key = lambda t: tuple(map(int, t.split("-")))  # noqa: E731
    draw, gang = [key(x["sprite"]) for x in p["draw"]], [key(x["sprite"]) for x in p["gang_only"]]
    same, jokes = [key(x) for x in p["same"]], [key(x) for x in p["not_drawn"]]
    groups = {}

    def add(group, title, name, picture):
        f = OUT / group / name
        f.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(picture, f) if isinstance(picture, Path) else picture.save(f)
        groups[group] = title

    def big(k, width):
        im = s[k][0].convert("RGBA")
        z = max(1, width // im.width)
        im = im.resize((im.width * z, im.height * z), Image.NEAREST)
        flat = Image.new("RGB", im.size, (200, 200, 200))
        flat.paste(im, (0, 0), im)
        return flat

    portraits = sorted(k for k in s if k[0] == 9000)
    for n, k in enumerate(portraits, 1):
        add("1-portraits", "Portraits: life bar, select screen, versus, after a win", f"portrait_{n:05}_.png", big(k, 480))
    supers = [(7525, 0), (7526, 0), (7527, 0)]
    for n, k in enumerate(supers, 1):
        add("2-super-pictures", "Pictures behind him when a super move starts", f"super_{n:05}_.png", big(k, 480))
    add("3-dawn-film", "Issue 2: the dawn film, Ryu teaches Dalva the Hadouken", "film_00001_.webm", GAME / "video/kata-dawn.webm")
    for n, f in enumerate(("last-fare-kata-4b/v2/c-dawn-1-stance/c-dawn-1-stance_00001_.png", "last-fare-kata-4/v2/c-dawn-2-charge/c-dawn-2-charge_00002_.png",
                           "last-fare-kata-4/v2/c-dawn-3-throw/c-dawn-3-throw_00004_.png"), 1):
        add("4-film-shots", "Issue 2: key pictures from the making of the film", f"shot_{n:05}_.png", LF / f)
    stage = ikemen_sff.read(GAME / "stages/ryusvc.sff")
    for n, (k, (im, _)) in enumerate(sorted(((k, v) for k, v in stage.items() if k != (9000, 0) and v[0].width >= 300 and len(v[0].convert("RGB").getcolors(1 << 24)) > 8), key=lambda x: -x[1][0].width * x[1][0].height)[:4], 1):
        flat = Image.new("RGB", im.size, (20, 20, 24))
        flat.paste(im.convert("RGBA"), (0, 0), im.convert("RGBA"))
        add("5-his-stage", "His stage in the roster (Ryu's Stage), in layers", f"stage_{n:05}_.png", flat)
    add("6-story-stage", "Issue 2: the warehouse where they fight", "warehouse_00001_.png", LF / "last-fare-kata-4-plates/v2/c-dawn/c-dawn_00004_.png")
    for g, title, a, b in PARTS:
        keys = sorted(k for k in draw if a <= k[0] <= b)
        for n in range(0, len(keys), 96):
            add(f"7{g}", f"{title} ({len(keys)})", f"poses_{n // 96 + 1:05}_.png", contact(s, keys[n:n + 96]))
    add("8-gang", f"Poses only Evil or Master Ryu seems to use ({len(gang)})", "poses_00001_.png", contact(s, sorted(gang)))
    add("8-jokes", f"Joke pictures ({len(jokes)}): sacks, squashed Ryu, his face on a coin, a stranger", "poses_00001_.png", contact(s, sorted(jokes)))
    done = set(portraits) | set(supers) | set(draw) | set(gang) | set(same) | set(jokes)
    left = sorted(k for k in s if k not in done)
    words = [k for k in left if 8610 <= k[0] <= 8621]
    add("9-words", "Names of the super moves on the screen", "words_00001_.png", contact(s, words, 4, 260, (60, 70, 60)))
    effects = [k for k in left if k not in words]
    first = [k for i, k in enumerate(effects) if i == 0 or effects[i - 1][0] != k[0]]
    add("9-effects", f"Effects: fireballs, lightning, dust ({len(effects)} pictures, the first of each kind)", "effects_00001_.png", contact(s, first, 12, 170, (60, 70, 60)))
    if len(done) + len(left) != len(s):
        sys.exit("a picture is in no group")
    batch = {"name": "last-fare/ryu-artwork", "note": "Now in the game.", "models": {"now": {"label": "Ryu, now"}}, "concepts": {g: {"title": t, "text": ""} for g, t in sorted(groups.items())}}
    (ROOT / "studio/batches/ryu-artwork.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(s), "pictures:", {"portraits": len(portraits), "supers": len(supers), "draw": len(draw), "gang": len(gang), "copies": len(same), "jokes": len(jokes), "words": len(words), "effects": len(effects)})


if __name__ == "__main__":
    main()
