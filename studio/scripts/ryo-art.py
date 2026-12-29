"""Ryo's artwork: the opening of issue 2, the two stages, portraits, super moves, start menu, arcade intro and ending. No GPU: writes the batches.

Usage: python -X utf8 studio/scripts/ryo-art.py <round 1, 2 or 3>
Round 1 needs nothing. Rounds 2 and 3 are drawn from what Marco approved: characters/ryo/opening-picks.json, {"inside": file, "1a": file, "2a": file, "4a": file}.
Writes batches/ryo-art-<round>-<kind>.json. Estela is the target for the paint (Marco, 2026-12-28): places are painted after pictures of her
("a") or of Dalva before the clock tower ("b"), never after the old line-drawn warehouse, nor after Estela's roof, which he isn't sure of.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HIS, LF = "studio/characters/ryo/", "studio/outputs/last-fare/"
SUIT, FIGHT, HANDS, FACES = (HIS + f"picks-4/{n}.png" for n in ("suit-sheet", "fight-sheet", "hadouken-hands", "fight-faces"))
COVER, CLOCK = "studio/characters/estela/picks-3/typewriter.png", "studio/characters/nina/master-dalva-01.png"  # two painted covers: Estela, and Dalva before the clock tower
NEWS = LF + "estela-art-wide/plain/typewriter/typewriter_00002_.png"
DALVA = LF + "ryo-guides/dalva.png"
PAINT = "a 1950s pulp magazine cover in gouache, visible brushwork, hard light, deep petrol-blue shadows, shapes made of paint and light, no black outlines, no comic-book lines, not a photograph. "
END = "No letters, no words, no signature, no frame."
SCENE = (" The scenery is painted like the background of a pulp crime magazine cover: one strong warm light against deep petrol-blue darkness, long slanting shadows, beams of light in dusty air, rich saturated colour with a few "
         "accents of red and orange, loose thick brushstrokes, details lost in the dark. Moody and dramatic, never flat or evenly lit.")
PLACE = SCENE + " Only use <Picture 1> and <Picture 2> for the paint, never for what is in them: " + PAINT + END
EMPTY = " Nobody is in the picture: no person, no figure, no face."
RYO = "the man of <Picture 1>: Japanese, about fifty, small black moustache, the same face, lean and wiry"
IN_SUIT = f"He is {RYO}, black hair combed flat, in his charcoal three-piece suit, white shirt and dark red tie, a dignified man. "
IN_FIGHT = (f"He is {RYO}, messy black hair, a white cotton towel band round his forehead knotted at the back with two long ends, white sleeveless undershirt, narrow black sash, wide off-white linen "
            "trousers, white wraps on his wrists, bare feet. ")
SHE = ("the woman of <Picture 2>, with the same face: jet-black 1950s waves, red lips, small gold earrings, yellow peaked cap with a black visor, fitted yellow jacket with brass buttons, white collar, dark trousers, black gloves. ")
LIKE = "Painted like <Picture 1>: " + PAINT + END
NIGHT = "Deep night. "
INSIDE = ("the inside of a 1950s port warehouse at night: a brick back wall with a big wooden sliding gate in the middle, open only by a narrow gap through which the dark harbour is seen, a row of tall windows high above the gate, "
          "iron pillars, timber roof beams, stacked crates, barrels and coils of rope along the wall, warm light from two hanging tin lamps, blue moonlight from the windows")
TAXI = "a plain yellow 1950s taxi sedan with round headlights, chrome bumper and a small lamp on the roof, no checkerboard"
ONE = {
    "wide": [
        ("inside", "Issue 2: the warehouse, stage and film", 3, NEWS, COVER, "An empty fighting game stage, seen straight from the side at eye level: " + INSIDE + ". The lower third is a level, empty floor of worn wooden planks from edge to edge."
         + EMPTY + PLACE),
        ("office", "Ryo's stage: his office at the port", 3, NEWS, COVER, "An empty fighting game stage, seen straight from the side at eye level: an improvised office inside a 1950s port warehouse at night. The lower third is a level, empty floor of worn "
         "wooden planks from edge to edge. Against the back wall, at the left: a heavy wooden desk with a green lamp, a black typewriter, piles of papers and one small standing photo frame; on the wooden wall above it one large sheet of plain empty "
         "cream paper and beside it one small plain empty dark frame. In the middle a very big open warehouse door: outside, a dark harbour, a moored cargo ship and beyond the water the lit skyline of a big 1950s city under a petrol-blue night sky. At the right: "
         "filing cabinets, crates and a coat stand with a hat." + EMPTY + PLACE),
        ("1a", "1a: the taxi arrives", 3, NEWS, COVER, NIGHT + f"Wide film shot of a wet dock, puddles on the cobbles. {TAXI[0].upper() + TAXI[1:]} pulls up at the left, headlights shining on the wall of a big brick port warehouse that fills the background. The warehouse has "
         "one big wooden sliding gate, open only by a narrow gap with warm light inside, and a row of tall dim windows high above the gate. Harbour cranes in the dark behind it. Nobody is seen." + PLACE),
    ],
    "ryo": [
        ("super-ball", "Super move 1: the Hadouken", 3, FIGHT, HANDS, "Very wide, dramatic close shot. He pushes both open palms forward to the right, wrists together, upper hand with fingers up, lower hand with fingers down as in <Picture 2>, and a ball of blinding "
         "blue-white light bursts from them. He shouts, mouth wide open, his face lit blue. Dark background with slanted streaks of light. " + IN_FIGHT + LIKE),
        ("super-fist", "Super move 2: the Shoryuken", 3, FIGHT, FACES, "Very wide, dramatic low shot. He leaps upwards, one closed fist thrust high above his head, shouting, the towel ends flying. Dark petrol-blue background with rising streaks of orange light. " + IN_FIGHT + LIKE),
        ("super-eyes", "Super move 3: the eyes", 3, FIGHT, FACES, "Extreme close-up, very wide: only his eyes, eyebrows and the white towel band, hard concentrated look straight at us, blue-white light flickering on his skin. Dark background with slanted streaks of light. " + LIKE),
        ("title", "Start menu", 3, SUIT, FIGHT, "Wide poster. He stands on the left third, seen from the knees up, one hand straightening his tie, looking at us. Behind him a big open warehouse door and the lit city across the dark harbour at night. The right half is only dark "
         "night sky, water and distant lights. " + IN_SUIT + LIKE),
        ("intro-letter", "Arcade intro 1: the interpreter", 3, SUIT, NEWS, NIGHT + "An improvised office in a port warehouse, one green desk lamp. He sits at a wooden desk and reads a letter aloud, kindly, to a young couple with a small child and a suitcase, who sit in front of the desk, seen "
         "from behind. " + IN_SUIT + LIKE),
        ("intro-list", "Arcade intro 2: the list of the forty", 3, SUIT, NEWS, NIGHT + "The same small office, later, he is alone. Under one desk lamp he looks at a long handwritten list, only grey illegible lines, his face grave; his other hand rests on a small standing photo frame. " + IN_SUIT + LIKE),
        ("intro-seven", "Arcade intro 3: the seven", 3, SUIT, NEWS, NIGHT + "Seen from inside a dark office over his shoulder: he looks out of a window, half hidden, frightened. Outside on the foggy dock under one lamp stand exactly seven men in dark coats and hats, only black silhouettes, no "
         "faces. " + IN_SUIT + LIKE),
        ("intro-towel", "Arcade intro 4: the towel", 3, FIGHT, SUIT, NIGHT + "Inside the warehouse under a hanging lamp. He ties the white towel round his forehead with both hands behind his head, calm and resolved; his charcoal suit jacket, vest and tie hang neatly folded over a chair "
         "beside him. " + IN_FIGHT + LIKE),
        ("ending-dock", "Arcade ending 1: they leave", 3, FIGHT, SUIT, NIGHT + "The wet dock in the fog. In the foreground he stands seen from behind, fists lowered, the towel ends in the wind. Far away exactly seven men in dark coats and hats, only small silhouettes, walk off into the fog. "
         + IN_FIGHT + LIKE),
        ("ending-list", "Arcade ending 2: the list for Dalva", 3, SUIT, DALVA, NIGHT + "In his office in the warehouse, one green lamp. Across the desk he hands a long folded paper list to a woman; both look at each other seriously, with respect. " + IN_SUIT + "She is " + SHE + LIKE),
        ("ending-desk", "Arcade ending 3: the photograph", 3, SUIT, NEWS, NIGHT + "He sits alone at his desk under one green lamp with a cup of steaming tea, jacket off, in vest and shirtsleeves, and smiles a little at a small standing photo frame that is seen only from behind. Through the open door the "
         "lit city across the harbour. " + IN_SUIT + LIKE),
    ],
    "portraits": [
        ("face", "Portrait: life bar", 3, FIGHT, FACES, "One single portrait on a plain flat light grey background. Close-up of his face, filling the picture from hair to chin, turned slightly to the right, a hard, concentrated look. " + IN_FIGHT + LIKE),
        ("bust-calm", "Portrait: select screen", 3, SUIT, FIGHT, "One single portrait on a plain flat light grey background. Head, shoulders and chest, turned three-quarters to the right, calm and polite, a hint of worry in his eyes. " + IN_SUIT + LIKE),
        ("bust-win", "Portrait: after a win", 3, SUIT, FIGHT, "One single portrait on a plain flat light grey background. From the waist up, straightening his tie with one hand, chin a little raised, a small satisfied smile under the moustache. " + IN_SUIT + LIKE),
    ],
}
SAME = "Keep the picture of <Picture 1> exactly as it is, the same camera, place, buildings, light and paint. Only one change: "
THERE = " The place is the warehouse of <Picture {n}>, the same gate, windows, pillars, lamps and floor. "


ONE["wide"] = [(k + way, t, n, a, b if way == "-a" else CLOCK, text) for k, t, n, a, b, text in ONE["wide"] for way in ("-a", "-b")]


def two(p):
    return {"wide": [
        ("1b", "1b: Dalva steps out", 3, p["1a"], DALVA, SAME + "the driver's door of the taxi is open and a woman steps out of it, one hand on the open door, looking at the warehouse. She is " + SHE + END),
        ("2a", "2a: the gate, a little open", 3, p["1a"], DALVA, NIGHT + "Wide film shot, closer to the warehouse of <Picture 1>, the same bricks, big wooden sliding gate and row of tall windows high above it. The gate is open only by a narrow gap; warm light falls through it on the wet cobbles; the "
         "windows are dim. At the left edge, close to us and dark, the shoulder and yellow cap of a woman seen from behind, looking at the gate. She is " + SHE + LIKE),
        ("4a", "4a: in awe at the gate", 3, p["inside"], DALVA, NIGHT + "Film shot, half body. A woman stands in the open wooden gate of the warehouse of <Picture 1>, the dark harbour behind her, in awe: eyes wide, lips parted, the last soft blue light on her face. Her arms hang at her sides. She is " + SHE + LIKE),
    ], "three": [
        ("3a", "3a: the kata", 3, FIGHT, p["inside"], NIGHT + "Wide film shot, his whole body. He is alone in the middle of the warehouse and practises a slow karate kata in a low wide stance, one closed fist forward, the other at his hip, calm and concentrated." + THERE.format(n=2) + IN_FIGHT + LIKE, FACES),
        ("3b", "3b: the Hadouken", 3, FIGHT, p["inside"], NIGHT + "Film shot from the side, from the knees up. In a deep lunge to the right he pushes both open palms forward, wrists together, hands as on the right of <Picture 3>; a ball of blinding blue-white light leaves them. He shouts, his face and the "
         "warehouse lit blue." + THERE.format(n=2) + IN_FIGHT + LIKE, HANDS),
        ("3c", "3c: a noise", 3, FIGHT, p["inside"], NIGHT + "Film shot, half body. He turns his head sharply towards us, startled, eyes wide, mouth a little open, both open hands still raised in front of him, the last blue light fading on them." + THERE.format(n=2) + IN_FIGHT + LIKE, HANDS),
        ("5a", "5a: annoyed", 3, FIGHT, p["inside"], NIGHT + "Film shot, half body. He lowers his hands, annoyed, brows drawn together, mouth closed, looking at someone at the left outside the picture." + THERE.format(n=2) + IN_FIGHT + LIKE, FACES),
        ("5b", "5b: not your business", 3, FIGHT, p["inside"], NIGHT + "Film close-up of his face. Irritated, he speaks curtly to someone at the left outside the picture, brows drawn together, mouth half open, not shouting." + THERE.format(n=2) + IN_FIGHT + LIKE, FACES),
    ]}


def three(p):
    return {"wide": [
        ("2b", "2b: the flash", 3, p["2a"], NEWS, SAME + "a sudden flash of blinding blue-white light inside the warehouse: all the high windows blaze blue-white, light bursts out of the gap in the gate and spills over the wet cobbles. " + END),
        ("4b", "4b: Bah, que luz e essa", 3, p["4a"], DALVA, SAME + "the woman now has both hands on her waist and smiles wryly, one eyebrow raised, lips a little parted as she speaks; the blue light on her face is gone. She is " + SHE + END),
    ]}


def main():
    n = int(sys.argv[1])
    sheet = ROOT / "studio/characters/nina/sheet"
    front, side, head = (Image.open(f).convert("RGB") for f in (ROOT / "studio/characters/nina/master-black-full.png", sheet / "34-left.png", sheet / "face-sly.png"))
    cut = lambda im, box: im.crop([round(v * (im.width, im.height)[i % 2]) for i, v in enumerate(box)])
    parts = [cut(front, (.25, 0, .75, 1)), cut(side, (.25, 0, .75, 1)), cut(head, (.12, .12, 1, .85))]
    parts = [im.resize((round(im.width * 1024 / im.height), 1024), Image.LANCZOS) for im in parts]
    pic = Image.new("RGB", (sum(im.width for im in parts), 1024))
    for i, im in enumerate(parts):
        pic.paste(im, (sum(q.width for q in parts[:i]), 0))
    (ROOT / DALVA).parent.mkdir(parents=True, exist_ok=True)
    pic.save(ROOT / DALVA)
    picks = json.loads((ROOT / HIS / "opening-picks.json").read_text("utf-8")) if n > 1 else {}
    total = 0
    for kind, items in (ONE if n == 1 else two(picks) if n == 2 else three(picks)).items():
        for tries in sorted({i[2] for i in items}):
            some = [i for i in items if i[2] == tries]
            for i in some:
                for f in (i[3], i[4], *i[6:]):
                    assert (ROOT / f).exists(), f
            w, h = (1024, 1024) if kind == "portraits" else (1792, 1024)
            name = f"ryo-art-{n}-{kind}"
            b = {"name": f"last-fare/{name}", "workflow": f"studio/workflows/minimax-h3-character-swap{'-3img' if kind == 'three' else ''}.api.json", "note": "Ryo's artwork.", "batches_per_cell": tries, "batch_size": 1, "steps": 6,
                 "sampler": "euler", "scheduler": "simple", "width": w, "height": h, "seed_base": 20270500 + n, "same_seeds": False, "prefix": "", "negative": "", "front": True,
                 "models": {f"r{n}": {"ckpt": "-", "cfg": 1.0, "label": f"r{n}", "char_lora_strength": 0.0}},
                 "concepts": {i[0]: {"title": i[1], "reference": i[3], "reference2": i[4], **({"reference3": i[6]} if len(i) > 6 else {}), "text": i[5]} for i in some}}
            (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")
            total += tries * len(some)
            print(name, len(some), "x", tries)
    print("round", n, total, "pictures")


if __name__ == "__main__":
    main()
