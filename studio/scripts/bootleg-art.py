"""Action pictures and portraits of Bootleg Dalva, drawn from her own approved pictures (the right half of each LoRA pair).

Usage: python -X utf8 studio/scripts/bootleg-art.py [2 | 3]     writes studio/batches/bootleg-art[-2|-3].json and its references
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio/outputs/last-fare"
WHO = ("The same woman, bootlegdalva: a masked bouncer with jet-black 1950s waves to the shoulder, a plain matte black mask band with almond eyeholes, a belted black leather jacket buttoned over a charcoal turtleneck, "
       "dark oxblood-red leather gloves, slim charcoal trousers and tall shiny black boots. Bold ink lines, 1950s crime comic colours, hard shadows. No text, no letters, no hat. ")
SCENE = "Redraw her as a dramatic full-colour comic book picture with a complete painted background. "
PLAIN = "Redraw her as a fighting game character portrait on a plain flat light grey background. "
ART = {
    "kick-alley": ("b-kick/04", SCENE + "She throws a flying kick across a rainy back alley at night, water spraying from her boot, a red neon glow behind her, seen from a low angle."),
    "kick-bar": ("b-kick/06", SCENE + "She kicks a wooden chair to splinters in a smoky 1950s bar, bottles and lamps behind her."),
    "guard-door": ("a-guard/04", SCENE + "She stands guard with raised fists before the steel door of a nightclub, under one hanging lamp, rain falling."),
    "guard-ring": ("a-guard/01", SCENE + "Fists up in a warehouse fight at night, the crowd only dark silhouettes, one strong lamp from above, dust in the light."),
    "knee-rooftop": ("b-kick/08", SCENE + "She leaps between rooftops at night, arms and knee raised, a big yellow moon and city water towers behind her."),
    "windup-docks": ("c-windup/01", SCENE + "She gathers a ball of glowing blue energy between her hands on foggy docks at night, blue light on her face and jacket, cranes behind."),
    "blast-street": ("f-close/03", SCENE + "Close view: she throws a blast of blue energy from both hands toward the right, shouting, sparks flying, a dark street with parked 1950s cars behind."),
    "spin-stairs": ("b-kick/02", SCENE + "A spinning kick at the top of a warehouse staircase, curved motion lines around her leg, long shadows on a brick wall."),
    "taxi": ("f-close/02", SCENE + "She leans on the bonnet of a yellow 1950s taxi in the rain at night, calm and dangerous, street lights reflected on the wet road."),
    "mask": ("f-close/02", SCENE + "Close view of her head and shoulders in a dim dressing room as she ties the black mask behind her head with both hands, a mirror with light bulbs behind her."),
    "portrait-calm": ("f-close/02", PLAIN + "Head, shoulders and chest, facing three-quarters to the right, a cool half smile, one gloved fist raised near her chin."),
    "portrait-guard": ("a-guard/04", PLAIN + "From the hips up, turned to the right, both gloved fists up, eyes fixed on her opponent."),
    "portrait-win": ("f-close/02", PLAIN + "From the waist up, arms crossed, chin up, a proud smile after winning."),
    "portrait-face": ("f-close/02", PLAIN + "Close-up of her face only, filling the picture, looking to the right, serious."),
}
# round 2: the other pictures IKEMEN can show, from accepted game frames (a path) or the pairs above
ART2 = {
    "versus": ("g/frame-213/b4", PLAIN + "Keep this kicking pose exactly, whole body, sharper detail and richer leather shine, a strong red rim light."),
    "select-confirm": ("a-guard/02", PLAIN + "From the knees up, she punches one gloved fist into her other palm and stares ahead, ready to fight."),
    "super-cut-in": ("f-close/03", SCENE + "Extreme close-up of her masked eyes only, a very wide view, fierce, streaks of blue energy and speed lines behind."),
    "super-kick": ("g/frame-369/a4", SCENE + "Keep this kick. Speed lines and a red burst behind her, the special-move picture of a fighting game."),
    "continue": ("f-close/02", SCENE + "She kneels on one knee on a dark warehouse floor, tired, one hand on the ground, head low, a single lamp above. No blood."),
    "game-over": ("f-close/02", SCENE + "Seen from behind and small, she walks away down a foggy night street, collar up, one street lamp."),
    "title": ("a-guard/04", SCENE + "Wide poster: she stands on the left with fists up, on the right a dark city skyline and red neon glow with empty space, no lettering."),
    "ending-bar": ("f-close/02", SCENE + "After closing time she sits at the bar with a glass of water, her black mask lying on the counter beside her, warm low light, a quiet smile, her face uncovered."),
    "ending-door": ("f-close/02", SCENE + "Dawn: she locks the steel door of the nightclub, pink sky, wet street, a yellow taxi waiting."),
    "stage-alley": ("a-guard/04", "Replace the picture with an empty fighting game stage: a wide rainy back alley behind a 1950s nightclub at night, a steel door with a lamp, brick walls, crates, a flat wet street floor across the whole bottom. Nobody in it, no person. Bold ink lines, crime comic colours. No text. "),
}
# round 3: the portraits again, from crops of round 1, because the whole figure and the word "boots" kept bringing the whole body back
BUST = "The same woman, bootlegdalva: jet-black 1950s waves, a plain matte black mask band with almond eyeholes, black leather jacket collar, charcoal turtleneck. Bold ink lines, crime comic colours, hard shadows. Plain flat light grey background. No text, no hat. "
CROPS = {  # picture of round 1, square to cut out of it (x, y, side), words
    "face": ("portrait-win/portrait-win_00002_", (360, 0, 260), "Redraw this close-up of her face with much more detail, the same framing: her head fills the picture. Serious, looking slightly to the right. "),
    "bust-calm": ("portrait-calm/portrait-calm_00002_", (290, 10, 400), "Redraw this portrait of her head and shoulders with much more detail, the same framing and pose. A cool half smile. "),
    "bust-guard": ("portrait-guard/portrait-guard_00002_", (330, 50, 400), "Redraw this portrait of her head, shoulders and raised fists in oxblood-red leather gloves with much more detail, the same framing and pose. Fierce. "),
    "bust-win": ("portrait-win/portrait-win_00004_", (290, 0, 420), "Redraw this portrait of her from the chest up, arms crossed, oxblood-red leather gloves, with much more detail, the same framing and pose. A proud smile. "),
}

if __name__ == "__main__":
    refs = OUT / "bootleg-art-references"
    refs.mkdir(exist_ok=True)
    if sys.argv[1:] == ["3"]:
        concepts = {}
        for name, (source, (x, y, side), words) in CROPS.items():
            to = refs / f"{name}.png"
            Image.open(OUT / f"bootleg-art/s10/{source}.png").convert("RGB").crop((x, y, x + side, y + side)).resize((1024, 1024), Image.LANCZOS).save(to)
            concepts[name] = {"title": name, "reference": to.relative_to(ROOT).as_posix(), "text": words + BUST}
        batch = json.loads((ROOT / "studio/batches/bootleg-art.json").read_text("utf-8")) | {"name": "last-fare/bootleg-art-3", "concepts": concepts}
        (ROOT / "studio/batches/bootleg-art-3.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
        sys.exit()
    second = sys.argv[1:] == ["2"]
    concepts = {}
    for name, (source, words) in (ART2 if second else ART).items():
        to = refs / (source.replace("/", "-") + ".png")
        pair = Image.open(OUT / (f"bootleg-best/{source}.png" if source.startswith("g/") else f"bootleg-lora-set/frames/{source}.png")).convert("RGB")
        h = pair.height
        pair.crop((pair.width - h, 0, pair.width, h)).resize((1024, 1024), Image.LANCZOS).save(to)
        concepts[name] = {"title": name, "reference": to.relative_to(ROOT).as_posix(), "text": words + " " + ("" if name == "stage-alley" else WHO)}
    batch = json.loads((ROOT / "studio/batches/bootleg-third-c.json").read_text("utf-8"))
    batch |= {"name": "last-fare/bootleg-art" + "-2" * second, "note": "Action pictures and portraits of Bootleg Dalva.", "concepts": concepts,
              "models": {"s10": {"ckpt": "-", "cfg": 1.0, "char_lora": "bootleg-v1-250.safetensors", "char_lora_strength": 1.0}}}
    (ROOT / f"studio/batches/bootleg-art{'-2' * second}.json").write_text(json.dumps(batch, indent=1) + "\n", "utf-8", newline="\n")
    print(len(concepts), "pictures wanted,", len(concepts) * 4, "tries")
