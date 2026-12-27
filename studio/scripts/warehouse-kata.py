"""The Hadouken as a kata: Ryu and Dalva side by side in an abandoned warehouse. Runs locally, no GPU.

Same recipe and settings as the pier kata (kata-guides.py): rough figures from the game on a finished background,
painted in by the model. Three warehouses, three pictures each: stance, charge, throw.
Usage: python -X utf8 studio/scripts/warehouse-kata.py preview <Dalva folder> <ryu folder>
           the batch for the empty warehouses, and a page with the poses on a sketched one
       python -X utf8 studio/scripts/warehouse-kata.py guides <Dalva folder> <ryu folder> <plate A> <plate B> <plate C>
           after the warehouses are drawn: the nine guides and their batch
       python -X utf8 studio/scripts/warehouse-kata.py clips <A> <B> <C>
           after the pictures are drawn: the film batch; A, B and C are the tries used for stance, charge and throw, like 2,1,4
Dalva's poses are her finished drawings (HERS) once those exist, else the pose guides.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "studio/outputs/last-fare"
OUT, PAGE = LF / "kata-warehouse", LF / "pub-dalva/kata"
SIZE, FEET, START = 4.6, 712, (130, 760)
PLACES = {
    "a-moonlight": ("moonlight falls in hard blue beams through a broken glass roof onto a cracked concrete floor; rusted steel columns, hanging chains, "
                    "stacked wooden crates and broken high windows in the dark behind. No taxi.",
                    "an abandoned warehouse at night, moonlight falling in beams through a broken glass roof"),
    "b-taxi": ("the same yellow taxi stands in the middle of the hall with its headlights on, throwing warm light over a wet concrete floor with puddles; "
               "brick walls, rusted steel columns, hanging chains and wooden crates in the dark behind.",
               "an abandoned warehouse at night, a yellow taxi with its headlights on behind them"),
    "c-dawn": ("huge sliding doors stand open at the back onto a harbour at dawn, orange light and long shadows on a dusty wooden floor; rusted cranes, "
               "steel columns, broken windows and old barrels at the sides. No taxi.",
               "an abandoned warehouse at dawn, its huge doors open onto the harbour behind them"),
}
# her finished drawings, once they exist: sheet, try, cell
HERS = {"1-stance": ("half/135-throw-wind-up", 1, 0), "2-charge": ("half/139-charge", 1, 2), "3-throw": ("half/136-throw-push", 4, 3)}
SHOTS = {
    "1-stance": ("Both stand in the same fighting stance, one fist up near the chin, the other fist low at the waist, calm, at the start of the move.", None),
    "2-charge": ("Both wind up in the same pose: knees bent, body twisted, both hands drawn back together at the hip on their left, palms open around a small "
                 "glowing ball of blue-white light. The light shines on their hands and clothes.", .42),
    "3-throw": ("Both throw at the same moment in the same pose: a deep lunge, both arms stretched straight out to the right, palms open one above the other, a glowing "
                "blue-white ball of energy with a short tail just leaving their hands. The light shines on their arms and on the floor.", .8),
}


def fighters(dalva, ryu):
    """{shot: (Ryu, Dalva)}: pictures at SIZE px per game px, standing on their lower edge"""
    d = ikemen_sff.read(dalva / "Sprite.sff", {(1600, 0), (1600, 4), (1600, 8), (1605, 0), (1605, 1)})
    r = ikemen_sff.read(ryu / "ryusprite.sff", {(1000, 0), (1000, 4), (1000, 8), (9000, 1)}, act=(ryu / "ryupalettes/default.act").read_bytes())
    throw = import_module("ikemen-throw-guides")

    def big(im, k):
        im = im.convert("RGBA")
        im = im.crop(im.getbbox())
        return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out = {}
    for shot, k in (("1-stance", 0), ("2-charge", 4), ("3-throw", 8)):
        his = r[1000, k][0]
        sheet, n, cell = HERS[shot]
        done = sorted((LF / "last-fare-ikemen-set-3" / sheet).glob("*_.png"))
        if done:
            her = big(Image.fromarray(import_module("ikemen-build").cut((str(done[n - 1]), cell, False, None, None))), SIZE / 3.7)
        else:
            her = big(throw.dress(d[1600, k][0], (1600, k)), SIZE / 3.7)
        out[shot] = (big(his, SIZE), her)
    return out, d[1605, 0][0].convert("RGBA"), r[9000, 1][0].convert("RGBA")


def drawn(fig):
    """Is there a light blue ball in the picture already?"""
    r, _, b, a = (np.array(c).astype(int) for c in fig.split())
    return ((a > 128) & (b > 200) & (r < 120)).sum() > 60


def compose(plate, pair, ball, shot):
    im = plate.convert("RGB").resize((1392, 752), Image.LANCZOS)
    for x, fig in zip(START, pair):
        w = fig.width
        x += 0 if shot == "3-throw" else 90
        shade = Image.new("L", im.size)
        ImageDraw.Draw(shade).ellipse([x, FEET - 16, x + w, FEET + 14], fill=120)
        im.paste((0, 0, 0), (0, 0), shade.filter(ImageFilter.GaussianBlur(7)))
        im.paste(fig, (x, FEET - fig.height), fig)
        k = SHOTS[shot][1]
        if k and not (fig is pair[1] and shot == "2-charge" and drawn(fig)):  # she already holds hers
            b = ball.resize((round(150 * k), round(150 * k * ball.height / ball.width)), Image.LANCZOS)
            # the ball is drawn on black: bright parts cover, dark parts let the picture through
            m = b.convert("L").point(lambda v: min(255, v * 2))
            at = (x + w - 14, FEET - fig.height + 62) if shot == "3-throw" else (x + 8, FEET - fig.height + 74)
            glow = Image.new("L", im.size)
            cx, cy = at[0] + b.width // 2, at[1] + b.height // 2
            ImageDraw.Draw(glow).ellipse([cx - 90 * k, cy - 80 * k, cx + 90 * k, cy + 80 * k], fill=110)
            im.paste((120, 190, 255), (0, 0), glow.filter(ImageFilter.GaussianBlur(18)))
            im.paste(b.convert("RGB"), at, m)
    return im


def sketch():
    """A quick warehouse for the preview only."""
    im = Image.new("RGB", (1392, 752), (24, 30, 46))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 752), (1392, 752), (1000, 430), (392, 430)], fill=(62, 64, 72))
    d.rectangle([392, 130, 1000, 430], fill=(38, 46, 66))
    for i in range(6):
        d.rectangle([420 + i * 98, 160, 490 + i * 98, 250], fill=(84, 108, 150))
    for x, w in ((60, 44), (230, 30), (350, 20), (1022, 20), (1132, 30), (1288, 44)):
        d.rectangle([x, 0, x + w, 430 + w * 5], fill=(70, 48, 40))
    beam = Image.new("L", im.size)
    b = ImageDraw.Draw(beam)
    for x in (430, 640, 850):
        b.polygon([(x, 0), (x + 70, 0), (x + 190, 720), (x - 70, 720)], fill=46)
    im.paste((170, 200, 255), (0, 0), beam.filter(ImageFilter.GaussianBlur(9)))
    return im


def batch(name, note, workflow, concepts):
    b = json.loads((ROOT / "studio/batches/last-fare-kata-3.json").read_text(encoding="utf-8"))
    b.update(name=f"last-fare/{name}", note=note, workflow=f"studio/workflows/{workflow}.api.json", concepts=concepts)
    (ROOT / f"studio/batches/{name}.json").write_text(json.dumps(b, indent=1) + "\n", encoding="utf-8")


MOVES = {  # clip: first picture, last picture, frames, what happens
    "bob": ("1-stance", "1-stance", 33, "Both hold the same guard and only bounce lightly on the spot, together, on the same beat: knees bend and "
            "stretch, shoulders and hair follow. Nobody extends an arm."),
    "charge": ("1-stance", "2-charge", 17, "Together, in the same rhythm, both sink into their knees and draw both hands back to the hip, where a small ball of "
               "blue-white light starts to glow between their palms."),
    "throw": ("2-charge", "3-throw", 17, "Together, at the same instant, both lunge forward and push both open hands straight out to the right; the glowing "
              "blue-white ball shoots from their hands with a bright flash."),
    "return": ("3-throw", "1-stance", 33, "The balls of light burst into sparks and fade away right in front of their hands. Together, in the same rhythm, both pull "
               "their arms back, stand up and return to their guard."),
}


def clips(tries):
    film = json.loads((ROOT / "studio/batches/last-fare-kata-film-1.json").read_text(encoding="utf-8"))
    out = {}
    for (place, (_, words)), t in zip(PLACES.items(), tries, strict=True):
        still = {}
        for shot, n in zip(SHOTS, t.split(","), strict=True):
            f = sorted((LF / "last-fare-kata-4").glob(f"*/{place}-{shot}/*_.png"))[int(n) - 1]
            still[shot] = f.relative_to(ROOT).as_posix()
        for clip, (a, b, frames, what) in MOVES.items():
            out[f"{place}-{clip}"] = {"start": still[a], "end": still[b], "frames": frames, "seeds": [1, 2], "prompt": (
                f"Hand-painted 1950s pulp comic animation, bold outlines. Two fighters side by side in {words}: a dark-haired man in a white karate suit with a red "
                f"headband on the left, a dark-haired woman in a yellow jacket and yellow cap on the right. {what} Her face in full view, eyes open. "
                "The camera is locked; the room and its light stay still.")}
    film.update(name="last-fare/kata-film-2", note="The Hadouken kata in three warehouses.", clips=out)
    (ROOT / "studio/batches/last-fare-kata-film-2.json").write_text(json.dumps(film, indent=1) + "\n", encoding="utf-8")
    print(len(out), "clips")


def main():
    if sys.argv[1:2] == ["clips"]:
        return clips(sys.argv[2:])
    if len(sys.argv) < 4 or sys.argv[1] not in ("preview", "guides"):
        sys.exit(__doc__)
    figs, ball, face = fighters(Path(sys.argv[2]), Path(sys.argv[3]))
    OUT.mkdir(parents=True, exist_ok=True)
    PAGE.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "preview":
        ref = Image.new("RGB", (1024, 1024), (200, 200, 200))
        # his face from the select screen and his whole figure: the second picture of every kata prompt
        f = face.resize((round(face.width * 560 / face.height), 560), Image.LANCZOS)
        ref.paste(f, (0, 0), f)
        body = figs["1-stance"][0]
        body = body.resize((round(body.width * 900 / body.height), 900), Image.LANCZOS)
        ref.paste(body, (1010 - body.width, 110), body)
        ref.save(OUT / "ryu.png")
        plate = sorted((LF / "last-fare-kata-plate").glob("**/*_.png"))[3].relative_to(ROOT).as_posix()
        batch("last-fare-kata-4-plates", "Three empty warehouses for the Hadouken kata.", "qwen-edit-2511-charlora", {
            p: {"reference": plate, "text": f"Replace the pier, the sea and the sky by the inside of an abandoned warehouse: {look} Nobody is there. The floor in the front "
                "stays empty and flat, seen from the same camera height. Keep the painting style: 1950s pulp magazine cover painting, bold dark outlines, "
                "visible brush strokes. No people, no text, no signature."} for p, (look, _) in PLACES.items()})
        room = sketch()
        for shot in SHOTS:
            compose(room, figs[shot], ball, shot).save(PAGE / f"{shot}.png")
        frames = [Image.open(PAGE / f"{s}.png").resize((1044, 564), Image.LANCZOS) for s in SHOTS]
        frames[0].save(PAGE / "move.webp", save_all=True, append_images=[*frames[1:], frames[0]], duration=[700, 600, 700, 300], loop=0, quality=88)
        Image.open(OUT / "ryu.png").save(PAGE / "ryu.png")
        shots = "".join(f'<figure><img src="{s}.png"><figcaption>{s[2:].capitalize()}</figcaption></figure>' for s in SHOTS)
        places = "".join(f"<li><b>{p[0].upper()}:</b> {w}</li>" for p, (_, w) in PLACES.items())
        (PAGE / "index.html").write_text(HTML.replace("SHOTS", shots).replace("PLACES", places), encoding="utf-8")
        return
    concepts = {}
    for (place, (_, words)), plate in zip(PLACES.items(), sys.argv[4:7], strict=True):
        for shot, (pose, _) in SHOTS.items():
            f = OUT / f"{place}-{shot}.png"
            compose(Image.open(plate), figs[shot], ball, shot).save(f)
            concepts[f"{place}-{shot}"] = {"reference": f.relative_to(ROOT).as_posix(), "reference2": "studio/outputs/last-fare/kata-warehouse/ryu.png", "text": (
                f"A man and a woman practise a kata next to each other in {words}. The two figures in the first picture are rough: paint them properly into the "
                f"scene, in the same place, size and pose, both facing right. {pose} On the left Ryu, the man of the second picture: short dark hair, red headband, "
                "white sleeveless karate suit, black belt, red gloves, bare feet, muscular. On the right dalvanina: slim, jet-black 1950s wavy hair, yellow flat-topped "
                "peaked cap with a black visor, buttoned yellow jacket without a belt, long dark navy trousers, black gloves, black shoes, face and eyes clearly visible, "
                "red lips. The warehouse, its light and the camera stay exactly as they are. Shadows under their feet. 1950s pulp magazine cover painting, bold dark "
                "outlines, visible brush strokes. No text, no signature.")}
    batch("last-fare-kata-4", "The Hadouken kata: Ryu and Dalva in three warehouses, stance, charge and throw.", "qwen-edit-2511-2img-charlora", concepts)


HTML = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Warehouse kata: guides</title>
<style>body{margin:0 auto;max-width:1100px;background:#17181c;color:#eee;font:16px/1.5 system-ui;padding:20px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:28px 0 8px}
figure{margin:0 0 18px}figcaption{font-size:14px;color:#bbb}img{max-width:100%;border-radius:6px}</style>
<h1>Hadouken kata: Ryu and Dalva</h1><p>Rough guides. The room here is only a sketch: the model paints the real warehouses first, then the two fighters into them.</p>
<h2>The move</h2><img src="move.webp"><h2>The three warehouses to be painted</h2><ul>PLACES</ul><h2>The three pictures</h2>SHOTS
<h2>Ryu, as the model will see him</h2><img src="ryu.png" style="max-width:420px">"""

if __name__ == "__main__":
    main()
