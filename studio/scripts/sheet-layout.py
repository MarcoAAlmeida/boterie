"""Draws the stick-figure layout of a character sheet, in OpenPose's own colours, for an SDXL OpenPose ControlNet.

Usage: python -X utf8 studio/scripts/sheet-layout.py <out.png>
Large face on the left, then the whole figure from the front, the side and the back. The proportions are those of the template at
https://gist.github.com/chewtoys/a1b26844975531c620bf47a7342d8bf8. As there, the back view has only the two ears for a head.
"""
import math
import sys

from PIL import Image, ImageDraw

SIZE = 1344, 768
LIMBS = [(2, 3), (2, 6), (3, 4), (4, 5), (6, 7), (7, 8), (2, 9), (9, 10), (10, 11), (2, 12), (12, 13), (13, 14), (2, 1), (1, 15), (15, 17), (1, 16), (16, 18)]
COLOURS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0), (0, 255, 85), (0, 255, 170), (0, 255, 255),
           (0, 170, 255), (0, 85, 255), (0, 0, 255), (85, 0, 255), (170, 0, 255), (255, 0, 255), (255, 0, 170), (255, 0, 85)]
# joints from the neck: 1 nose, 2 neck, 3-5 right arm, 6-8 left arm, 9-11 right leg, 12-14 left leg, 15-16 eyes, 17-18 ears
FRONT = {1: (0, -23), 2: (0, 0), 3: (-16, 0), 4: (-22, 31), 5: (-25, 60), 6: (16, 0), 7: (22, 31), 8: (25, 60), 9: (-10, 57), 10: (-12, 111), 11: (-14, 167),
         12: (10, 57), 13: (12, 111), 14: (14, 167), 15: (-4, -27), 16: (4, -27), 17: (-9, -25), 18: (9, -25)}
SIDE = {1: (-13, -22), 2: (0, 0), 6: (1, 1), 7: (4, 32), 8: (-1, 60), 3: (-1, 1), 9: (-1, 57), 10: (-3, 111), 11: (1, 167), 12: (1, 57), 13: (-1, 111), 14: (3, 167),
        16: (-10, -26), 18: (0, -24)}
MIRROR = {3: 6, 4: 7, 5: 8, 6: 3, 7: 4, 8: 5, 9: 12, 10: 13, 11: 14, 12: 9, 13: 10, 14: 11, 17: 18, 18: 17}
BACK = {MIRROR.get(k, k): p for k, p in FRONT.items() if k not in (1, 15, 16)}
FACE = {1: (-16, -30), 2: (0, 0), 3: (-24, 7), 6: (26, 5), 15: (-20, -37), 16: (-9, -37), 18: (5, -33)}  # turned a little, one earring showing


def draw(d, pose, x, y, scale, width):
    at = {k: (x + px * scale, y + py * scale) for k, (px, py) in pose.items()}
    for (a, b), c in zip(LIMBS, COLOURS):
        if a in at and b in at:
            (ax, ay), (bx, by) = at[a], at[b]
            n = math.hypot(bx - ax, by - ay) or 1
            ox, oy = (ay - by) / n * width / 2, (bx - ax) / n * width / 2
            mx, my = (ax + bx) / 2, (ay + by) / 2
            d.polygon([(ax, ay), (ax * .85 + mx * .15 + ox, ay * .85 + my * .15 + oy), (bx * .85 + mx * .15 + ox, by * .85 + my * .15 + oy), (bx, by),
                       (bx * .85 + mx * .15 - ox, by * .85 + my * .15 - oy), (ax * .85 + mx * .15 - ox, ay * .85 + my * .15 - oy)], fill=tuple(int(v * .6) for v in c))
    for k, (px, py) in at.items():
        r = width * .55
        d.ellipse([px - r, py - r, px + r, py + r], fill=COLOURS[k - 1])


def main():
    big = Image.new("RGB", (SIZE[0] * 3, SIZE[1] * 3))
    d = ImageDraw.Draw(big)
    draw(d, FACE, 275 * 3, 545 * 3, 8.2 * 3, 11 * 3)
    for pose, x in ((FRONT, 690), (SIDE, 940), (BACK, 1180)):
        draw(d, pose, x * 3, 138 * 3, 3.0 * 3, 8 * 3)
    big.resize(SIZE, Image.LANCZOS).save(sys.argv[1])


main()
