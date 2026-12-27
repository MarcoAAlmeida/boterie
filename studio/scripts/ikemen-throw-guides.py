"""Guides for Dalva's own Hadouken, giant ball, beam and out-of-breath drawings, from Ryu's. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-throw-guides.py <Dalva folder with Ryu's stand-in drawings>
Ryu's 20 frames in use are 16 poses (the others only move his headband or his breath): four 2x2 sheets, at the
scale of the other sets. His clothes, arms, hands and feet get her colours, he is made slimmer, and she gets her
cap and hair. Writes studio/outputs/last-fare/ikemen-set-3/ (sheets, sheets.json), the batch
studio/batches/last-fare-ikemen-set-3.json and the page studio/outputs/last-fare/pub-dalva/poses/index.html.
"""
import json
import re
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio/outputs/last-fare/ikemen-set-3"
PAGE = ROOT / "studio/outputs/last-fare/pub-dalva/poses"
guides = import_module("ikemen-guides")
K = guides.FULL
# Read by eye, in pixels of Ryu's drawing: head (middle, tilt of the cap, bowed?), hands (middle, radius),
# waist (belt height), feet (skin below this is a foot)
P = {(1600, 0): ((37, 8), 0, 0, [(38, 20, 8), (40, 40, 9)], 40, 86), (1600, 1): ((36, 8), 0, 0, [(24, 6, 6), (15, 35, 9)], 41, 82),
     (1600, 2): ((38, 9), 5, 0, [(10, 15, 8), (12, 32, 9)], 37, 78), (1600, 4): ((41, 13), 18, 0, [(14, 11, 7), (11, 27, 9)], 38, 78),
     (1600, 5): ((57, 8), 12, 0, [(28, 18, 7), (19, 26, 9)], 36, 78), (1600, 6): ((67, 17), 8, 0, [(93, 15, 9), (91, 41, 9)], 48, 80),
     (1600, 7): ((65, 13), 4, 0, [(94, 15, 9), (93, 36, 9)], 43, 77), (1600, 8): ((64, 9), 0, 0, [(94, 11, 9), (93, 31, 9)], 38, 72),
     (1600, 10): ((60, 9), 0, 0, [(87, 16, 9), (87, 28, 9)], 38, 74), (1600, 11): ((50, 9), 0, 0, [(62, 17, 8), (74, 24, 8)], 38, 78),
     (1600, 12): ((42, 9), 0, 0, [(53, 15, 8), (59, 31, 8)], 40, 82), (3400, 0): ((41, 13), 18, 0, [(14, 11, 7), (11, 27, 9)], 38, 78),
     (3451, 0): ((37, 8), -12, 0, [(18, 27, 9), (41, 37, 7)], 40, 84), (3451, 1): ((21, 10), 14, 1, [(7, 41, 8), (36, 55, 9)], 37, 50),
     (3451, 2): ((20, 12), 28, 1, [(14, 37, 9), (39, 57, 9)], 35, 49), (3451, 4): ((20, 13), 28, 1, [(14, 38, 9), (39, 59, 9)], 36, 51)}
SHEETS = {"135-throw-wind-up": [(1600, 0), (1600, 1), (1600, 2), (1600, 4)], "136-throw-push": [(1600, 5), (1600, 6), (1600, 7), (1600, 8)],
          "137-throw-return-charge": [(1600, 10), (1600, 11), (1600, 12), (3400, 0)],
          "138-out-of-breath": [(3451, 0), (3451, 1), (3451, 2), (3451, 4)]}
# frames that are the same pose as a drawn one
SAME = {(1600, 9): (1600, 8), (3400, 1): (3400, 0), (3451, 3): (3451, 2), (3451, 5): (3451, 4)}
# the wind-up again: her arms were yellow on yellow and the model drew them in front, so they are drawn on, outlined.
# per frame the arm behind and the arm across her belly: shoulder, elbow, hand
ARMS = {(1600, 1): [((25, 18), (9, 20), (15, 31)), ((47, 22), (44, 36), (17, 40))],
        (1600, 2): [((25, 17), (6, 15), (7, 27)), ((47, 22), (42, 36), (9, 37))],
        (1600, 4): [((28, 18), (8, 13), (6, 26)), ((49, 24), (42, 37), (8, 36))],
        (1600, 5): [((42, 17), (24, 9), (17, 22)), ((62, 22), (54, 35), (19, 32))]}
CHARGE = ("139-charge", [(1600, 1), (1600, 2), (1600, 4), (1600, 5)])
WORDS = {"139-charge": "She charges an energy throw. In all four frames both of her arms are pulled back to the left, behind her hip: one arm crosses in front of her "
                       "belly, the other elbow points back. Her two open hands are close together at the left side of her body, palms facing each other, as if they "
                       "held a small ball between them. Her head looks right. No hand is on the right side, no hand on her waist.",
         "135-throw-wind-up": "She winds up to throw: in the bottom frames both hands are drawn back together at her hip on the left, open, while she looks right.",
         "136-throw-push": "In the top left frame both hands are still back at her hip. In the other three frames both arms are stretched straight out to the "
                           "right, hands open, one above the other, in a deep lunge.",
         "137-throw-return-charge": "In the top left frame both arms are stretched out to the right. In the next two she returns to her fighting stance, "
                                    "fists up. In the bottom right frame both hands are drawn back together at her hip on the left, open.",
         "138-out-of-breath": "She is exhausted: in the top left frame she staggers, one hand on her chest. In the other three frames she kneels on one knee, "
                              "one hand on the ground, her head bowed, the top of her cap towards us."}


def dress(im, key):
    (hx, hy), tilt, bowed, hands, waist, feet = P[key]
    a = np.array(im.convert("RGBA")).astype(int)
    h, w = a.shape[:2]
    y, x = np.mgrid[:h, :w]
    r, g, b, on = a[..., 0], a[..., 1], a[..., 2], a[..., 3] > 0
    red = on & (r > 110) & (g < 20)
    skin = on & ~red & (r - b > 60)
    dark = on & (r < 80) & ~red & ~skin
    gi = on & ~red & ~skin & ~dark
    head = ((x - hx) / 11) ** 2 + ((y - hy) / 11.5) ** 2 < 1
    tail = red & ~head & (y < hy + 14) & (abs(x - hx) < 34) & ~np.any([(x - p) ** 2 + (y - q) ** 2 < (n + 5) ** 2 for p, q, n in hands], axis=0)
    glove = (skin | red) & np.any([(x - p) ** 2 + (y - q) ** 2 < n * n for p, q, n in hands], axis=0) & ~(head & (y < hy + 6) & (key != (1600, 1)))
    foot = skin & (y > feet) & ~glove
    v = (0.3 * r + 0.59 * g + 0.11 * b) / 255
    out = np.zeros((h, w, 4), np.uint8)

    def put(m, c, lo=.5, up=.55):
        out[m] = np.dstack([np.clip(np.array(c)[None, None] * (lo + up * v)[..., None], 0, 255), np.full((h, w, 1), 255)])[m]
    # no belt: where it was, plain cloth
    v[dark & ~head] = .68
    hem = waist + 5
    top = gi & (y <= hem) | (skin | red) | dark & (y <= hem)
    put(on & ~top, (60, 78, 150), .45, .5)
    put(top, (255, 214, 20))
    out[tail & (x < hx - 8) & (y < hy + 3)] = 0  # the ends of his headband
    out[tail & (x > hx + 6)] = 0
    # slimmer: two pixels off the outside of the body, one near the hands and off the shoes, none off hands and face
    close = np.any([(x - p) ** 2 + (y - q) ** 2 < 20 ** 2 for p, q, n in hands], axis=0)
    wrist = np.any([(x - p) ** 2 + (y - q) ** 2 < (n + 5) ** 2 for p, q, n in hands], axis=0)
    for keep in (glove | wrist | head, glove | close | head | foot):
        solid = np.pad(out[..., 3] > 0, 1)
        solid[-1] = True  # her soles stay on the ground
        edge = ~(solid[:-2, 1:-1] & solid[2:, 1:-1] & solid[1:-1, :-2] & solid[1:-1, 2:])
        out[edge & ~keep & ~(foot & (y >= h - 2))] = 0
    put(head & (dark | red), (30, 30, 40), 1, 0)
    put(head & skin & ~glove, (255, 214, 176), .45, .6)
    if key in ARMS:
        out[glove & (x < hx - 10)] = 0
    else:
        put(glove, (62, 62, 74), .4, .9)
    put(foot, (20, 20, 24), 1, 0)
    # large, with hair and cap painted on
    k = 4 * K
    big = Image.fromarray(out).resize((round(w * K), round(h * K)), Image.LANCZOS).resize((round(w * k), round(h * k)), Image.BICUBIC)
    back = Image.new("RGBA", (big.width + 400, big.height + 400))
    c = np.array([hx * k + 200, hy * k + 200])
    back.alpha_composite(big, (200, 200))
    d = ImageDraw.Draw(back)
    # her hair falls behind her face to the shoulder; bowed, it falls on both sides
    curls = [(-7, -1, 5), (-9, 4, 5), (-10, 9, 4.5), (-8, 13, 4)] if not bowed else [(-7, 2, 5), (-8, 8, 4.5), (-6, 12, 3.5), (6, 5, 4), (6, 10, 3.5), (0, 3, 6)]
    for dx, dy, n in curls:
        d.ellipse([*(c + (np.array([dx, dy]) - n) * k), *(c + (np.array([dx, dy]) + n) * k)], fill=(24, 24, 32))
    for i, arm in enumerate(ARMS.get(key, ())):
        pts = [tuple(np.array(q) * k + 200) for q in arm]
        for colour, n in (((20, 20, 24), 5.4), ((255, 214, 20) if i else (226, 184, 16), 4.6)):
            d.line(pts, fill=colour, width=round(n * 2 * k))
            for q in pts[:2]:
                d.ellipse([q[0] - n * k, q[1] - n * k, q[0] + n * k, q[1] + n * k], fill=colour)
        px, py = pts[2]  # an open hand, its fingers to the left
        up = 1 if i else -1
        for dx, dy, n in ((0, 0, 4.8), (-5, up * 2.2, 2), (-6, up * .2, 2), (-4.5, up * 4, 1.8), (0, -up * 4.6, 1.8)):
            d.ellipse([px + (dx - n) * k, py + (dy - n) * k, px + (dx + n) * k, py + (dy + n) * k], fill=(58, 58, 70))
    cap = Image.new("RGBA", (800, 800))
    e = ImageDraw.Draw(cap)
    q = k * .84
    pt = lambda *xy: [(400 + px * q, 400 + py * q) for px, py in xy]
    e.polygon(pt((-9, -3), (9, -3), (9.5, 0.5), (-8.5, 0.5)), fill=(20, 20, 24))
    e.polygon(pt((-12, -7), (-8, -10.5), (4, -11.5), (12, -9), (13, -6), (9, -2.5), (-9, -2.5)), fill=(250, 212, 24), outline=(20, 20, 24), width=8)
    e.polygon(pt((0, 0), (9.5, 0), (15, 4), (8, 4.5)), fill=(20, 20, 24))
    cap = cap.rotate(-tilt, Image.BICUBIC)
    left, top = (int(n) for n in c - 400 + np.array([0, -1 if not bowed else 1]) * k)
    back.alpha_composite(cap.crop((max(0, -left), max(0, -top), 800, 800)), (max(0, left), max(0, top)))
    return back.resize((back.width // 4, back.height // 4), Image.LANCZOS)  # Ryu's drawing starts at 50, 50


def main():
    folder = Path(sys.argv[1])
    air = (folder / "Anim.air").read_bytes().decode("latin-1")
    every = [k for g, n in ((1600, 14), (3400, 2), (3451, 6)) for k in ((g, i) for i in range(n))]
    ryu = ikemen_sff.read(folder / "Sprite.sff", set(every))
    drawn = {k: dress(ryu[k][0], k) for k in P}
    OUT.mkdir(parents=True, exist_ok=True)
    PAGE.mkdir(parents=True, exist_ok=True)
    sheets = []
    for name, keys in {**SHEETS, CHARGE[0]: CHARGE[1]}.items():
        sheet, left = Image.new("RGB", (1024, 1024), guides.BG), Image.new("RGB", (1024, 1024), guides.BG)
        spots = []
        for i, k in enumerate(keys):
            w, h = round(ryu[k][0].width * K), round(ryu[k][0].height * K)
            at = (i % 2 * 512 + (512 - w) // 2, i // 2 * 512 + (512 - h) // 2 + 12)
            sheet.paste(drawn[k], (at[0] - 50, at[1] - 50), drawn[k])
            r = ryu[k][0].resize((w, h), Image.NEAREST)
            left.paste(r, at, r)
            spots.append([at[0] + ryu[k][1][0] * K, at[1] + ryu[k][1][1] * K])  # her ground point on the sheet
        sheet.save(OUT / f"{name}.png")
        sheet.save(PAGE / f"{name}.png")
        left.save(PAGE / f"{name}-ryu.png")
        sheets.append({"sheet": name, "cells": ["{}-{}".format(*k) for k in keys], "ground": spots})
    (OUT / "sheets.json").write_text("[\n" + ",\n".join(json.dumps(s) for s in sheets) + "\n]\n", encoding="utf-8")

    batch = json.loads((ROOT / "studio/batches/last-fare-ikemen-set-2.json").read_text(encoding="utf-8"))
    look = ("a yellow flat-topped peaked cap with a black visor, jet-black 1950s wavy hair, a fitted yellow uniform jacket with long sleeves ending at "
            "the hips, no belt, long dark navy trousers, black driving gloves, black low-heeled shoes")
    batch.update(name="last-fare/last-fare-ikemen-set-3", note="Dalva's Hadouken, giant ball, beam and out-of-breath poses: 16 drawings on 4 sheets.", concepts={
        s["sheet"]: {"reference": f"studio/outputs/last-fare/ikemen-set-3/{s['sheet']}.png", "text": (
            f"This is an animation sheet: four frames of one fighter in one move. Redraw the fighter as dalvanina in all four frames, wearing {look}. "
            f"She is a slim woman with a narrow waist and slender arms. Keep every frame in its place, with the same pose, limbs, size and direction. "
            f"{WORDS[s['sheet']]} The cap is on her head in every frame. Where her face shows, draw her nose, closed red lips and chin; the visor's "
            "shadow may hide her eyes. Smooth clean lines, no pixels. 1950s pulp poster illustration, a few flat tones, dark outline. Plain light grey "
            "background, no shadow.")} for s in sheets})
    # two strengths of her LoRA in one go: if the usual one keeps too much of Ryu's build, the other is already there
    half = batch["models"]["half"]
    batch["models"] = {"half": half, "more": {**half, "char_lora_strength": 0.7}}
    (ROOT / "studio/batches/last-fare-ikemen-set-3.json").write_text(json.dumps(batch, indent=1) + "\n", encoding="utf-8")

    # the moves with the guides in them, at the game's speed
    films = ""
    drawn.update({a: drawn[b] for a, b in SAME.items()})
    for n, title in ((1600, "Hadouken"), (3400, "Giant ball"), (3450, "Beam"), (3451, "Out of breath")):
        body = re.search(rf"^\[Begin Action {n}\][^\n]*\n(.*?)(?=^\[Begin|\Z)", air, re.M | re.S)[1]
        frames, ticks = [], []
        for g, i, dx, dy, t in re.findall(r"^\s*(\d+)\s*,\s*(\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)", body, re.M):
            k = (int(g), int(i))
            f = Image.new("RGB", (560, 470), (107, 74, 42))
            ax, ay = ryu[k][1]
            f.paste(drawn[k], (round(150 - ax * K) - 50, round(440 - ay * K) - 50), drawn[k])
            frames.append(f.resize((420, 352), Image.LANCZOS))
            ticks.append(round((int(t) if int(t) > 0 else 60) * 1000 / 60))
        frames[0].save(PAGE / f"{n}.webp", save_all=True, append_images=frames[1:], duration=ticks, loop=0, quality=88)
        films += f'<figure><img src="{n}.webp"><figcaption>{title}</figcaption></figure>'
    rows = "".join(f'<h2>{i}. {s["sheet"][4:].replace("-", " ").capitalize()}</h2><div class="two"><figure><img src="{s["sheet"]}-ryu.png"><figcaption>Ryu today'
                   f'</figcaption></figure><figure><img src="{s["sheet"]}.png"><figcaption>Guide for Dalva</figcaption></figure></div>' for i, s in enumerate(sheets, 1))
    (PAGE / "index.html").write_text(HTML.replace("FILMS", films).replace("ROWS", rows), encoding="utf-8")
    print(len(P), "drawings on", len(sheets), "sheets")


HTML = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Dalva's throw: pose guides</title>
<style>body{margin:0 auto;max-width:1250px;background:#17181c;color:#eee;font:16px/1.5 system-ui;padding:20px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:30px 0 8px}
figure{margin:0;text-align:center}figcaption{font-size:14px;color:#bbb;margin-top:4px}.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}img{max-width:100%;border-radius:6px}
.films{display:flex;flex-wrap:wrap;gap:12px}.films img{width:290px}</style>
<h1>Dalva's throw: pose guides</h1>
<p><a style="color:#8cf" href="../kata/">The warehouse kata with Ryu</a></p>
<p>These are rough guides, not the final art. Look at the <b>poses</b>: arms, legs, lean and cap. The model redraws them in Dalva's finished style.
16 drawings cover all 20 of Ryu's frames, because 4 frames repeat a pose.</p>
<h2>What I checked, so one pod session is enough</h2>
<ul><li><b>Still someone else's body:</b> only Ryu's 20 frames below. They cover the Hadouken, the giant ball, the beam and being out of breath.</li>
<li><b>Already Dalva:</b> 509 drawings, including guard, getting hit, falling, getting up, dizzy, entrance and wins.</li>
<li><b>Left from King:</b> three entrance frames and a hat. No move can show them, so they need no drawing.</li>
<li><b>Suits:</b> all of Pub Dalva's colours are made from the same drawings.</li></ul>
<h2>In motion, at game speed</h2><div class="films">FILMS</div>ROWS"""

if __name__ == "__main__":
    main()
