"""Dalva learns the Hadouken, in the manner of Kurosawa (Marco, 2026-12-29): black and white, one colour, under a minute.
Continuity is the rule of this film: the last picture of each clip is the first picture of the next, in one place with one light. The camera moves round them.

Usage: python -X utf8 studio/scripts/ryo-kurosawa.py first          batch for link 0, which all the others are drawn from (Marco's pick or mine goes to K/0.png)
       python -X utf8 studio/scripts/ryo-kurosawa.py links <round> [link ...]   batch for links 1 to 8, or some of them
       python -X utf8 studio/scripts/ryo-kurosawa.py jobs           writes film/in/*.png, film/<clip>-s1.json and film/next-<clip>
       python -X utf8 studio/scripts/ryo-kurosawa.py join           joins take/<clip>/s1.mp4, her inner vision and the sound into film/kurosawa.mp4
Links are in outputs/last-fare/ryo-kurosawa/K/<n>.png. film-run.sh reads next-<clip> and puts the real last frame of a take where the next clip begins.
"""
import json
import sys
import wave
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

film = import_module("ryo-film")
art = import_module("ryo-art")
ROOT, W, H = film.ROOT, film.W, film.H
OUT = ROOT / "studio/outputs/last-fare/ryo-kurosawa"
REL, SEED = "studio/outputs/last-fare/ryo-kurosawa/", 20261230
FIGHT, HANDS, DALVA = art.FIGHT, art.HANDS, art.DALVA

HE = ("The man is the man of <Picture {m}>: Japanese, about fifty, lean and wiry, narrow shoulders, small black moustache, messy black hair, a white cotton towel band round his forehead knotted at the back with two long ends, white sleeveless undershirt, "
      "black sash, wide off-white linen trousers, white wraps on his wrists, bare feet. ")
SHE = ("The woman is the woman of <Picture {w}>, the same face: black 1950s waves, peaked cap with a black visor, fitted jacket with brass buttons, white collar, long dark trousers, black gloves. ")
SIZE = "They are both of normal human size, she a little taller than he. Exactly two people, nobody else. "
PAINT = ("A black and white film still, painted like a 1950s pulp magazine cover in black, white and grey gouache: visible brushwork, deep blacks, hard lamplight, long shadows, rain falling in the dark behind the open gate and windows. "
         "Not a photograph, no comic-book lines. No letters, no signature, no frame. ")
GREY = PAINT + "No colour at all, only black, white and grey."
BLUE = PAINT + "Everything is black, white and grey except one thing: the ball of light and its glow are a brilliant electric blue, the only colour in the picture."
SAME = ("The same night, the same moment, the same warehouse and the same two people as in <Picture 1>: same clothes, same faces, same two hanging tin lamps, same plank floor. But the camera has moved to a completely new place: ")

LINKS = {
    0: ("They face each other", GREY, "A low, wide film shot inside the warehouse of <Picture 1>, camera near the floor, the gate and the high windows behind them. The woman stands at the left and the man at the right, three steps apart, whole bodies, turned to each other, "
        "arms hanging, very still, like two fighters before a duel."),
    1: ("He shows her the move", GREY, "it stands behind the woman and looks past her shoulder at the man. At the left edge, very near and dark and out of focus, her cap, hair and shoulder seen from behind. The man, three steps away, faces us and her: in a deep lunge he pushes both open palms straight at us, wrists together, "
        "the big palms near the camera, strongly foreshortened, his calm face above them. His hands are empty, no light. Behind him only the long dark side wall of the hall: bricks, stacked crates, iron pillars, a lamp. The gate and the windows are not in the picture."),
    2: ("She copies it: nothing", GREY, "it stands behind the man and looks past his shoulder at the woman. At the right edge, very near and dark and out of focus, his headband with its hanging ends and his bare shoulder seen from behind. The woman, three steps away, faces us and him: in a deep lunge she pushes both open gloved palms "
        "straight at us, wrists together, strongly foreshortened, and looks at her empty hands with a disappointed frown. No light at all. Behind her only the other long dark side wall of the hall: bricks, barrels, ropes, wooden beams, a lamp. The gate and the windows are not in the picture."),
    3: ("She gathers", GREY, "it is low beside the woman's hip and looks up along her body. In the near foreground, very large and sharp, her two open black-gloved hands, one above the other with the palms facing each other as if holding a ball, a tiny weak white spark between them. Above and behind them her face looks down at the spark, "
        "tense, under the visor; above her the roof beams and one tin lamp. The man is not in the picture."),
    4: ("Her eyes", GREY, "an extreme close-up of the woman's face, very wide picture: only her eyes, eyebrows, the black visor of her cap above them and a strand of hair. She looks straight at us, hurt and resolved. Human dark eyes with a small highlight. The background is black."),
    5: ("The light answers", BLUE, "it lies on the floor in front of the woman and looks steeply up at her, roof beams and a lamp high above her. She leans forward in a wide stance. Both her gloved hands are together at her hip at the left side of the picture, one above the other with the palms facing each other, as at the left of <Picture 2>, and between "
        "the two palms burns one strong ball of electric blue light that lights her jacket, chin and visor from below. Her teeth are clenched. The man stands behind her at the right, smaller, astonished."),
    6: ("The Hadouken", BLUE, "it is straight in front of her, low, and she throws at us. Her arms are stretched towards the camera with both open gloved palms side by side, wrists together, as at the right of <Picture 2>, strongly foreshortened, the palms huge and near. In front of her palms one enormous blazing ball of electric blue light flies at us, "
        "so near that it is cut by the lower edge of the picture. Above it her shouting face under the cap. Blue light on everything near. Far behind her at the right, small, the man shields his eyes with one arm."),
    7: ("Silence", GREY, "it hangs high under the roof beside a tin lamp and looks steeply down on the big empty plank floor. Far below, small, the woman stands with her arms lowered, thin steam rising from her gloves; two steps from her the man stands and looks at her. Their long shadows cross the floor."),
    8: ("His face", GREY, "it looks over the shoulder of the woman, who is a dark blurred shape at the left edge seen from behind. The man's face and shoulders are close to us and sharp, turned to her, moved, serious, mouth closed, eyes on hers. Behind him, out of focus, the gate with rain and a lamp."),
}

LOOK = ("A painted 1950s pulp picture in black and white comes to life: grey gouache brushstrokes, deep blacks, hard lamplight, rain outside. Painted look throughout, no photorealism, no text. One unbroken shot, no cuts, no fade. "
        "The camera really travels through the three-dimensional room, with strong parallax between near and far things. The two people keep their faces, clothes and natural size all the time, the light of the lamps never changes, and nobody else appears. ")
MAN = "The man: Japanese, about fifty, lean, moustache, white headband, white tank top. "
WOMAN = "The woman: black wavy hair, peaked cap, fitted jacket, dark trousers, black gloves. "
NOLIGHT = "No light comes out of the hands. "
HOLD = "The hands follow the first and the last picture exactly, five fingers on each hand. "
THRUST = "both arms stretched, the wrists touching, both palms open, the upper hand with its fingers up and the lower hand with its fingers down"
CLIPS = {
    "c1": ("He shows her the move", "It starts far away on the whole big hall, glides forward across the floor and swings round behind the woman's shoulder, until it looks past her at the man, close.",
           MAN + WOMAN + "For a moment both stand motionless. Then the woman lowers her fists. The man turns to her, draws both hands back to his hip and slowly pushes them forward to show her: " + THRUST + ". " + HOLD + NOLIGHT, "Rain on a roof. Bare feet on planks, one strong breath out." + film.HUSH),
    "c2": ("She copies it: nothing", "It circles in one smooth half turn round the two, past the lamps and pillars, from behind her shoulder to behind his, and looks past him at her.",
           MAN + WOMAN + "The man lowers his arms and stands still. The woman steps into the same lunge and pushes her gloved hands forward like him: " + THRUST + ". Nothing happens. She looks at her empty hands and says one word in Brazilian Portuguese, dry and low, almost to herself: <d>[Portuguese] Nada.</d> " + HOLD + NOLIGHT,
           "Rain on a roof, a step on planks. Her voice is quiet and close, warm and slightly husky. No other word, no other voice. No music."),
    "c3": ("She gathers", "It moves past the man's shoulder, leaves him behind out of the picture, sinks low and comes closer to her, looking up.",
           WOMAN + "She breathes in, turns her body and draws both hands back beside her ribs, one above the other, the palms facing each other as if holding a ball. A tiny white spark flickers between them. " + HOLD, "Rain. A slow breath in, leather gloves creaking, a faint crackle." + film.HUSH),
    "c4": ("Her eyes", "It rises and flies slowly and steadily towards her face, until only her eyes are left.",
           WOMAN + "She turns her face to us. The spark goes out. Her eyes look straight at us.", "The rain grows slowly quieter until it is almost silent. Her breath." + film.HUSH),
    "c5": ("The light answers", "It flies backwards from her eyes in one smooth move and sinks low, until she stands before us in the hall.",
           WOMAN + "Her eyes harden. She stands in a wide stance, both hands beside her ribs at the left, one above the other, and between the palms a ball of electric blue light grows, small at first, then strong, and lights her from the side. It is the only colour. The man stands behind her at the right and watches. " + HOLD,
           "Silence, then a low electric hum that rises." + film.HUSH),
    "c6": ("The Hadouken", "It circles quickly round her to her side as she throws, so that the man behind her slides to the left and far into the depth, and shakes once at the blast.",
           WOMAN + "She turns, steps forward and thrusts the ball away with a shout: " + THRUST + ". The blue light blazes up in front of her palms and throws hard rays. Far behind her the man lifts his arms before his eyes. " + HOLD,
           "The hum peaks, the woman's short fierce shout, <d>[Japanese] ハッ!</d>, and one deep blast that echoes in the hall. No other words. No music."),
    "c7": ("Silence", "It is thrown back and rises in one long crane move up under the roof, until it looks steeply down at the two in the big empty hall.",
           MAN + WOMAN + "The blue light goes out and only black and white is left. She lowers her arms slowly, thin steam rises from her gloves. The man lets his arms sink, walks a few steps towards her and stops. The lamp sways.",
           "The echo of the blast dies away. Then only soft rain, slow bare steps on planks, and a lamp creaking." + film.HUSH),
    "c8": ("Ryo speaks", "It sinks from the roof in a slow curve down behind the woman's shoulder and settles close on the man's face.",
           MAN + "The man looks at the woman for a long moment and then says quietly, once: <d>[Japanese] クアレンタ… エウ・エラ・ウン・デーレス。</d> His lips move with the words, then his mouth closes. The speaker is a native Japanese man from Osaka, fifty years old, who learned Portuguese late: "
           "a slightly hoarse, dry tenor voice, not deep, with Japanese rhythm, every syllable short and equally long, flat intonation, clipped at the end. Never an American or Brazilian voice; dignified, never comic.",
           "Soft rain. His voice is clear and close. No other voice. No music."),
}


def batch(name, items, tries, seed, model="link"):
    flow = json.loads((ROOT / "studio/workflows/minimax-h3-character-swap-3img.api.json").read_text("utf8"))
    del flow["11"]                          # without the character swap LoRA
    flow["7"]["inputs"]["model"] = ["1", 0]
    (ROOT / "studio/workflows/minimax-h3-image-edit-3img.api.json").write_text(json.dumps(flow, indent=2) + "\n", "utf8", newline="\n")
    b = {"name": f"last-fare/{name}", "workflow": "studio/workflows/minimax-h3-image-edit-3img.api.json", "note": "Kurosawa film: the pictures that link the clips.", "batches_per_cell": tries, "batch_size": 1, "steps": 6, "sampler": "euler", "scheduler": "simple",
         "width": 1792, "height": 1024, "seed_base": seed, "same_seeds": False, "prefix": "", "negative": "", "front": True, "models": {model: {"ckpt": "-", "cfg": 1.0, "label": model}}, "concepts": items}
    (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")
    print(name, len(items), "x", tries)


def first():
    (OUT / "K").mkdir(parents=True, exist_ok=True)
    Image.open(ROOT / "studio/characters/ryo/art/warehouse.png").convert("L").convert("RGB").save(OUT / "room.png")
    t, paint, text = LINKS[0]
    batch("ryo-kurosawa-0", {"k0": {"title": "Link 0: " + t, "reference": REL + "room.png", "reference2": FIGHT, "reference3": DALVA, "text": text + " " + HE.format(m=2) + SHE.format(w=3) + SIZE + paint}}, 5, SEED)


def links(only=None, name="ryo-kurosawa-1", seed=SEED + 100, model="link"):
    items = {f"k{n}": {"title": f"Link {n}: {t}", "reference": REL + "K/0.png", "reference2": HANDS if n in (5, 6) else FIGHT, "reference3": DALVA, "text": SAME + text + " " + (HE.format(m=1 if n in (5, 6) else 2) if n not in (3, 4) else "") + SHE.format(w=3) + (SIZE if n not in (3, 4) else "") + paint}
             for n, (t, paint, text) in LINKS.items() if n and (not only or n in only)}
    batch(name, items, 4, seed, model)


def again():
    """Round 3: her eyes without the room showing through, the strong light drawn from link 3 itself, and Ryo on his own side at the throw."""
    links({6}, "ryo-kurosawa-3", SEED + 300, "round3")
    f = ROOT / "studio/batches/ryo-kurosawa-3.json"
    b = json.loads(f.read_text("utf8"))
    face = "studio/characters/nina/sheet/face-wary.png"
    b["concepts"]["k4"] = {"title": "Link 4: Her eyes", "reference": face, "reference2": REL + "K/3.png", "reference3": DALVA, "text": "An extreme close-up of the face of the woman of <Picture 1>, very wide picture: only her two eyes, her arched black eyebrows, the bridge of her nose, "
                           "the edge of the black visor above and black waves of hair at both sides. She looks straight at us, hurt and resolved, brows a little drawn together. Normal human dark eyes, each with one small highlight. Only her face is in the picture: no lamps, no room, no second person. Painted like <Picture 2>. " + GREY}
    b["concepts"]["k5"] = {"title": "Link 5: The light answers", "reference": REL + "K/3.png", "reference2": FIGHT, "reference3": DALVA, "text": "Keep <Picture 1>: the same woman, the same low camera looking up at her, the same gloves, roof beams, lamp and gate. Only this changes: between her two open hands now burns one strong round ball of electric blue light, as big as "
                           "her head; it lights her gloves, jacket, chin and visor blue from below; her teeth are clenched and her eyes are hard and determined. " + BLUE}
    f.write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")


def hands():
    """Round 4 (Marco: "make sure the hadouken looks like a hadouken, the hands position is tricky"): the pose is copied from our approved Hadouken pictures, never told in words alone."""
    art_, g = ROOT / "studio/characters/ryo/art", OUT / "guide"
    g.mkdir(exist_ok=True)
    grey = lambda im: im.convert("L").convert("RGB")
    ball = Image.open(art_ / "super-ball.png").convert("RGB")
    ball.save(g / "throw.png")
    grey(ball.transpose(Image.FLIP_LEFT_RIGHT)).save(g / "throw-left.png")
    sheet = Image.open(ROOT / HANDS).convert("RGB")                      # its left third: both hands drawn back
    grey(sheet.crop((0, 90, 640, 456)).resize((1792, 1024), Image.LANCZOS)).save(g / "gather.png")
    sheet.crop((640, 0, 1260, 768)).save(g / "hands.png")                # its middle: both hands pushed forward
    G, K2 = REL + "guide/", "studio/outputs/last-fare/ryo-kurosawa-2/round2/"
    how = ("The hands are the most important thing in the picture, the classic Hadouken: both arms stretched forward, the two wrists touching each other, both palms open towards the target; the upper hand has its fingers pointing UP, the lower hand is turned over and has its fingers pointing DOWN, "
           "so that the two hands open like a flower. ")
    room = "The place is the warehouse of <Picture 2>, seen from another side: only its long dark brick side wall with crates, iron pillars, roof beams and one hanging tin lamp, no gate. "
    her = SHE.format(w=3) + "Her cap is on, black gloves on both hands. "
    items = {
        "k1": ("He shows her the move", K2 + "k1/k1_00001_.png", G + "hands.png", FIGHT, "Keep <Picture 1> exactly: the same camera, the woman's dark shoulder at the left, the man, his face, stance, the wall, the lamps. Only his hands change, to the pose of the hands of <Picture 2>, seen from the front. " + how + "No light. " + GREY),
        "k1side": ("He shows her the move, from the side", G + "throw-left.png", REL + "K/0.png", DALVA, "Keep the man of <Picture 1> with his exact pose, arms and hands, and the camera. There is no ball of light, no rays and no glow at all: his hands are empty, his mouth is closed and his face calm. " + how + room + "At the left, three steps in front of him, stands the woman and watches his hands. " + SHE.format(w=3) + GREY),
        "k2": ("She copies it: nothing", K2 + "k2/k2_00003_.png", G + "hands.png", DALVA, "Keep <Picture 1> exactly: the same camera, the man's dark shoulder and headband at the right, the woman, her cap, stance, the floor, the lamps. Only her gloved hands change, to the pose of the hands of <Picture 2>. " + how + "No light. She looks at her empty hands, disappointed. " + GREY),
        "k3": ("She gathers", G + "gather.png", REL + "K/3.png", DALVA, "Replace the man of <Picture 1> with the woman of <Picture 3>. Keep the exact pose, the arms and the hands of <Picture 1>: body leaning forward, both hands drawn back beside her body at the left, one above the other, the palms facing each other with a space between them as if holding a ball. "
               "A tiny weak white spark in that space. " + her + "The camera is low and close and looks up a little. Behind her the dark warehouse of <Picture 2> with roof beams, a brick wall and one tin lamp. She is alone. " + GREY),
        "k6": ("The Hadouken", G + "throw.png", REL + "K/0.png", DALVA, "Replace the man of <Picture 1> with the woman of <Picture 3>. Keep the camera, the exact pose, both arms, both hands and the ball of light of <Picture 1>. " + how + "The ball blazes in front of the palms. She shouts. " + her + room + "Far behind her at the left, small, the man of <Picture 2> shields his eyes with one arm. " + BLUE),
    }
    batch("ryo-kurosawa-4", {k: {"title": f"Link {k[1]}: {t}", "reference": a, "reference2": b, "reference3": c, "text": x} for k, (t, a, b, c, x) in items.items()}, 4, SEED + 400, "round4")


def gather(n):
    """Rounds 6 and 7: both hands drawn back at the hip, copied from the approved sheet; then the same picture with the strong light."""
    hold = "Both hands are drawn back beside her body at the left of the picture, at the height of her ribs, one hand above the other, the palms facing each other with a space between them, fingers spread, as if holding a ball. "
    if n == 6:
        it = {"title": "Link 3: She gathers", "reference": REL + "guide/gather.png", "reference2": REL + "room.png", "reference3": DALVA, "text": "Replace the man of <Picture 1> with the woman of <Picture 3>. Keep the exact pose of <Picture 1>: the body, the head turned to the right, both arms and above all both hands. " + hold
              + "Between the palms only one tiny weak white spark. " + SHE.format(w=3) + "Black gloves on both hands. The camera is low and looks up a little. Behind her the dark warehouse of <Picture 2>: brick side wall, iron pillar, roof beams, one tin lamp. She is alone in the picture, her face tense and concentrated. " + GREY}
    else:
        it = {"title": "Link 5: The light answers", "reference": REL + "K/3.png", "reference2": REL + "guide/hands.png", "reference3": DALVA, "text": "Keep <Picture 1> exactly: the same woman, pose, arms, hands, gloves, camera, wall and lamp. Only this changes: between her two palms now burns one strong round ball of electric blue light, as big as her head; "
              "it lights her gloves, jacket, chin and visor blue from the side; her teeth are clenched and her eyes hard and determined. " + BLUE}
    batch(f"ryo-kurosawa-{n}", {"k3" if n == 6 else "k5": it}, 4, SEED + 100 * n, f"round{n}")


def more():
    """Rounds 8 and 9 (Marco, 2026-12-29: "her eyes could start open, but then get strained", "the hadouken should take her body back too, it needs to shoot forward too").
    Guides: her open eyes and the burst are pictures of the film; the recoil is the game's own throw leaning back; the front view has the hands of link 1."""
    fj, g = import_module("film-join"), OUT / "guide"
    G = REL + "guide/"
    v = fj.read(str(OUT / "take/c4/s1.mp4"), 0)[0]
    Image.fromarray(only_blue(np.asarray(v[-1]), False)).save(g / "eyes-open.png")
    v = fj.read(str(OUT / "take/c6/s1.mp4"), 0)[0]
    Image.fromarray(only_blue(np.asarray(v[86]), True)).save(g / "burst.png")
    w, h = 1792, 1024
    im = Image.new("RGB", (w, h), (26, 26, 26))
    d = ImageDraw.Draw(im)
    for y in range(700, h):
        d.line([(0, y), (w, y)], fill=(int(30 + (y - 700) * .16),) * 3)
    for x in range(-1500, 3300, 150):
        d.line([(w / 2 + (x - w / 2) * .45, 700), (x, h)], fill=(22, 22, 22), width=4)
    she = ink([e for e in moves("dalva")[0] if e[0] <= 22][-1][1])
    she = she.resize((round(she.width * 640 / she.height), 640), Image.LANCZOS).rotate(9, Image.BICUBIC, expand=True)
    x0, y0 = 230, 950 - she.height
    im.paste(she, (x0, y0), she.getchannel("A"))
    a, (Y, X) = np.asarray(im, np.float32), np.mgrid[0:h, 0:w].astype(np.float32)
    hx, hy, bx = x0 + she.width - 10, y0 + she.height * .33, 1560
    far = np.clip((X - hx) / (bx - hx), 0, 1)
    trail = np.exp(-((Y - hy + 10 * far) / (14 + 60 * far)) ** 2) * np.clip((X - hx) / 200, 0, 1) * (X < bx)
    r = np.hypot(X - bx, Y - hy + 10)
    a = a + trail[..., None] * np.array([27, 126, 230]) + np.exp(-r / 220)[..., None] * np.array([8, 88, 204]) + np.exp(-(r / 120) ** 4)[..., None] * np.array([230, 245, 255])
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(g / "recoil.png")
    src = Image.open(OUT / "K/1.png").convert("RGB")
    c = src.crop((round(.33 * src.width), 0, round(.76 * src.width), src.height))
    c = c.resize((1024, round(c.height * 1024 / c.width)), Image.LANCZOS)
    f = Image.new("RGB", (1024, 1792), (12, 12, 12))
    f.paste(c, (0, 1792 - c.height - 60))
    f.save(g / "front.png")
    batch("ryo-kurosawa-8", {
        "eyes": {"title": "New: her eyes, strained", "reference": G + "eyes-open.png", "reference2": "studio/characters/nina/sheet/face-wary.png", "reference3": DALVA, "text": "Keep <Picture 1>: the same extreme close-up, the same framing, the same two eyes in the same places, the same visor, eyebrows, black hair, light and brushwork. Only her expression changes: "
                 "she is under great strain, anger and pain held back. The eyelids are pressed half together, the lower lids pushed up and tight, the eyebrows drawn hard down and together with two deep folds between them, fine creases under the eyes, the eyes wet and shining, one tear standing at the edge of one lower lid. She still looks straight at us. " + GREY},
        "recoil": {"title": "New: the throw pushes her back", "reference": G + "recoil.png", "reference2": G + "burst.png", "reference3": DALVA, "text": "Repaint <Picture 1> as a painted film still in the place and style of <Picture 2>. Keep the camera and the composition of <Picture 1>: the whole woman at the left, from cap to shoes, seen from the side, and far away at the right the ball of light. "
                   "She has just thrown the ball and its force pushes her backwards: her body leans back, both feet slide backwards over the planks and leave two streaks of dust, her knees are bent, her jacket and her black hair are blown back. Both arms are still stretched forward, wrists together, palms open to the right, the upper hand with its fingers up and the lower hand with its fingers down, exactly as in <Picture 1>. "
                   "Her hands are empty. The ball of electric blue light flies away at the far right and leaves a long straight blue trail through the air. " + SHE.format(w=3) + "Behind her the long dark brick wall with pillars, crates, a window and one hanging tin lamp of <Picture 2>. She is alone in the picture. " + BLUE},
    }, 4, SEED + 800, "round8")
    batch("ryo-kurosawa-9", {
        "front": {"title": "New: the throw from the front (tall)", "reference": G + "front.png", "reference2": REL + "K/0.png", "reference3": DALVA, "text": "A tall upright picture. Replace the man of <Picture 1> with the woman of <Picture 3>: she faces us, and pushes both open hands straight at the camera, with the exact pose, stance and hands of <Picture 1>: wrists together, both palms open to us, the upper hand with its fingers pointing up, the lower hand with its fingers pointing down, "
                  "the hands large and near, strongly foreshortened. Between her palms and us blazes a round ball of electric blue light, as big as her head, that lights her gloves, jacket and face blue from the front. She shouts, eyes hard. " + SHE.format(w=3) + "The camera is low in the middle of the hall and looks up at her. Behind her the big warehouse of <Picture 2>: the open gate with rain, high windows, roof beams above, planks below. She is alone in the picture. " + BLUE},
    }, 4, SEED + 900, "round9")
    p = ROOT / "studio/batches/ryo-kurosawa-9.json"
    b = json.loads(p.read_text("utf8"))
    b["width"], b["height"] = 1024, 1792
    p.write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")


def more_picks():
    """The pictures chosen from rounds 8 and 9, and round a: the front view again, because its ball was behind her hands"""
    lf, g = OUT.parent, OUT / "guide"
    old = Image.open(g / "eyes-open.png").convert("L").resize((1792, 1024), Image.LANCZOS)
    new = Image.open(lf / "ryo-kurosawa-8/round8/eyes/eyes_00003_.png").convert("L")
    m = Image.new("L", old.size)                                              # only the face is taken: rain and houses had come into the cap and the hair
    ImageDraw.Draw(m).polygon([(int(x * 1792), int(y * 1024)) for x, y in ((.09, .42), (.30, .34), (.52, .33), (.80, .30), (.93, .52), (.93, 1.1), (.10, 1.1), (.07, .70))], fill=255)
    Image.composite(new, old, m.filter(ImageFilter.GaussianBlur(28))).convert("RGB").save(OUT / "K/eyes.png")
    Image.open(lf / "ryo-kurosawa-8/round8/recoil/recoil_00003_.png").convert("RGB").save(OUT / "K/recoil.png")
    f = Image.open(lf / "ryo-kurosawa-9/round9/front/front_00001_.png").convert("L")
    w, h = f.size
    d = ImageDraw.Draw(f)
    d.ellipse([.44 * w - .115 * w, .425 * h - .115 * w, .44 * w + .115 * w, .425 * h + .115 * w], fill=70)
    a, (Y, X) = np.repeat(np.asarray(f, np.float32)[..., None], 3, 2), np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot(X - .30 * w, Y - .525 * h) / w
    ball, glow = np.exp(-(r / .125) ** 6)[..., None], np.exp(-r / .16)[..., None]
    a = a * (1 - ball) + np.array([235, 248, 255]) * ball + glow * np.array([0, 90, 230])
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(g / "front-ball.png")
    batch("ryo-kurosawa-a", {"front": {"title": "New: the throw from the front, the ball before her hands (tall)", "reference": REL + "guide/front-ball.png", "reference2": REL + "K/0.png", "reference3": DALVA,
                             "text": "Keep <Picture 1>: the same woman, face, shout, pose, camera, room, floor and the same two black-gloved hands with the palms open to us, the upper hand with its fingers up, the lower hand with its fingers down. There is exactly one ball of electric blue light and it is in the very foreground, nearer to us than her hands, where it is in <Picture 1>: it floats in front of her two palms "
                                     "and hides the place where her wrists meet; her fingers spread out behind it, above and below. It lights her gloves, jacket and face blue from the front. Behind her hands there is no second light, only her arms and her jacket with lapels, collar and brass buttons. " + SHE.format(w=3) + BLUE}}, 4, SEED + 1000, "round10")
    p = ROOT / "studio/batches/ryo-kurosawa-a.json"
    b = json.loads(p.read_text("utf8"))
    b["width"], b["height"] = 1024, 1792
    p.write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")


def more_jobs():
    """The clips of rounds 8 and 9, each between two pictures. n4: he asks whether she feels anger, before the flashback (Marco: "sente raiva?")."""
    base = json.loads((ROOT / "studio/workflows/minimax-h3-fl2v-headlights.api.json").read_text("utf8"))
    still = "The camera does not move at all. "
    clips = {
        "n1": ("Ryo asks", (W, H), "K/8.png", "K/8.png", still, MAN + "The man looks calmly and closely at the woman. After one second he asks her quietly, once: <d>[Japanese] センチ・ハイヴァ？</d> His lips move with the words, then his mouth closes and he waits for her answer, eyes on her. The speaker is a native Japanese man from Osaka, fifty years old, who learned Portuguese late: "
               "a slightly hoarse, dry tenor voice, not deep, with Japanese rhythm, every syllable short and equally long, rising a little at the end as a question. Never an American or Brazilian voice; dignified, never comic.", "Quiet room. His voice is clear and close. No other voice. No music."),
        "n2": ("Her eyes, open to strained", (W, H), "guide/eyes-open.png", "K/eyes.png", still, "An extreme close-up of a woman's eyes. At first they are open and calm. Then something hurts her: a small twitch, the eyelids tighten little by little, the eyebrows press down and together, folds appear between them, the eyes grow wet and tremble with held-back anger. She does not blink more than once and keeps looking straight at us.", "One held breath, trembling." + film.HUSH),
        "n3": ("The throw pushes her back", (W, H), "guide/burst.png", "K/recoil.png", "It pulls back quickly and slides along beside the flying ball, until the whole woman is seen from cap to shoes at the left and the ball far away at the right. ", WOMAN + "The ball of blue light bursts out of her hands and shoots away to the right like a cannon shot, very fast, with a long blue trail. The recoil hits her at the same moment: her whole body is thrown backwards, "
               "both feet slide back over the planks and throw up dust, her knees bend, her jacket and hair fly back, and she fights to stay on her feet with both arms still stretched forward. " + HOLD, "One deep cannon-like blast, a roar that flies away to the right, shoes scraping over planks." + film.HUSH),
        "n5": ("The throw from the front", (768, 1344), "K/front.png", "K/front-last.png", "It stands low in front of her and is hit by the ball. ", WOMAN + "She thrusts both palms at us and the ball of blue light shoots straight at the camera, growing very fast, until its white and blue glare fills the whole picture. Behind it the recoil throws her backwards, away from us: her feet slide back over the planks, her jacket and hair fly, she grows smaller. " + HOLD,
               "One deep blast and a roar that rushes at us." + film.HUSH),
    }
    pick = OUT.parent / "ryo-kurosawa-a/round10/front/front_00004_.png"
    if pick.exists():
        Image.open(pick).convert("RGB").save(OUT / "K/front.png")
    if (OUT / "K/front.png").exists():                                        # the ball reaches us: only its light is left
        Y, X = np.mgrid[0:1344, 0:768].astype(np.float32)
        r = np.hypot(X - 384, Y - 640)
        q = np.clip(r / 900, 0, 1)[..., None]
        Image.fromarray((np.array([255, 255, 255]) * (1 - q) ** 1.5 + np.array([20, 130, 255]) * (1 - (1 - q) ** 1.5)).clip(0, 255).astype(np.uint8)).save(OUT / "K/front-last.png")
    page = {}
    for i, (c, (title, size, a, b, move, picture, sound)) in enumerate(clips.items()):
        if not (OUT / a).exists() or not (OUT / b).exists():
            print("waits for its picture:", c)
            continue
        g = json.loads(json.dumps(base))
        for node, f, side in (("1", a, "first"), ("2", b, "last")):
            Image.open(OUT / f).convert("RGB").resize(size, Image.LANCZOS).save(OUT / f"film/in/kuro-{c}-{side}.png")
            g[node]["inputs"]["image"] = f"kuro-{c}-{side}.png"
        g["104"]["inputs"].update(width=size[0], height=size[1], length=film.FRAMES, prompt=f"Animate between the supplied first and last frames. {LOOK}\nCamera: {move}\n{picture}\n\nAudio: {sound} {film.DRY}")
        g["15"]["inputs"]["noise_seed"] = SEED + 40 + i
        g["92"]["inputs"]["filename_prefix"] = f"video/kuro-{c}"
        (OUT / f"film/{c}-s1.json").write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")
        page[c] = {"title": f"New clip: {title}", "reference": REL + b, "text": picture}
        print("ready:", c)
    f = ROOT / "studio/batches/ryo-kurosawa.json"
    d = json.loads(f.read_text("utf8"))
    d["concepts"] = {**{k: v for k, v in d["concepts"].items() if k != "whole"}, **page, "whole": d["concepts"]["whole"]}
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")


def size():
    """Round 5 (Marco: "aren't they too big for scenario?"): both game stances put into the room at the size measured from the barrels (a standing man is 330 pixels at y 930, as in ryo-art.placed)."""
    room, lf = Image.open(OUT / "room.png").convert("RGB"), OUT.parent
    for f, x, flip, tall in ((lf / "dalva-sprites/0-0.png", 690, False, 335), (lf / "ryo-build/best/0-0.png", 1110, True, 318)):
        im = Image.open(f).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
        im = im.resize((round(im.width * tall / im.height), tall), Image.LANCZOS)
        room.paste(im.convert("L").convert("RGB"), (x - im.width // 2, 930 - tall), im.getchannel("A"))
    room.save(OUT / "guide/room-two.png")
    text = ("Repaint <Picture 1> as one painting. Keep its camera, the whole warehouse, gate, windows, lamps, barrels and floor exactly, and keep the two people exactly where they are, in the same pose and at the same SMALL size: they are small in the big hall, much lower than the gate, about twice as high as a barrel. "
            "At the left the woman, at the right the man, both in a fighting guard, facing each other, very still. Lamplight falls on them and each has a long shadow on the floor. Rain falls outside the gate and the windows. ")
    batch("ryo-kurosawa-5", {"k0": {"title": "Link 0: They face each other", "reference": REL + "guide/room-two.png", "reference2": FIGHT, "reference3": DALVA, "text": text + HE.format(m=2) + SHE.format(w=3) + "Exactly two people. " + GREY}}, 4, SEED + 500, "round5")


def jobs():
    (OUT / "film/in").mkdir(parents=True, exist_ok=True)
    base = json.loads((ROOT / "studio/workflows/minimax-h3-fl2v-headlights.api.json").read_text("utf8"))
    names, page = list(CLIPS), {}
    for i, (c, (title, move, picture, sound)) in enumerate(CLIPS.items()):
        g = json.loads(json.dumps(base))
        for node, n, side in (("1", i, "first"), ("2", i + 1, "last")):
            if side == "last" or not i:     # the other first pictures come from the take before
                Image.open(OUT / f"K/{n}.png").convert("RGB").resize((W, H), Image.LANCZOS).save(OUT / f"film/in/kuro-{c}-{side}.png")
            g[node]["inputs"]["image"] = f"kuro-{c}-{side}.png"
        g["104"]["inputs"].update(width=W, height=H, length=film.FRAMES, prompt=f"Animate between the supplied first and last frames. {LOOK}\nCamera: {move}\n{picture}\n\nAudio: {sound} {film.DRY}")
        g["15"]["inputs"]["noise_seed"] = SEED + i
        g["92"]["inputs"]["filename_prefix"] = f"video/kuro-{c}"
        (OUT / f"film/{c}-s1.json").write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")
        if i + 1 < len(names):
            (OUT / f"film/next-{c}").write_text(f"kuro-{names[i + 1]}-first.png\n", "utf8", newline="\n")
        page[c] = {"title": f"Clip {c[1:]}: {title}", "reference": REL + f"K/{i + 1}.png", "text": picture}
    page["whole"] = {"title": "The whole film", "reference": REL + "K/6.png", "text": "-"}
    b = {"name": "last-fare/ryo-kurosawa", "note": "Dalva learns the Hadouken.", "batches_per_cell": 1, "batch_size": 1, "steps": 20, "sampler": "res_multistep", "scheduler": "simple", "width": W, "height": H, "seed_base": SEED, "prefix": "", "negative": "",
         "models": {"take": {"ckpt": "-", "cfg": 1.0, "label": "take"}}, "concepts": page}
    (ROOT / "studio/batches/ryo-kurosawa.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")
    print(len(CLIPS), "jobs")


# ---------------------------------------------------------------- her mind: old pictures of her, and the lesson in the game's own animations (Marco's idea)
LF = OUT.parent
GAME = Path("C:/Users/marco/pub/pulp-fight/game/chars")
FADE = 14


def moves(who):
    """The Hadouken of the game as [(tick, picture, axis, scale)]; both fighters have the same timing"""
    import re
    f, n = {"ryo": ("Ryo/Ryo.air", 1000), "dalva": ("Dalva/Anim.air", 1600)}[who]
    block = [b for b in re.split(r"\[Begin Action ", (GAME / f).read_text("latin-1"), flags=re.I) if b.startswith(f"{n}]")][0]
    rows = [tuple(int(v) for v in l.split(",")[:5]) for l in block.splitlines() if re.match(r"\s*\d+\s*,", l)]
    if who == "ryo":
        info = json.loads((LF / "ryo-build/frames.json").read_text())
        got = {(g, i): (Image.open(LF / f"ryo-build/best/{g}-{i}.png").convert("RGBA"), info[f"{g}-{i}"]["axis"], 1 / info[f"{g}-{i}"]["scale"]) for g, i, *_ in rows}
    else:
        raw = import_module("ryo-moves").ikemen_sff.read(GAME / "Dalva/Sprite.sff", {r[:2] for r in rows})
        got = {k: (im.convert("RGBA"), ax, .27027) for k, (im, ax) in raw.items()}
    out, t = [], 0
    for g, i, _, _, d in rows:
        out.append((t, *got[g, i]))
        t += d
    return out, t


def ink(im):
    """A sprite as an ink drawing: grey, hard"""
    a = np.asarray(im.convert("L")).astype(np.float32)
    a = np.clip((a - 40) * 1.25, 0, 255)
    return Image.merge("RGBA", (Image.fromarray(a.astype(np.uint8)),) * 3 + (im.getchannel("A"),))


def look(im, x, y, w):
    im = im.convert("L")
    h = w * im.width * H / W / im.height
    x, y = min(1 - w, max(0, x - w / 2)), min(1 - h, max(0, y - h / 2))
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x * im.width, y * im.height, (x + w) * im.width, (y + h) * im.height))).astype(np.float32)


PAST = {"desk": "nolora/reporter/reporter_00001_", "desk2": "v2-1250/reporter/reporter_00001_", "p0": "nolora/newspaper/newspaper_00001_", "p1": "nolora/newspaper/newspaper_00002_",
        "p3": "v2-1250/newspaper/newspaper_00002_", "letter": "v2-1250/home-loose/home-loose_00002_", "cell": "v2-1250/prison/prison_00001_", "street": "v2-1250/trench-rain/trench-rain_00001_"}
# Her flashback (Marco, 2026-12-29: "too short, more intense", "use prison"): (picture, frames, camera from, camera to, what happens).
# Camera: middle x, middle y, width, in parts of the picture. "slam": it hits the table; "flash": a flashbulb; "clang": the cell door.
# She wears skirts in these old pictures: the camera stays above her waist.
# "eyes": her own eyes, pictures from .. to of clip n2: calm at first, she remembers before she feels (Marco: "she needs to remember to feel").
MIND = [
    ("desk", 50, (.50, .42, .92), (.58, .36, .62), "keys"),
    ("desk", 18, (.40, .60, .34), (.42, .60, .28), "keys"),
    ("desk2", 20, (.66, .20, .40), (.66, .20, .32), "keys"),
    ("p0", 24, (.50, .30, .86), (.50, .30, .80), "slam"),
    ("p0", 11, (.745, .54, .26), (.745, .54, .22), "flash"),
    ("p0", 14, (.47, .44, .36), (.47, .42, .28), "slam"),
    ("eyes", 16, 24, 44, "eyes"),
    ("p3", 10, (.73, .47, .30), (.73, .47, .25), "flash"),
    ("p3", 13, (.46, .36, .66), (.46, .34, .58), "slam"),
    ("p3", 9, (.45, .36, .26), (.45, .36, .21), "flash"),
    ("p1", 11, (.46, .24, .70), (.46, .24, .62), "slam"),
    ("p1", 8, (.45, .42, .30), (.45, .42, .24), "flash"),
    ("eyes", 12, 60, 76, "eyes"),
    ("p0", 6, (.30, .76, .28), (.30, .76, .24), "flash"),
    ("p3", 6, (.42, .27, .44), (.42, .27, .40), "slam"),
    ("p0", 5, (.46, .40, .22), (.46, .40, .18), "flash"),
    ("p1", 5, (.50, .22, .40), (.50, .22, .36), "slam"),
    ("p3", 4, (.36, .78, .30), (.36, .78, .27), "flash"),
    ("p0", 4, (.42, .25, .40), (.42, .25, .37), "slam"),
    ("p1", 3, (.45, .42, .20), (.45, .42, .18), "flash"),
    ("p3", 3, (.45, .36, .17), (.45, .36, .15), "slam"),
    ("p0", 3, (.46, .37, .14), (.46, .37, .12), "flash"),
    ("letter", 46, (.50, .40, .70), (.54, .34, .50), "still"),
    ("eyes", 28, 92, 119, "eyes"),
    ("cell", 20, (.16, .16, .36), (.18, .18, .32), "clang"),
    ("cell", 66, (.47, .30, .62), (.50, .22, .28), "still"),
    ("street", 40, (.50, .27, .62), (.50, .20, .34), "rain"),
    ("him", 46, 0, 40, ""),
    ("try", 24, 0, 16, ""),
    ("p0", 4, (.42, .25, .40), (.42, .25, .37), "slam"),
    ("cell", 5, (.50, .21, .22), (.50, .21, .20), "flash"),
    ("p3", 4, (.45, .36, .20), (.45, .36, .18), "slam"),
    ("both", 26, 2, 22, ""),
    ("cell", 4, (.50, .21, .17), (.50, .21, .16), "slam"),
    ("both", 44, 4, 24, "last"),
    ("eyes", 40, 119, 0, "open"),                                              # back from the flashback: strained, and they open for the blue light
]


def eyes():
    """Clip n2, grey: her eyes from open to strained"""
    return [np.asarray(Image.fromarray(np.asarray(f)).convert("L")) for f in import_module("film-join").read(str(OUT / "take/n2/s1.mp4"), 0)[0]]


def opening(q):
    """The way back: she holds the strain a moment, then her eyes open"""
    q = np.clip((q - .3) / .7, 0, 1)
    return q * q * (3 - 2 * q)
OUTFADE = 5


def stage(him, her, back, t, who, q, close):
    """The game's drawings in ink, before a blurred front page. t: the tick of the move"""
    pic = Image.fromarray(np.clip(look(back, .42 + .05 * q, .5, .34) * .35 + 150, 0, 255).astype(np.uint8)).convert("RGB")
    floor, zoom = round(705 + 60 * close), 5.0 + .35 * q + 1.1 * close
    for m, x in ((him, {"him": 540, "both": 370}.get(who)), (her, {"try": 560, "both": 800 + 40 * close}.get(who))):
        if x is None:
            continue
        _, im, ax, s = [e for e in m if e[0] <= t][-1]
        z = zoom * s
        big = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
        a = big.getchannel("A")
        shade = a.resize((big.width, max(1, big.height // 7)))
        pic.paste((60, 60, 60), (round(x - ax[0] * z) + 20, floor - shade.height // 2), shade.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .5)))
        pic.paste(big, (round(x - ax[0] * z), round(floor - ax[1] * z)), a)
    return np.asarray(pic.convert("L")).astype(np.float32)


def mind():
    past = {k: Image.open(LF / f"last-fare-lora-test-3/{f}.png").convert("L") for k, f in PAST.items()}
    back = past["p0"].filter(ImageFilter.GaussianBlur(5))
    him, her = ([(t, ink(im), ax, s) for t, im, ax, s in moves(w)[0]] for w in ("ryo", "dalva"))
    r, out, her_eyes = np.random.default_rng(3), [], eyes()
    for name, n, a, b, what in MIND:
        for k in range(n):
            q = k / max(1, n - 1)
            if name == "eyes":
                f = her_eyes[round(a + (b - a) * (opening(q) if what == "open" else q))].astype(np.float32)
                if what == "open":
                    f = f + (255 - f) * max(0, 1 - (k + 1) / 9)              # out of the white
            elif name in ("him", "try", "both"):
                f = stage(him, her, back, min(b, a + k * 24 / 24 * (1.0 if name == "him" else 1.15)), name, q, 1.0 if what == "last" else .4 if name == "both" else 0)
                if what == "last" and k > n - 9:
                    f = f + (255 - f) * ((k - n + 9) / 8) ** 1.5                # it ends in white
            else:
                x, y, w = (i + (j - i) * (1 - (1 - q) ** 2 if what == "slam" else q) for i, j in zip(a, b))
                if what == "slam":                                          # it hits, and the picture shakes
                    w, d = w * (1 + .30 * np.exp(-k * 1.1)), .012 * np.exp(-k * .35) * w / .5
                    x, y = x + r.normal(0, d), y + r.normal(0, d)
                f = look(past[name], x, y, min(w, 1))
                if what != "still":
                    f = (f - 110) * 1.2 + 112
                if what == "flash":
                    f = f + 260 * np.exp(-k * .75)
                elif what == "slam" and k == 0:
                    f = 255 - f                                             # one picture in negative at the blow
            f = f + r.normal(0, 6, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
            out.append(np.clip(f, 0, 255).astype(np.uint8))
    return out


def spark():
    """Takes the white spark out of c3 and c4: the light may only come after the flashback (Marco: "the ball shows up before she has the flashback")"""
    fj, fp = import_module("film-join"), import_module("film-patch")
    v = list(fj.read(str(OUT / "take/c3/s1.mp4"), 0)[0]) + list(fj.read(str(OUT / "take/c4/s1.mp4"), 1)[0])
    got = {}
    for i, (c, m, _) in fp.cover(v, range(82, 160), 81, (535, 403), 195, 400).items():
        m = m * min(1, (160 - i) / 5)
        got[f"c3-{i}" if i < 124 else f"c4-{i - 124}"] = (np.asarray(v[i], np.float32) * (1 - m) + c * m).clip(0, 255).astype(np.uint8)
    np.savez(OUT / "film/no-spark.npz", **got)
    print(len(got), "pictures without the spark")


def only_blue(f, blue):
    """Black and white; the electric blue of the Hadouken is all that may keep its colour"""
    f = f.astype(np.float32)
    g = (f @ np.array([.30, .55, .15], np.float32))[..., None]
    if not blue:
        return np.repeat(g, 3, 2).clip(0, 255).astype(np.uint8)
    keep = np.clip((f[..., 2:] - f[..., :1] - 26) / 40, 0, 1)
    return (g + (f - g) * keep).clip(0, 255).astype(np.uint8)


def flute(m, secs, g=1.0):
    """A bamboo flute: breath first, then the note, and it sinks at the end"""
    n, r = int(secs * film_rate()), np.random.default_rng(int(m * 10))
    t = np.arange(n) / film_rate()
    f = 440 * 2 ** ((m - 69) / 12) * (1 - .03 * np.exp(-t * 14)) * (1 - .02 * np.clip((t - secs + .5) / .5, 0, 1)) * (1 + .006 * np.sin(t * 31) * np.clip(t - .5, 0, 1))
    a = 2 * np.pi * np.cumsum(f) / film_rate()
    air = import_module("ryo-kubrick").band(r.normal(0, 1, n), 440 * 2 ** ((m - 69) / 12) * .9, 440 * 2 ** ((m - 69) / 12) * 2.4)
    return g * (np.sin(a) + .22 * np.sin(2 * a) + .08 * np.sin(3 * a) + .5 * air * (.35 + np.exp(-t * 9))) * np.minimum(1, t / .09) * np.clip((secs - t) / .5, 0, 1) * .2


def film_rate():
    return import_module("film-join").RATE


TAKE = {}                  # another take of a clip: {"c3": 2}
# The model reaches a clip's last picture too early and holds it (Marco: "a pause with a still after hadouken, intentional?"): frames left out at the end
DROP = {"c1": 8, "c3": 24, "n1": 14, "c5": 20, "c6": 37, "n3": 69, "c7": 8}
SKIP = {"n1": 20, "c7": 74}  # and at the start; c7 starts where it looks down from the roof
ORDER = ["c1", "c2", "c3", "n1", "c4", "c5", "c6", "n3", "c7", "c8"]
WHITE, CLEAR = 8, 16        # frames in which the blast turns white at the end of n3, and in which c7 comes out of it (Marco: "a brief whiteout", "cut from white to the roof")
# The model plays a piano although it is told "no music" (Marco: "that piano is outrageous"). Of a clip's own sound only these moments are used:
# (from, to, how loud, clean) in seconds; clean: True takes the notes out with film-dry.py. All the rest is made here.
VOICE = {"c2": (3.75, 5.1, 1.6, False), "n1": (1.5, 4.6, 1.3, False), "c6": (3.08, 5.2, 1.0, False), "c6 ": (1.3, 2.42, 1.0, False), "c8": (1.12, 5.2, 1.8, False)}
# Dalva's Hadouken is Jaq's (Marco's wife), as recorded for the game on 2026-12-29 and never cut: "Ha" on her open mouth, "ken" on the blast.
JAQ, JAQ_AT = OUT.parents[1] / "pulp-fight/callouts/takes/dalva/1600-0.wav", 2.38       # seconds into c6
BALL = (.845, .44)          # where the ball hangs in n3
STAY = 40                  # frames the last picture stays, moving in slowly


RYO = [(91, 404), (98, 400), (110, 400), (118, 403), (123, 410), (123, 416), (133, 418), (142, 427), (155, 430), (166, 438), (171, 446), (166, 454), (152, 459), (131, 463), (127, 474), (121, 498), (120, 512), (126, 537), (140, 574),
       (146, 595), (147, 620), (149, 642), (151, 655), (146, 659), (150, 669), (166, 673), (165, 679), (140, 680), (128, 675), (127, 660), (119, 656), (118, 625), (115, 601), (94, 562), (72, 604), (62, 640), (59, 656), (51, 661), (50, 673), (45, 682),
       (28, 683), (26, 677), (37, 662), (30, 652), (32, 640), (37, 615), (45, 594), (51, 562), (56, 536), (63, 514), (62, 500), (59, 465), (62, 461), (46, 459), (36, 452), (34, 444), (42, 434), (60, 428), (82, 419), (90, 413)]


def stays(f):
    """n3: Ryo vanished when the camera drew back and the floor changed (Marco: "watch out that Ryo disappears from frame unexpectedly"). Cut from the last picture that has him, he goes on standing in the gate."""
    out, big = list(f), 4
    x0, y0, w, h = 10, 390, 180, 300
    m = Image.new("L", (w * big, h * big))
    ImageDraw.Draw(m).polygon([((x - x0) * big, (y - y0) * big) for x, y in RYO], fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    him = Image.fromarray(np.asarray(f[7])).crop((x0, y0, x0 + w, y0 + h))
    at = (7, 9, 11, 13, 15, 17)
    for i in range(9, len(f)):
        j = i if i > 16 else i - (i + 1) % 2                                 # the clip changes every second picture
        z, floor, x = (np.interp(j, at, v) for v in ((1, .93, .86, .80, .76, .74), (664, 630, 592, 559, 539, 528), (98, 95, 91, 87, 84, 82)))
        size = (round(w * z), round(h * z))
        a, p = m.resize(size, Image.LANCZOS), him.resize(size, Image.LANCZOS)
        im = Image.fromarray(np.asarray(f[i]).copy())
        left, top = round(x - (98 - x0) * z), round(floor + 17 - (680 - y0) * z)
        shade = a.resize((size[0], max(1, size[1] // 9))).filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * .6))
        im.paste((8, 8, 8), (left + 14, round(floor + 17) - shade.height // 2), shade)
        im.paste(p, (left, top), a)
        out[i] = np.asarray(im)
    return out


def burst(f, still=19, n=54):
    """n3: the clip moves for 0.8 s and then the ball hangs in the air. From there the camera slides on after it, so that she falls back on the screen, and the ball swells until its light fills everything."""
    r, out = np.random.default_rng(9), list(f)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    for i in range(still, n):
        q = (i - still) / (n - 1 - still)
        go = 1 - (1 - q) ** 1.6                                              # fast at first, as if the slide went on
        z, shake = 1 - .17 * go, 9 * np.exp(-(i - still) / 9) + 16 * max(0, q - .5)
        x, y = np.clip([W * (1 - z) * (.5 + .5 * go) + r.normal(0, shake), H * (1 - z) * .55 + r.normal(0, shake)], 0, [W * (1 - z), H * (1 - z)])
        g = np.asarray(Image.fromarray(np.asarray(f[i])).resize((W, H), Image.BICUBIC, box=(x, y, x + W * z, y + H * z))).astype(np.float32)
        bx, by = (BALL[0] * W - x) / z, (BALL[1] * H - y) / z
        size = 62 * np.exp(3.2 * max(0, q - .12) ** 1.25)
        d = np.hypot(X - bx, Y - by)
        core, halo = np.exp(-(d / size) ** 4), np.exp(-d / (size * 1.5)) * min(1, q * 3)
        g = g + halo[..., None] * np.array([20, 110, 255], np.float32)
        out[i] = (g * (1 - core[..., None]) + np.array([240, 250, 255], np.float32) * core[..., None]).clip(0, 255).astype(np.uint8)
    return out


def blast(f, first=76, n=20):
    """c6: the blast shakes the camera and flickers, instead of standing still"""
    r, out = np.random.default_rng(5), list(f)
    for k in range(n):
        g = out[first + k]
        m = 1.0 * np.exp(-k / 7) * (1 - k / n)
        x, y = r.normal(0, 15 * m, 2)
        z = 1 - .035 * m
        cx, cy = np.clip(W / 2 + x, W * z / 2, W - W * z / 2), np.clip(H / 2 + y, H * z / 2, H - H * z / 2)
        g = np.asarray(Image.fromarray(np.asarray(g)).resize((W, H), Image.BICUBIC, box=(cx - W * z / 2, cy - H * z / 2, cx + W * z / 2, cy + H * z / 2))).astype(np.float32)
        out[first + k] = (g * (1 + .35 * m * (1 if k % 4 < 2 else -.5))).clip(0, 255).astype(np.uint8)
    return out


def mind_sound(put, drum, breath, m, fps, rate, kub):
    """The sound of the flashback: typewriter, flashbulbs and blows that come faster, then nothing, the cell door, a heart, and the lesson"""
    r = np.random.default_rng(11)
    line = lambda secs: np.arange(int(secs * rate)) / rate

    def key(g):
        t = line(.07)
        return (kub.band(r.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t * 220) * 1.6 + np.sin(2 * np.pi * r.uniform(170, 230) * t) * np.exp(-t * 90) * .5) * g

    def bulb():
        t = line(.5)
        return kub.band(r.normal(0, 1, len(t)), 700, 9000) * (np.exp(-t * 70) * 1.5 + .22 * np.exp(-t * 9)) + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 40) * .6

    def door():
        t = line(3.2)
        ring = sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * d) * g for f, d, g in ((87, 2.2, 1), (141, 2.6, .8), (233, 3.4, .6), (377, 4.5, .5), (611, 6, .35), (988, 8, .25), (1597, 11, .18)))
        return (ring * .3 + kub.band(r.normal(0, 1, len(t)), 200, 5000) * np.exp(-t * 45) * .9) * np.minimum(1, t / .002)

    at, marks = m, []
    for name, n, a, b, what in MIND:
        marks.append((name, what, at, n / fps))
        at += n / fps
    keys = [e for e in marks if e[1] == "keys"]
    t, end = m + .35, keys[-1][2] + keys[-1][3]
    while t < end - .05:                                                  # she types, faster and faster
        q = (t - m) / (end - m)
        put(t, key(.22 + .16 * q), 1, .42 + .16 * r.random())
        t += (.17 - .10 * q) * r.uniform(.75, 1.3)
    blows = [e for e in marks if e[1] in ("slam", "flash")]
    first = [e for e in blows if e[2] < [x for x in marks if x[0] == "letter"][0][2]]
    for i, (_, what, s, _) in enumerate(first):
        q = i / len(first)
        drum(s, .75 + .35 * q, 33 + round(5 * q)) if what == "slam" else put(s, bulb(), .30 + .12 * q, r.uniform(.25, .75))
    a, b = first[0][2], first[-1][2] + first[-1][3]
    n = int((b - a) * rate)
    up = np.linspace(0, 1, n) ** 2.2
    f = 2 * np.pi * np.cumsum(180 * 2 ** (2.2 * np.linspace(0, 1, n) ** 1.5)) / rate
    put(a, (sum(np.sin(f * d) for d in (1, 1.06, 1.41, 1.5, 2.13)) / 5 + kub.band(r.normal(0, 1, n), 400, 5000) * .6) * up * np.minimum(1, np.arange(n)[::-1] / 200), .30)          # it climbs, and stops dead
    for name, what, s, d in marks:
        if name == "letter":
            put(s + .45, flute(69, 1.5), .5, .42)
        elif what == "clang":
            put(s, door(), .75), drum(s, .9, 31)
        elif name == "cell" and what == "still":
            put(s + 1.2, flute(70, 1.0), .42, .42), put(s + 2.1, flute(69, 1.4), .42, .42)
            for h in np.arange(.35, d + 1.2, .92):                         # her heart
                drum(s + h, .34, 30), drum(s + h + .24, .22, 28)
        elif what == "rain":
            n = int((d + .3) * rate)
            t = np.arange(n) / rate
            for side in (0, 1):
                w = kub.band(r.normal(0, 1, n), 500, 7000)
                put(s - .1, w / w.std() * np.clip(np.minimum(t / .25, (d + .3 - t) / .2), 0, 1), .05, side)
        elif name in ("him", "try", "both"):
            go = 12 if name == "him" else (12 - (0 if name == "try" else 2)) / 1.15
            go = go if what != "last" else (12 - 4) / 1.15
            drum(s, .45), drum(s + go / fps, 1.1 if what == "last" else .9), breath(s + go / fps - .05, .6, False, .45)
            if what == "last":
                drum(s + go / fps + .05, .9, 38)
    for _, what, s, _ in blows[len(first):]:
        drum(s, .8, 36), put(s, bulb(), .30)


def join():
    fj, kub = import_module("film-join"), import_module("ryo-kubrick")
    fps, rate = fj.FPS, fj.RATE
    frames, own, at = [], [], {}
    dark = np.load(OUT / "film/no-spark.npz")
    for c in ORDER:
        skip = SKIP.get(c, 1 if frames and c != "c5" else 0)                 # a clip repeats the last picture of the one before
        f, snd = fj.read(str(OUT / f"take/{c}/s{TAKE.get(c, 1)}.mp4"), skip)
        if c == "c6":
            f = blast(f)
        elif c == "n3":
            f = burst(stays(f))
        n = len(f) - DROP.get(c, 0)
        f = [dark[f"{c}-{i}"] if f"{c}-{i}" in dark.files else x for i, x in enumerate(f)]
        f = [only_blue(x, c in ("c5", "c6", "n3", "c7")) for x in f[:n]]
        if c == "c5":                                                                          # her mind opens and closes on the same picture of her eyes
            inner = mind()
            before, after = frames[-1].astype(np.float32), f[0].astype(np.float32)
            at["mind"] = len(frames)
            for k, g in enumerate(inner):
                g = np.repeat(g[..., None], 3, 2)
                a = min(1, (k + 1) / FADE, (len(inner) - k) / OUTFADE)
                frames.append((g * a + (before if k < len(inner) / 2 else after) * (1 - a)).astype(np.uint8))
        if c == "n3":
            f = [(x + (255.0 - x) * min(1, max(0, i - n + WHITE + 1) / (WHITE - 3)) ** 1.5).astype(np.uint8) for i, x in enumerate(f)]
        elif c == "c7":
            f = [(x + (255.0 - x) * max(0, 1 - i / CLEAR) ** 1.6).astype(np.uint8) for i, x in enumerate(f)]
        at[c] = len(frames)
        for a, b, loud, clean in (VOICE[k] for k in VOICE if k.strip() == c):
            y = np.stack([import_module("film-dry").dry(z, 2, 400) for z in snd]) if clean else snd
            tt = np.arange(y.shape[1]) / rate + (skip / fps if c == "n1" else 0)
            own.append((at[c], (y * np.clip(np.minimum(tt - a, b - tt) / .06, 0, 1) * loud).astype(np.float32)))
            if c == "c6":
                own[-1][1][:] *= np.interp(tt[:own[-1][1].shape[1]], [3.1, 3.4, 3.6, 4.0, 5.2], [.5, .5, 1, .8, 0])      # the blast leaves room for "ken"
        frames += f
    last = Image.fromarray(frames[-1])
    for k in range(1, STAY + 1):
        m = .0004 * k
        frames.append(np.asarray(last.resize((W, H), Image.LANCZOS, box=(W * m, H * m, W * (1 - m), H * (1 - m)))))
    n = len(frames) * rate // fps
    x = np.zeros((2, n), np.float32)
    for i, snd in own:
        i = i * rate // fps
        x[:, i:i + snd.shape[1]] += snd[:, :n - i]
    r = np.random.default_rng(7)
    rain = np.stack([kub.band(r.normal(0, 1, n), 500, 7000) * .5 + kub.band(r.normal(0, 1, n), 90, 400) * .5 for _ in range(2)])
    rain /= rain.std()
    sec = lambda c, d=0.0: at[c] / fps + d
    # one steady rain under everything: it thins out before her thoughts, stops, and comes back after the blast
    t = np.arange(n) / rate
    level = np.interp(t, [0, sec("c4"), sec("mind"), sec("mind", .6), sec("c7", .6), sec("c7", 2.6), t[-1]], [1, 1, .35, .05, .05, .8, .9])
    x += rain * level * .016

    def put(s, w, g=1.0, side=.5):
        i = int(s * rate)
        w = np.asarray(w)[:max(0, n - i)]
        x[0, i:i + len(w)] += w * g * (1 - side) * 1.4
        x[1, i:i + len(w)] += w * g * side * 1.4

    drum = lambda s, g, m=33: put(s, kub.drum(m)[0], g)
    drum(.9, .5), drum(2.6, .35)
    breath = lambda s, secs, inward, g: put(s, kub.breath(secs, inward)[0], g)
    breath(sec("c1", 2.7), .9, True, .30), breath(sec("c1", 3.7), .9, False, .45)          # he shows it
    breath(sec("c3", 1.4), 1.5, True, .40), breath(sec("c4", 2.4), 1.7, False, .28)        # she gathers; before her eyes
    breath(sec("c5", .6), 1.6, True, .40), breath(sec("c7", .9), 1.6, False, .32)
    # the throw: a roar that flies away to the right, her shoes over the boards, and a high ring in the white
    m = int(1.9 * rate)
    u = np.arange(m) / rate
    roar = kub.band(r.normal(0, 1, m), 120, 1400) * np.minimum(1, u / .05) * np.exp(-u * 1.7)
    for i in range(6):                                                                     # it moves from the middle to the right
        w = np.clip(1 - np.abs(u / 1.9 * 5 - i), 0, 1)
        put(sec("n3"), roar / roar.std() * w, .11, .5 + .08 * i)
    scrape = kub.band(r.normal(0, 1, m), 900, 4200) * (.6 + .4 * np.sin(2 * np.pi * 31 * u)) * np.clip(u / .15, 0, 1) * np.clip((1.5 - u) / .7, 0, 1)
    put(sec("n3", .25), scrape / scrape.std(), .035, .35)
    m = int(1.6 * rate)
    u = np.arange(m) / rate
    put(sec("c7", -.3), sum(np.sin(2 * np.pi * f * u) for f in (3100, 3107)) * np.minimum(1, u / .2) * np.exp(-u * 2.6), .025)
    mind_sound(put, drum, breath, sec("mind"), fps, rate, kub)
    with wave.open(str(JAQ)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (rate, 1, 2)
        shout = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    shout = kub.hall(np.stack([np.pad(shout, (0, rate))] * 2), 1.1, .22)
    i = int(sec("c6", JAQ_AT) * rate)
    x[:, i:i + shout.shape[1]] += (shout * 1.15).astype(np.float32)
    x[:] = np.tanh(x * 1.1) / 1.05
    (OUT / "film").mkdir(exist_ok=True)
    fj.write(str(OUT / "film/kurosawa.mp4"), frames, x, crf=19, preset="medium")
    (OUT / "film/at.json").write_text(json.dumps({**at, "end": len(frames)}), "utf8")      # the vertical film reads it
    print({k: round(v / fps, 2) for k, v in at.items()}, len(frames))


if __name__ == "__main__":
    a = sys.argv[1]
    links({int(x) for x in sys.argv[3:]}, f"ryo-kurosawa-{sys.argv[2]}", SEED + 100 * int(sys.argv[2]), f"round{sys.argv[2]}") if a == "links" else gather(int(sys.argv[2])) if a == "gather" else {"first": first, "again": again, "hands": hands, "size": size, "jobs": jobs, "more": more, "more_picks": more_picks, "more_jobs": more_jobs, "spark": spark, "join": join}[a]()
