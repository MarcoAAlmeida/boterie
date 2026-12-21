"""Builds the training set for jah-q1, the first jah LoRA on Qwen-Image-2512 (runs locally).

Usage: python studio/scripts/make-dataset-jah-q1.py [--no-mirror]
Writes studio/outputs/jah/lora-jah-q1/targets/NNN.png + NNN.txt, and captions.html to review them.

Sources: the single pictures in studio/characters/jah/picks/ (the sheets expressions.png and
turnaround.png stay out), plus face-*.png once the expression picks exist.
Captions (same approach as dalva-v2, which worked for likeness):
- start with the trigger "jahlion", then outfit, view or pose, gaze, expression, background;
- never describe what is always jah (mane, fur, ears, eyes, tail, proportions): the trigger
  carries that;
- always name the outfit, so the trigger doesn't mean "denim jacket";
- always name the gaze, so the LoRA doesn't learn to look at the viewer (Marco, 2026-12-20).
Mirrors: jah is symmetric (animations.md: "W is E mirrored"), so every picture is also saved
flipped, with left and right swapped in its caption. That balances the many right-facing poses.
Pictures with a reason not to mirror (none yet) go in NO_MIRROR.
"""
import html
import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
PICKS = ROOT / "studio/characters/jah/picks"
OUT = ROOT / "studio/outputs/jah/lora-jah-q1"
TRIGGER = "jahlion"

J = "in his light blue denim jacket, white t-shirt, dark navy jeans and red sneakers"
F = "in olive green military fatigues and black combat boots"
G = "in a plain white karate gi with a black belt, barefoot"
N = "in a white short-sleeved shirt with pens in the pocket, khaki trousers, brown loafers, round glasses and an ID badge on a lanyard"
B = "in a flowered beach shirt, khaki shorts and flip-flops"
C = "in a dark grey suit, white shirt and tie"
W = "plain white background"

CAPTIONS = {
    # views
    "view-side": f"{J}, standing, full body, side view facing right, looking ahead to the right, calm, {W}",
    "view-back": f"{J}, standing, full body, seen from behind, his face not visible, {W}",
    "view-back34": f"{J}, standing, full body, three-quarter back view turned to the right, looking to the right, calm, {W}",
    "view-front34": f"{J}, standing, full body, front view turned slightly to the right, looking at the viewer, calm smile, {W}",
    # outfits
    "outfit-gi": f"{G}, standing with fists on his hips, full body, front view, looking at the viewer, calm smile, {W}",
    "outfit-nerd": f"{N}, standing with paws on his hips, full body, front view, looking at the viewer, calm smile, {W}",
    "outfit-beach-glasses": f"{B} and dark sunglasses, standing with paws on his hips, full body, front view, facing the viewer, calm smile, {W}",
    "outfit-beachwear": f"{B}, standing with paws on his hips, full body, front view, looking at the viewer, calm smile, {W}",
    "outfit-corporate": f"{C}, standing with paws on his hips, full body, front view, looking at the viewer, calm smile, {W}",
    "outfit-corporate-bun": f"{C}, his mane tied up in a bun, standing, full body, front view, looking at the viewer, calm smile, {W}",
    "outfit-fatigues": f"{F}, standing with paws on his hips, full body, front view, looking at the viewer, calm smile, {W}",
    "mascot-thumbs-up": f"{J}, giving a thumbs up, full body, front view, looking at the viewer, big smile, {W}",
    "mascot-two-thumbs-up": f"{J}, giving two thumbs up, full body, front view, looking at the viewer, big open-mouthed smile, {W}",
    # scenes
    "scene-presentation": f"{C}, giving a presentation in a meeting room, pointing at a bar chart on a large screen with one paw, the other paw open, looking at the viewer, confident smile, flat office background",
    "scene-report": f"{J}, sitting at a desk holding a printed report with a line chart, scratching his mane, question marks around his head, looking at the viewer, puzzled, flat office background",
    "ill-computer": f"{N}, sitting at a desk typing on a computer, a mug beside the keyboard, side view facing left, looking at the screen, not at the viewer, focused, flat office background",
    "ill-keyboard": f"{N}, typing on a keyboard at a desk, closer view from the waist up, both paws on the keys, looking at the viewer, smiling, flat office background",
    "ill-sunbathing": f"{B} and dark sunglasses, lying on his back on a striped beach towel on the sand, sunbathing, a drink with a little umbrella beside him, face turned up to the sun, relaxed smile, sea and sky behind",
    # jeans poses
    "pose-idle": f"{J}, standing relaxed, full body, front view, looking at the viewer, calm smile, {W}",
    "pose-walk": f"{J}, walking, mid-stride, full body, side view facing right, looking ahead to the right, calm, {W}",
    "pose-run": f"{J}, running, full body, side view facing right, looking ahead to the right, determined, {W}",
    "pose-dash": f"{J}, dashing forward with speed lines behind him, full body, side view facing right, looking ahead to the right, determined smile, {W}",
    "pose-turn-step": f"{J}, halfway through turning around, legs apart, arms a little out for balance, full body, body facing the viewer, head and eyes turned to the left, looking left, calm, {W}",
    "pose-jump-takeoff": f"{J}, pushing off the ground into a jump, full body, three-quarter view facing right, looking ahead to the right, determined, {W}",
    "pose-jump-air": f"{J}, in the air mid-jump, knees tucked up, fists up, full body, three-quarter view facing right, looking ahead, happy, {W}",
    "pose-landing": f"{J}, landing from a jump, knees bent, arms out, full body, side view facing right, looking ahead to the right, calm, {W}",
    "pose-crouch": f"{J}, crouching on one knee, full body, three-quarter view facing right, looking ahead to the right, calm, {W}",
    "pose-ultra-low-crouch": f"{J}, squatting very low to the ground, full body, side view facing right, looking ahead to the right, calm, {W}",
    "pose-wall-slide": f"{J}, sliding down a blue wall on the left, one paw and one foot against the wall, full body, looking to the right, calm, {W} with a blue wall at the left edge",
    "pose-sit": f"{J}, sitting cross-legged on the floor, paws on his knees, full body, front view, looking at the viewer, relaxed smile, {W}",
    "pose-wave": f"{J}, waving hello with one paw raised high, full body, front view, looking at the viewer, laughing, {W}",
    "pose-head-scratch": f"{J}, scratching his mane with one paw, full body, front view, looking at the viewer, puzzled, {W}",
    "pose-roar": f"{J}, roaring with his mouth wide open, leaning forward, feet planted wide, full body, side view facing right, looking ahead to the right, fierce, {W}",
    "pose-blaze": f"{J}, powering up in a wide stance, both fists clenched at his sides, full body, front view, looking at the viewer, determined, {W}",
    "pose-punch": f"{J}, throwing a straight punch to the right, full body, three-quarter view facing right, looking at his target to the right, not at the viewer, determined, {W}",
    "pose-roundhouse-kick": f"{J}, a high roundhouse kick to the right, full body, three-quarter view facing right, looking at his target to the right, not at the viewer, determined, {W}",
    "pose-defend-standing": f"{J}, standing guard with both fists raised in front of his face, full body, three-quarter view facing right, looking to the right between his fists, not at the viewer, focused, {W}",
    "pose-defend-crouch": f"{J}, kneeling guard with both forearms raised in front of his face, full body, three-quarter view facing right, looking to the right, not at the viewer, focused, {W}",
    "pose-hurt": f"{J}, flinching from a hit, one eye shut, a tear on his cheek, full body, three-quarter view facing right, wincing, {W}",
    "pose-dazed": f"{J}, standing dizzy, spiral eyes, stars circling his head, full body, front view, dazed, {W}",
    "pose-knocked-out": f"{J}, lying knocked out on his back, one spiral eye, stars circling his head, full body, dazed, {W}",
    "pose-aim-blowpipe": f"{J}, aiming a bamboo blowpipe to the right, full body, three-quarter view facing right, one eye on the target to the right, not at the viewer, focused, {W}",
    "pose-blow-blowpipe": f"{J}, blowing into a bamboo blowpipe pointed to the right, full body, three-quarter view facing right, looking along the pipe to the right, not at the viewer, focused, {W}",
    # fatigues poses
    "fatigues-aim-blowpipe": f"{F}, aiming a bamboo blowpipe to the right, full body, three-quarter view facing right, one eye on the target to the right, not at the viewer, focused frown, {W}",
    "fatigues-blow-blowpipe": f"{F}, blowing into a bamboo blowpipe pointed to the right, full body, three-quarter view facing right, looking along the pipe to the right, not at the viewer, focused, {W}",
    "fatigues-punch": f"{F}, throwing a straight punch to the right, full body, three-quarter view facing right, looking at his target to the right, not at the viewer, determined, {W}",
    "fatigues-roundhouse-kick": f"{F}, a high roundhouse kick to the right, full body, three-quarter view facing right, looking at his target to the right, not at the viewer, determined, {W}",
    "fatigues-defend-standing": f"{F}, standing guard with both fists raised in front of his face, full body, three-quarter view facing right, looking to the right between his fists, not at the viewer, angry frown, {W}",
    "fatigues-defend-crouch": f"{F}, kneeling guard with both forearms raised, full body, three-quarter view facing right, looking to the right, not at the viewer, focused, {W}, a white box at the right edge",
    "fatigues-hurt": f"{F}, flinching from a hit, one eye shut, a tear on his cheek, full body, three-quarter view facing right, wincing, {W}",
    "fatigues-dazed": f"{F}, standing dizzy, spiral eyes, stars circling his head, full body, front view, dazed, {W}",
    "fatigues-knocked-out": f"{F}, lying knocked out on his back, one spiral eye, stars circling his head, full body, dazed, {W}",
    # gi
    "gi-view-side": f"{G}, standing, full body, side view facing right, looking ahead to the right, calm, {W}",
    "gi-view-back": f"{G}, standing, full body, seen from behind, his face not visible, {W}",
    "gi-pose-stance": f"{G}, fighting stance with both fists raised, knees bent, full body, side view facing right, looking ahead to the right, not at the viewer, focused, {W}",
    "gi-pose-walk": f"{G}, walking, mid-stride, full body, side view facing right, looking ahead to the right, calm, {W}",
    "gi-pose-roar": f"{G}, roaring with his mouth wide open, leaning forward, full body, side view facing right, looking ahead to the right, fierce, {W}",
    "gi-pose-blaze": f"{G}, powering up in a wide stance, fists clenched, full body, three-quarter view facing right, looking ahead, determined, {W}",
    "gi-pose-turn-step": f"{G}, halfway through turning around, legs apart, arms a little out for balance, full body, body facing the viewer, head turned to the left, looking left, calm, {W}",
    # nerd
    "nerd-view-side": f"{N}, standing, full body, side view facing right, looking ahead to the right, calm, {W}",
    "nerd-view-back": f"{N}, standing, full body, seen from behind, his face not visible, {W}",
    "nerd-pose-stance": f"{N}, fighting stance with both fists raised, knees bent, full body, side view facing right, looking ahead to the right, not at the viewer, focused, {W}",
    "nerd-pose-walk": f"{N}, walking, mid-stride, full body, three-quarter view facing right, looking ahead to the right, calm smile, {W}",
    "nerd-pose-roar": f"{N}, roaring with his mouth wide open, leaning forward, full body, side view facing right, looking ahead to the right, fierce, {W}",
    "nerd-pose-blaze": f"{N}, powering up in a wide stance, fists clenched, full body, three-quarter view facing right, looking at the viewer, determined, {W}",
    "nerd-pose-turn-step": f"{N}, halfway through turning around, legs apart, arms a little out for balance, full body, body facing the viewer, head turned a little to the left, looking at the viewer, calm, {W}",
    # expressions (face-*.png, once picked from jah-faces-1)
    "face-laugh": f"{J}, standing, full body, front view, laughing out loud, eyes squeezed shut, mouth wide open, {W}",
    "face-surprised": f"{J}, standing, full body, front view, looking at the viewer, surprised, eyebrows raised, small round open mouth, {W}",
    "face-sulky": f"{J}, standing, full body, front view, looking away to the side, not at the viewer, sulky, pouting, {W}",
    "face-sleepy": f"{J}, standing, full body, front view, sleepy, eyes half closed, yawning with one paw over his mouth, {W}",
}
LEAVE_OUT = {"expressions", "turnaround"}  # sheets: several small figures in one image
NO_MIRROR = set()


def swap_sides(text):
    return re.sub(r"\b(left|right)\b", lambda m: "right" if m.group(1) == "left" else "left", text)


def main():
    mirror = "--no-mirror" not in sys.argv
    files = {p.stem: p for p in sorted(PICKS.glob("*.png")) if p.stem not in LEAVE_OUT}
    missing = sorted(set(files) - set(CAPTIONS))
    if missing:
        sys.exit(f"no caption for: {', '.join(missing)}")
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "targets").mkdir(parents=True)
    rows, n = [], 0
    for stem, src in files.items():
        img = Image.open(src).convert("RGB")
        cap = f"{TRIGGER} {CAPTIONS[stem]}."
        pairs = [(img, cap, stem)]
        if mirror and stem not in NO_MIRROR:
            pairs.append((ImageOps.mirror(img), swap_sides(cap), stem + " (mirrored)"))
        for im, c, label in pairs:
            n += 1
            im.save(OUT / "targets" / f"{n:03d}.png")
            (OUT / "targets" / f"{n:03d}.txt").write_text(c, encoding="utf8")
            if not label.endswith("(mirrored)"):
                rows.append(f"<figure><img loading=lazy src='targets/{n:03d}.png'><figcaption><b>{html.escape(label)}</b><br>{html.escape(c)}</figcaption></figure>")
    page = ("<!doctype html><meta charset=utf-8><title>jah-q1 captions</title><style>body{font:14px sans-serif;margin:16px}"
            "main{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}img{width:100%;border:1px solid #ccc}"
            "figcaption{font-size:12px;line-height:1.35}</style>"
            f"<h1>jah-q1: {len(rows)} pictures, {n} with mirrors</h1><p>Each mirrored copy has left and right swapped in its caption; only the originals are shown.</p><main>"
            + "".join(rows) + "</main>")
    (OUT / "captions.html").write_text(page, encoding="utf8")
    print(f"{len(rows)} pictures, {n} training images in {OUT}")


if __name__ == "__main__":
    main()
