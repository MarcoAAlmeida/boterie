"""Ryo's artwork: the opening of issue 2, the two stages, portraits, super moves, start menu, arcade intro and ending. No GPU: writes the batches.

Usage: python -X utf8 studio/scripts/ryo-art.py <round 1 to 4, 7, 9, 10 or 11>
Round 1 needs nothing. Rounds 2 to 4 are drawn from what Marco approved: characters/ryo/opening-picks.json, {"inside": file, "1a": file, "2a": file, "4a": file}.
Writes batches/ryo-art-<round>-<kind>.json. Estela is the target for the paint (Marco, 2026-12-28): places are painted after pictures of her
("a") or of Dalva before the clock tower ("b"), never after the old line-drawn warehouse, nor after Estela's roof, which he isn't sure of.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "studio/scripts"))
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
        ("office-c", "Ryo's stage: his office, with windows", 4, NEWS, COVER, "An empty fighting game stage, seen straight from the side at eye level: a small improvised office upstairs in a 1950s port warehouse at night. The lower third is a level, empty floor of worn wooden "
         "planks from edge to edge. In the middle of the wooden back wall a row of three tall factory windows with small panes, their sills at waist height; far away through the glass, small in the distance, a harbour with a cargo ship at a pier and the lit skyline of a big "
         "city under a petrol-blue night sky. There is no door. At the left a heavy wooden desk with a green lamp, a black typewriter, papers and one small standing photo frame. On the wall at the left of the windows hang one large sheet of plain empty cream paper and two "
         "small plain empty dark frames; on the wall at the right of the windows two more sheets of plain empty cream paper of different sizes and one small empty frame. Under them at the right a filing cabinet, a crate and a coat stand with a hat." + EMPTY + PLACE),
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


def placed():
    """The warehouse with Ryu's sprite where Ryo has to stand, at the right size: told only in words, he came out as tall as the gate (rejected). The barrels are about 90 cm, so a standing man is 330 pixels at y 930."""
    m = import_module("ryo-moves")
    d = Path("C:/Games/Pulp-Fight/chars/ryu")
    got = m.ikemen_sff.read(d / "ryusprite.sff", {(213, 3), (1000, 7), (1000, 3), (740, 0)}, (d / "ryupalettes/default.act").read_bytes())
    room, scale = Image.open(ROOT / HIS / "art/warehouse.png").convert("RGB"), 330 / 113
    for name, k, x, box in (("3a", (213, 3), 880, None), ("3b", (1000, 7), 850, (450, 400, 1450, 971)), ("3a-near", (213, 3), 880, (450, 400, 1450, 971)), ("4-end", (740, 0), 880, (450, 400, 1450, 971)),
                            ("5-start", (1000, 3), 850, (450, 400, 1450, 971))):
        pic, (im, (ax, ay)) = room.copy(), got[k]
        big = m.white(im).resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        pic.paste(big, (round(x - ax * scale), 930 - big.height), big)
        if box:
            pic = pic.crop(box).resize((1792, 1024), Image.LANCZOS)
        pic.filter(ImageFilter.GaussianBlur(1.5)).save(ROOT / LF / f"ryo-guides/place-{name}.png")
    room.crop((0, 500, 590, 837)).resize((1792, 1024), Image.LANCZOS).save(ROOT / LF / "ryo-guides/place-wall.png")


def four(p):
    """After Marco's marks on round 2: she gets out on the driver's side, he has the size of a man beside the gate, a close-up of the startled face, and no gate behind him in 5."""
    placed()
    g = lambda n: LF + f"ryo-guides/place-{n}.png"
    put = ("Replace the man in <Picture 1> with the man from the character sheet in <Picture 2>. Keep the warehouse of <Picture 1>, the camera, the gate, windows, lamps and floor exactly, and keep the man's exact place, size and pose: he is a small man, "
           "much lower than the big gate behind him. Lean and wiry, narrow shoulders. He stands in the room, with the lamplight on him and a shadow on the floor. ")
    wall = ("Behind him the other side of the warehouse: a dark red brick wall with stacked wooden crates, barrels and a coil of rope as in <Picture {n}>, one iron pillar, dark beams. There is no gate, no door and no window behind him. ")
    return {"guide": [
        ("3a", "3a: the kata, right size", 2, g("3a"), FIGHT, put + "He practises a karate kata: low wide stance, one long straight punch to the right, the other fist at his hip, calm face, mouth closed. " + IN_FIGHT.replace("<Picture 1>", "<Picture 2>") + LIKE.replace("<Picture 1>", "<Picture 2>")),
        ("3b", "3b: the Hadouken, right size", 2, g("3b"), FIGHT, put + "In a deep lunge he pushes both open palms forward to the right, wrists together, and a ball of blinding blue-white light leaves them. He shouts, mouth wide open. The ball turns his face, the floor and the whole warehouse blue. "
         + IN_FIGHT.replace("<Picture 1>", "<Picture 2>") + LIKE.replace("<Picture 1>", "<Picture 2>")),
    ], "wide": [
        ("1b", "1b: Dalva gets out on the driver's side", 4, p["1a"], DALVA, SAME + "a woman has got out of the taxi on its far side, the driver's side, away from us. She stands behind the car: we see her only from the waist up above the car's roof and bonnet, the car hides her legs. She looks at the "
         "warehouse. All doors on our side of the taxi stay closed. She is " + SHE + END),
        ("5b", "5b: not your business, without the gate", 3, p["5b"], g("wall"), "Keep the man of <Picture 1> exactly as he is: his face, look, open mouth, towel, undershirt, place, size and light. Only change what is behind him. " + wall.format(n=2) + "Moody lamplight, a little out of focus. " + END),
    ], "three": [
        ("3c", "3c: a noise, close-up", 3, FIGHT, g("wall"), NIGHT + "Film close-up: his face fills most of the picture. He has just turned his head sharply to the left, startled, eyes wide, eyebrows up, mouth a little open. At the lower edge his two open hands are still raised, the last blue light fading on "
         "them and on his cheek. The background is dark and out of focus: " + wall.format(n=2) + IN_FIGHT + LIKE, HANDS),
        ("5a", "5a: annoyed, without the gate", 3, FIGHT, g("wall"), NIGHT + "Film shot from the waist up. Annoyed, brows drawn together, mouth closed, he lowers both hands and looks at someone at the left outside the picture. " + wall.format(n=2) + "The crates and barrels behind him have the right size for a "
         "man: a barrel reaches to his waist. " + IN_FIGHT + LIKE, FACES),
    ]}


def seven(p):
    """The missing first and last pictures of the film's clips (opening-film-plan.md), so that every clip has both. Each keeps the camera of the approved still it goes with."""
    placed()
    g, art = (lambda n: LF + f"ryo-guides/place-{n}.png"), (lambda n: HIS + f"art/opening-{n}.png")
    put = ("Replace the man in <Picture 1> with the man from the character sheet in <Picture 2>. Keep the warehouse of <Picture 1>, the camera, the gate and floor exactly, and keep the man's exact place, size and pose. Lean and wiry, narrow shoulders. "
           "The lamplight falls on him and he has a shadow on the floor. ")
    his = IN_FIGHT.replace("<Picture 1>", "<Picture 2>") + LIKE.replace("<Picture 1>", "<Picture 2>")
    man = "Keep the man of <Picture 1>, his face, clothes, place, size and the light exactly as they are, and the same background and camera. Only this changes: "
    return {"swap": [
        ("4-end", "Clip 4, end: the kata, gathering strength", 4, g("4-end"), FIGHT, put + "Karate kata: low wide horse stance facing us, both closed fists held at his sides, elbows bent, calm face, mouth closed. " + his),
        ("5-start", "Clip 5, start: gathering the light", 4, g("5-start"), FIGHT, put + "He leans forward, both open hands drawn back at the left beside his body, one above the other, fingers spread as if holding a ball; between the hands a small blue-white glow begins. Clenched teeth, concentrated. " + his),
    ], "wide": [
        ("1-start", "Clip 1, start: the empty dock", 4, p["1a"], NEWS, SAME + "the taxi is gone, and its headlight beam and its reflections with it. The dock in front of the warehouse is empty: only wet cobbles, puddles, and the warm light that falls out of the gap in the gate. " + END),
        ("6-end", "Clip 6, end: he has seen her", 4, art("3c"), FACES, man + "his hands have sunk out of the picture, his eyebrows are drawn together and his mouth is closed: he has seen who is there. " + END),
        ("8-end", "Clip 8, end: annoyed, fists closed", 4, art("5a"), FACES, man + "both arms hang at his sides with closed fists, his chin is raised a little, his mouth is a hard line. " + END),
        ("9-end", "Clip 9, end: he has said it", 4, art("5b"), FACES, man + "his mouth is closed now, his jaw tight, his eyes turned away from the person he spoke to. " + END),
    ]}


def eight(p):
    """Marco: "some close up on his face right before he throws the Hadouken". Two pictures with one camera; he looks to the right, where he throws."""
    man = ("Keep the man of <Picture 1>, his face, headband, moustache, clothes, place, size, the direction he looks in, the background and the camera exactly as they are. Only his expression and a little of the light change: "
           "a soft blue glow from below touches his chin, his cheekbone and the edge of his neck; the rest of his face keeps its natural warm skin colour and its dark shadows. His eyes are normal human eyes, dark brown with a small highlight, not glowing. "
           "No hands in the picture. The room stays dark. ")
    return {"wide": [
        ("5-face-start", "The close-up before the throw, start: he gathers the light", 3, LF + "ryo-guides/face-right.png", FACES, man + "His teeth are clenched, his eyes narrow and fixed on his target. " + END),
        ("5-face-end", "The close-up before the throw, end: the shout begins", 3, LF + "ryo-guides/face-right.png", FACES, man + "The blue glow is a little stronger. His mouth is wide open in a fierce shout, brows down, his dark eyes fixed on his target. " + END),
    ]}


def ten(p):
    """Marco on the first take of clip 7: "should be more sly at end". The clip ends on 4b, so 4b changes."""
    return {"wide": [("4b-sly", "Clip 7, end: a sly smile", 4, HIS + "art/opening-4b.png", FACES,
                      "Keep the woman of <Picture 1>, her cap, hair, jacket, gloves, hands on her waist, place and size, the gate, the night and the camera exactly as they are. Only her face changes: "
                      "a sly, knowing half-smile with her lips closed, one corner of her mouth higher than the other, no teeth visible, one eyebrow slightly raised, eyes a little narrowed, looking straight at us as if she knows his secret. " + END)]}


def eleven(p):
    """Marco on the first takes: the flash is far too big a blast, and Ryo looks from side to side while he answers."""
    return {"wide": [
        ("2b-soft", "Clip 3, end: the glow of a Hadouken, not an explosion", 3, HIS + "art/opening-2a.png", FACES,
         "Keep <Picture 1> exactly as it is: the woman seen from behind, her cap and hair, the warehouse, the gate, the cobbles, the night and the camera. Only the light inside the warehouse changes: the light in the narrow gap of the gate is now a clear, soft blue instead of yellow, "
         "it falls as a thin blue strip on the wet cobbles, and the high windows glow faintly blue from inside. No explosion, no rays, no sparks, no white glare; the gate, bricks and windows stay clearly visible. A little blue light touches her cheek and the peak of her cap. " + END),
        ("9-end-still", "Clip 9, end: his eyes stay on her", 3, HIS + "art/opening-5b.png", FACES,
         "Keep the man of <Picture 1>, his face, head, eyes, the direction he looks in, clothes, place, size and the light exactly as they are, and the same background and camera. Only his mouth changes: it is firmly closed, his jaw tight. " + END)]}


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
    for kind, items in (ONE if n == 1 else {2: two, 3: three, 4: four, 7: seven, 8: eight, 9: eight, 10: ten, 11: eleven}[n](picks)).items():
        counts = sorted({i[2] for i in items})
        for tries in counts:
            some = [i for i in items if i[2] == tries]
            for i in some:
                for f in (i[3], i[4], *i[6:]):
                    assert (ROOT / f).exists(), f
            w, h = (1024, 1024) if kind == "portraits" else (1792, 1024)
            name = f"ryo-art-{n}-{kind}" + (f"-x{tries}" if tries != counts[0] else "")  # one batch file for each number of tries
            b = {"name": f"last-fare/{name}", "workflow": f"studio/workflows/minimax-h3-character-swap{'-3img' if kind == 'three' else ''}.api.json", "note": "Ryo's artwork.", "batches_per_cell": tries, "batch_size": 1, "steps": 6,
                 "sampler": "euler", "scheduler": "simple", "width": w, "height": h, "seed_base": 20270500 + n, "same_seeds": False, "prefix": "", "negative": "", "front": True,
                 "models": {f"r{n}{k}": {"ckpt": "-", "cfg": 1.0, "label": f"r{n}{k}", "char_lora_strength": v} for k, v in ({"": 0.0, "swap": .8} if kind == "guide" else {"swap": .8} if kind == "swap" else {"": 0.0}).items()},
                 "concepts": {i[0]: {"title": i[1], "reference": i[3], "reference2": i[4], **({"reference3": i[6]} if len(i) > 6 else {}), "text": i[5]} for i in some}}
            (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(b, indent=1) + "\n", "utf-8", newline="\n")
            total += tries * len(some)
            print(name, len(some), "x", tries)
    print("round", n, total, "pictures")


if __name__ == "__main__":
    main()
