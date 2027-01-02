"""Every drawing of Óscar in King's place: lays out the pages, opens the studio session, and cuts each page when it has been drawn. Runs locally.
Usage: python -X utf8 studio/scripts/oscar-full.py guides             outputs/pulp-fight/oscar-full-guides, batches/oscar-full.json and characters/oscar/ikemen/full-run.json
       python -X utf8 studio/scripts/oscar-full.py create             the session oscar-full: every move of King's, playing beside Óscar's
       python -X utf8 studio/scripts/oscar-full.py cut <page> <try>   the figures of a page, each put where King's is, sent to the session with their recipe
Draw with: local-batch.py batches/oscar-full.json oscar-full --after studio/scripts/oscar-full.py
The list is fighter-poses.py's (characters/oscar/ikemen/poses.json) without King's flames (3115), glove (10171) and hat (10190), and his two drawings in other clothes (9020).
A move stays on one page if it can. A drawing's number never changes: its place in full-run.json's "draw"."""
import json, re, sys
from importlib import import_module
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import ikemen_sff, made
words, one = import_module("oscar-words"), import_module("oscar-guide"); ROOT, KING, BG, CELL = one.ROOT, one.KING, one.BG, one.CELL
PF, HOME = ROOT / "studio/outputs/pulp-fight", ROOT / "studio/characters/oscar/ikemen"; G, OUT, RUN = PF / "oscar-full-guides", PF / "oscar-full", "oscar-full"
SHEET, OTHER = "studio/characters/oscar/refs/sheet-small.png", {3115, 10171, 10190, 9020}
DONE = {(235, 0), *((250, i) for i in range(6))}   # accepted on 2027-01-01: try 3 of oscar-sprites-1
FIRST = [0, 20, 21, 5, 10, 11, 41, 42, 200, 205, 210, 220, 225, 230, 235, 240, 245, 255]
NUMBER = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
def key(s): return tuple(map(int, s.split("-")))
def body():
    """King's drawings with the red of his suit."""
    keys = [key(x["sprite"]) for x in json.loads((HOME / "poses.json").read_text("utf-8"))["draw"]]; sprites = ikemen_sff.read(KING / "Sprite.sff", set(keys)); mine = []
    for k in keys:
        a = np.array(sprites[k][0].convert("RGBA")).reshape(-1, 4).astype(int); r, g, b = a[a[:, 3] > 0][:, :3].T
        if k[0] not in OTHER and ((r > 90) & (g < 60) & (b < 90) & (r > b + 40)).mean() > .12: mine.append(k)
    return sorted(mine), sprites
def prompt(ks):
    said = []
    for i, k in enumerate(ks, 1):
        t = words.say(k)
        if said and said[-1][2] == t: said[-1][1] = i
        else: said.append([i, i, t])
    say = " ".join(f"Figure {a}: {t}." if a == b else f"Figures {a} to {b}: {t}." for a, b, t in said); n = NUMBER[len(ks)]
    hat = "Bare head, no hat, except where a hat is named." if any(k[0] == 190 for k in ks) else "No hat."
    return (f"Replace the blonde fighter in all {n} figures of <Picture 1> with the person from the character sheet in <Picture 2>. Keep exactly {n} separate figures, in rows of three, each in its own place and at the same size; an empty place stays empty. "
            "It is an animation: each figure keeps its own exact pose and direction from <Picture 1>, its arms, hands, legs and both feet, the toes and the soles of the shoes turned the same way. He faces right unless a figure says otherwise. Counted from the top left, row by row: "
            f"{say} He is the person of <Picture 2>: about forty-two, androgynous with clearly female features, olive skin, a big curved nose, thick straight black eyebrows, a very short straight black pixie crop, a smooth throat, no make-up; the same person in all. "
            "The build is that of <Picture 2>, not of the fighter in <Picture 1>: slim, a small head. He wears the fighting clothes of <Picture 2> in all: a white shirt with the sleeves rolled up above the elbows and bare forearms; a bottle-green waistcoat, plain green at the back; "
            "a very short, wide bottle-green tie with white dots, lying flat on his chest; wide pale blue pleated trousers with turn-ups; laced two-tone shoes, white with dark green toes and heels and a tan sole. "
            f"Bare hands, no gloves. No jacket. {hat} No belt, no bow tie, nothing red, no blonde hair. Where the words say fists, each of those hands is a tight closed fist, the thumb folded over the fingers, also the front hand; a hand is open only where the words say so, with all four fingers together. Painted style of <Picture 2>, on one plain grey background, no lines or borders, no letters.")
def guides():
    keys, sprites = body(); sprites, _ = import_module("oscar-fists").close(sprites, keys); sprites = import_module("oscar-fists").dark(import_module("oscar-fists").turned(sprites), [k for k in keys if words.AWAY in words.say(k)]); HOME.mkdir(parents=True, exist_ok=True); G.mkdir(parents=True, exist_ok=True); number = {k: i for i, k in enumerate(keys, 1)}; same = json.loads((HOME / "poses.json").read_text("utf-8"))["same"]
    (HOME / "full-run.json").write_text(json.dumps({"draw": [f"{a}-{b}" for a, b in keys]}) + "\n", "utf-8")
    moves = {}
    for k in keys:
        if k not in DONE: moves.setdefault(k[0], []).append(k)
    parts = [m[i:i + 9] for m in moves.values() for i in range(0, len(m), 9)]; pages = []
    for p in sorted(parts, key=len, reverse=True):
        room = [q for q in pages if len(q) + len(p) <= 9]
        if room: max(room, key=len).extend(p)
        else: pages.append(list(p))
    rank = lambda k: (FIRST.index(k[0]) if k[0] in FIRST else 99, k); pages = sorted((sorted(p, key=rank) for p in pages), key=lambda p: rank(p[0])); layout, concepts, frames = {}, {}, {}
    for n, ks in enumerate(pages, 1):
        s = min(4, *(min((CELL - 12) / sprites[k][0].width, (CELL - 24) / sprites[k][0].height) for k in ks)); pic, cells = Image.new("RGB", (CELL * 3, CELL * 3), BG), []
        for i, k in enumerate(ks):
            im, (ax, ay) = sprites[k]; w, h = round(im.width * s), round(im.height * s); x, y = i % 3 * CELL + (CELL - w) // 2, i // 3 * CELL + CELL - max(8, min(24, (CELL - h) // 2)) - h
            big = im.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS); pic.paste(big, (x, y), big); cells.append({"sprite": k, "axis": [round(x + ax * s, 1), round(y + ay * s, 1)]})
        name = f"page-{n:02}"; f = G / f"{name}.png"; pic.filter(ImageFilter.GaussianBlur(2)).save(f); made.note(f, meta={"What": f"King's drawings {ks}, {s:.2f} times larger and slightly blurred; his loose front fist closed, and his hair black where he looks away, by oscar-fists.py"})
        layout[name] = {"scale": s, "cols": 3, "rows": 3, "cell": [CELL, CELL], "cells": cells, "guide": str(f.relative_to(ROOT)).replace("\\", "/")}
        concepts[name] = {"title": f"{name}: " + ", ".join(f"{a},{b}" for a, b in ks), "reference": layout[name]["guide"], "reference2": SHEET, "text": prompt(ks)}
    layout["kick"] = json.loads((one.OUT / "layout.json").read_text("utf-8"))["high-kick"] | {"guide": str((one.OUT / "high-kick.png").relative_to(ROOT)).replace("\\", "/")}
    laid = [tuple(c["sprite"]) for p, o in layout.items() if p != "kick" for c in o["cells"]]; assert sorted([*laid, *DONE]) == keys, "a drawing is missing or laid out twice"
    for o in layout.values():
        for i, c in enumerate(o["cells"]):   # where the axis is in the cut picture, which is the cell and 60 pixels on every side
            k = tuple(c["sprite"])
            if o is not layout["kick"] or k in DONE: frames[number[k]] = {"sprite": k, "scale": round(o["scale"], 4), "axis": [round(c["axis"][0] - i % 3 * CELL + 60, 1), round(c["axis"][1] - i // 3 * CELL + 60, 1)], "same": [key(a) for a, b in same.items() if key(b) == k]}
    (G / "layout.json").write_text(json.dumps(layout) + "\n", "utf-8"); (G / "frames.json").write_text(json.dumps(dict(sorted(frames.items()))) + "\n", "utf-8"); air, names = (KING / "Anim.air").read_text("latin1"), {}
    for m in re.finditer(r"(?mi)^((?:;[^\n]*\n\s*)*)\[Begin Action (\d+)\]", air):
        if said := [x.strip("; \r") for x in m[1].split("\n") if x.strip("; \r-")]: names.setdefault(m[2], said[-1])
    (G / "names.json").write_text(json.dumps(names) + "\n", "utf-8")
    b = {"name": "pulp-fight/oscar-full", "tags": ["pulp-fight", "characters", "animation", "fighting", "ikemen"], "characters": ["oscar"], "note": "Every drawing of Óscar in King's place, one try per page.", "workflow": "studio/workflows/minimax-h3-character-swap.api.json",
         "steps": 6, "sampler": "euler", "scheduler": "simple", "width": CELL * 3, "height": CELL * 3, "batches_per_cell": 1, "seed_base": 20273000, "models": {"pages": {"ckpt": "-", "cfg": 1.0, "label": "Character Swap", "char_lora_strength": 1.0}}, "concepts": concepts}
    (ROOT / "studio/batches/oscar-full.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
    print(len(keys), "drawings,", len(laid), "to draw on", len(pages), "pages; scales", sorted({round(o["scale"], 2) for o in layout.values()}), "; longest prompt", max(len(c["text"]) for c in concepts.values()), "; figures per page", [len(p) for p in pages])
def create():
    import_module("studio-run").create(RUN, "Óscar: every drawing, beside King's", G, KING, None, 1.0, tags="pulp-fight,characters,animation,fighting,ikemen", characters="oscar")
def cut(page, t):
    cutter, studio = import_module("ryo-all-cut"), import_module("studio-run"); o = json.loads((G / "layout.json").read_text("utf-8"))[page]; number = {key(k): i for i, k in enumerate(json.loads((HOME / "full-run.json").read_text("utf-8"))["draw"], 1)}
    b = json.loads((ROOT / "studio/batches/oscar-full.json").read_text("utf-8")); file, text = OUT / f"pages/{page}/{t}.png", b["concepts"].get(page, {}).get("text")
    if page == "kick": file = PF / f"oscar-sprites-1/swap/high-kick/{t}.png"; text = json.loads((ROOT / "studio/batches/oscar-sprites-1.json").read_text("utf-8"))["concepts"]["high-kick"]["text"]
    _, _, joined, fits, _ = cutter.sheet((page, o | {"guide": str(ROOT / o["guide"])}, file, int(t), number, OUT / "cut")); new = []
    for _, k, _, _ in fits:
        if page == "kick" and k not in DONE: continue
        f, to = OUT / f"cut/words/frame-{number[k]}/words_{int(t):05}_.png", OUT / f"r1/frame-{number[k]}/{t}.png"
        if not f.exists(): print("NOTHING DRAWN for", k); continue
        to.parent.mkdir(parents=True, exist_ok=True); f.replace(to); new.append(to)
        made.note(to, parts=[file], refs=[ROOT / o["guide"], ROOT / SHEET], resources=[("MiniMax H3 Image", "model"), ("Character Swap", "lora", 1.0)], prompt=text, meta={"What": f"Cut from {page}: King's drawing {k[0]},{k[1]}", "Made on": "laptop"})
    studio.send(RUN, [(f"tries/{f.parent.name.removeprefix('frame-')}/r1-{f.name}", f.read_bytes()) for f in new]); studio.info(RUN, new)
    print(page, "fit", {f"{k[0]},{k[1]}": v for v, k, _, _ in fits}, f"JOINED {joined}" if joined else "", "LOW" if min(f[0] for f in fits) < .55 else "", flush=True)
if __name__ == "__main__": {"guides": guides, "create": create, "cut": cut}[sys.argv[1]](*sys.argv[2:])
