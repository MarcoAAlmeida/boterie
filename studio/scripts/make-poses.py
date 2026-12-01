"""Draws OpenPose-style skeletons (COCO 18 keypoints, standard colours, black background) in
chibi proportions, facing right, as the second input image for Qwen-Image-Edit pose frames.

Usage: python studio/scripts/make-poses.py            -> studio/characters/atelier/poses/*.png
                                                         plus poses/sheet.png (all frames)

Keypoints: 0 nose, 1 neck, 2-4 right shoulder/elbow/wrist, 5-7 left shoulder/elbow/wrist,
8-10 right hip/knee/ankle, 11-13 left hip/knee/ankle, 14/15 right/left eye, 16/17 right/left ear.
She faces right, so her left side is the near side: the right eye and ear are hidden.
The run cycle has 4 key poses (contact, down, passing, up); frames 5-8 repeat them with the
legs and arms swapped, which is the other half of the stride.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio" / "characters" / "atelier" / "poses"
W, H = 880, 1184

LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12),
         (12, 13), (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)]
COLOURS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0),
           (0, 255, 0), (0, 255, 85), (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255),
           (0, 0, 255), (85, 0, 255), (170, 0, 255), (255, 0, 255), (255, 0, 170), (255, 0, 85)]


def head(dx=0, dy=0):
    # big chibi head: nose, left eye, left ear (right ones hidden), neck
    return {0: (545 + dx, 350 + dy), 15: (505 + dx, 290 + dy), 17: (375 + dx, 300 + dy),
            1: (450 + dx, 480 + dy)}


def body(dx=0, dy=0):
    return {2: (440 + dx, 500 + dy), 5: (455 + dx, 500 + dy), 8: (435 + dx, 720 + dy), 11: (450 + dx, 720 + dy)}


def pose(hd, bd, near_arm, far_arm, near_leg, far_leg):
    """near = her left (keypoints 5-7, 11-13), far = her right (2-4, 8-10)."""
    k = {**hd, **bd}
    k[6], k[7] = near_arm
    k[3], k[4] = far_arm
    k[12], k[13] = near_leg
    k[9], k[10] = far_leg
    return k


def swap(k):
    """Same pose with the near and far limbs exchanged: the other half of the stride."""
    m = dict(k)
    for a, b in [(3, 6), (4, 7), (9, 12), (10, 13)]:
        m[a], m[b] = k[b], k[a]
    return m


FRAMES = {
    "idle-1": pose(head(), body(),
                   ((470, 600), (475, 690)), ((425, 600), (420, 690)),
                   ((455, 910), (455, 1100)), ((432, 910), (430, 1100))),
    "idle-2": pose(head(0, 10), body(0, 8),
                   ((475, 606), (482, 694)), ((420, 606), (413, 694)),
                   ((455, 912), (455, 1100)), ((432, 912), (430, 1100))),
}
run = {
    "contact": pose(head(30, 0), body(15, 0),
                    ((390, 590), (355, 660)), ((510, 580), (565, 560)),
                    ((525, 880), (590, 1080)), ((385, 880), (300, 1010))),
    "down": pose(head(30, 20), body(15, 20),
                 ((405, 605), (385, 675)), ((490, 600), (540, 600)),
                 ((505, 905), (465, 1100)), ((400, 890), (330, 960))),
    "passing": pose(head(30, 0), body(15, 0),
                    ((430, 610), (415, 665)), ((470, 610), (495, 670)),
                    ((470, 905), (455, 1100)), ((500, 850), (425, 960))),
    "up": pose(head(30, -30), body(15, -30),
               ((505, 575), (560, 550)), ((385, 585), (350, 645)),
               ((400, 860), (330, 990)), ((535, 810), (525, 950))),
}
for i, name in enumerate(["contact", "down", "passing", "up"]):
    FRAMES[f"run-{i + 1}"] = run[name]
    FRAMES[f"run-{i + 5}"] = swap(run[name])


def draw(k):
    im = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(im)
    for i, (a, b) in enumerate(LIMBS):
        if a in k and b in k:
            d.line([k[a], k[b]], fill=tuple(int(c * 0.6) for c in COLOURS[i]), width=14)
    for i, p in k.items():
        d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=COLOURS[i])
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ims = []
    for name, k in FRAMES.items():
        im = draw(k)
        im.save(OUT / f"{name}.png")
        ims.append(im)
    tw, th = W // 4, H // 4
    sheet = Image.new("RGB", (tw * 5, th * math.ceil(len(ims) / 5)), "black")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, th)), ((i % 5) * tw, (i // 5) * th))
    sheet.save(OUT / "sheet.png")
    print(f"{len(ims)} poses in {OUT}")


if __name__ == "__main__":
    main()
