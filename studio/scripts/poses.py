"""Chibi @jah pose skeletons, drawn two ways from the same joint data (runs locally).

Usage: python studio/scripts/poses.py [version]   (e.g. v2: writes to poses/v2/ so a sheet under review isn't overwritten)
Writes studio/outputs/jah/poses/<pose>-block.png (block-mannequin sketch for Marco),
<pose>-openpose.png (OpenPose image for ControlNet) and sheet.jpg.

Block style (Marco, 2026-11-17): oval head, rectangle torso, single-line limbs
with implied elbows/knees, ellipse hands, triangle feet, ground line; plus a
tail so he reads as a lion. OpenPose style: 18 COCO keypoints on black with the
standard limb colors.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
import sys
OUT = ROOT / "studio/outputs/jah/poses" / (sys.argv[1] if len(sys.argv) > 1 else "")  # optional version subfolder
W, H = 832, 1216
HEAD_R = 150  # chibi: head about as tall as the torso

# Base pose: standing, facing the viewer. "R" is his right (image left).
BASE = {
    "head": (416, 400), "neck": (416, 560),
    "r_sho": (326, 580), "l_sho": (506, 580),
    "r_elb": (300, 680), "r_wri": (290, 780),
    "l_elb": (532, 680), "l_wri": (542, 780),
    "r_hip": (356, 790), "l_hip": (476, 790),
    "r_knee": (366, 900), "r_ank": (366, 1090),
    "l_knee": (466, 900), "l_ank": (466, 1090),
    "feet": (-1, 1), "ground": 1100, "facing": "front", "props": [],
}


def shift(d, dy, keys=("head", "neck", "r_sho", "l_sho", "r_elb", "r_wri", "l_elb", "l_wri", "r_hip", "l_hip")):
    return {k: (d[k][0], d[k][1] + dy) for k in keys}


SIT = shift(BASE, 110)  # upper body lowered for sitting poses

POSES = {
    "stand": {},
    "wave": {"l_elb": (580, 500), "l_wri": (600, 380)},
    "cheer-jump": {"r_elb": (280, 470), "r_wri": (270, 360), "l_elb": (552, 470), "l_wri": (562, 360),
                   "r_knee": (340, 880), "r_ank": (380, 990), "l_knee": (492, 880), "l_ank": (452, 990)},
    "thumbs-up": {"r_elb": (300, 680), "r_wri": (330, 560)},
    "sit-guitar": {**SIT, "r_elb": (330, 800), "r_wri": (400, 850), "l_elb": (560, 760), "l_wri": (620, 720),
                   "r_knee": (300, 960), "r_ank": (250, 1060), "l_knee": (532, 960), "l_ank": (582, 1060),
                   "ground": 1070, "props": [("ellipse", 420, 860, 90, 70), ("line", 470, 830, 690, 700)]},
    # Paw stays outside the big head: stem from the mouth corner, paw under the bowl.
    "sit-pipe": {**SIT, "r_elb": (290, 790), "r_wri": (270, 700), "l_elb": (540, 780), "l_wri": (560, 880),
                 "r_knee": (330, 960), "r_ank": (430, 1050), "l_knee": (500, 960), "l_ank": (400, 1060),
                 "ground": 1070, "props": [("line", 370, 610, 285, 665), ("ellipse", 275, 668, 18, 14)]},
    "bass": {"l_elb": (560, 640), "l_wri": (630, 600), "r_elb": (320, 690), "r_wri": (400, 760),
             "props": [("ellipse", 420, 770, 80, 60), ("line", 460, 750, 700, 560)]},
    "drums": {**shift(BASE, 70), "r_elb": (300, 700), "r_wri": (250, 620), "l_elb": (532, 700), "l_wri": (582, 620),
              "r_knee": (340, 930), "r_ank": (340, 1060), "l_knee": (492, 930), "l_ank": (492, 1060),
              "ground": 1070, "props": [("line", 250, 620, 300, 560), ("line", 582, 620, 532, 560),
                                         ("rect", 356, 860, 476, 900), ("ellipse", 230, 900, 70, 25),
                                         ("ellipse", 602, 900, 70, 25)]},
    "keys": {"r_elb": (320, 700), "r_wri": (360, 790), "l_elb": (512, 700), "l_wri": (472, 790),
             "props": [("rect", 250, 790, 582, 830), ("line", 300, 830, 300, 1090), ("line", 532, 830, 532, 1090)]},
    "sing-mic": {"r_elb": (310, 640), "r_wri": (380, 480), "l_elb": (560, 620), "l_wri": (640, 560),
                 "props": [("ellipse", 392, 462, 16, 16), ("line", 385, 478, 375, 520)]},
    "dj": {"head": (430, 405), "r_elb": (320, 690), "r_wri": (350, 800), "l_elb": (512, 690), "l_wri": (500, 780),
           "props": [("rect", 230, 810, 602, 900), ("ellipse", 330, 805, 60, 12), ("ellipse", 500, 805, 60, 12)]},
    "walk-right": {"head": (430, 400), "facing": "right",
                   "r_sho": (400, 580), "l_sho": (432, 580), "r_hip": (400, 790), "l_hip": (432, 790),
                   "l_elb": (450, 680), "l_wri": (490, 750), "r_elb": (385, 680), "r_wri": (360, 750),
                   "r_knee": (380, 900), "r_ank": (330, 1090), "l_knee": (460, 900), "l_ank": (500, 1085),
                   "feet": (1, 1)},
}


LEG = 0.65  # chibi legs: shorter than the joint lists above (Marco, 2026-11-17)
JOINTS = ["head", "neck", "r_sho", "l_sho", "r_elb", "r_wri", "l_elb", "l_wri",
          "r_hip", "l_hip", "r_knee", "r_ank", "l_knee", "l_ank"]
# One colour per pose for objects; only the figure itself is black.
PROP_COLOR = {"sit-guitar": "#c0662b", "bass": "#c0662b", "sit-pipe": "#8b5a2b", "drums": "#d23c3c",
              "keys": "#2f6fd0", "sing-mic": "#4f7f9f", "dj": "#7b3fbf"}


def full(name):
    p = {**BASE, **POSES[name]}
    p["prop_color"] = PROP_COLOR.get(name, "#c0662b")
    # shorten the legs towards the hips, then lower the figure so the feet keep
    # their height above the ground (standing stays standing, jumping stays up)
    low_before = max(p["r_ank"][1], p["l_ank"][1])
    for side in ("r", "l"):
        hx_, hy_ = p[f"{side}_hip"]
        for j in ("knee", "ank"):
            x, y = p[f"{side}_{j}"]
            p[f"{side}_{j}"] = (hx_ + (x - hx_) * LEG, hy_ + (y - hy_) * LEG)
    dy = low_before - max(p["r_ank"][1], p["l_ank"][1])
    for j in JOINTS:
        p[j] = (p[j][0], p[j][1] + dy)
    moved = []
    for kind, *a in p["props"]:
        if kind == "ellipse":
            a = [a[0], a[1] + dy, a[2], a[3]]
        else:  # line / rect: x1, y1, x2, y2
            a = [a[0], a[1] + dy, a[2], a[3] + dy]
        moved.append((kind, *a))
    p["props"] = moved
    hx, hy = p["head"]
    if p["facing"] == "front":
        p.update(nose=(hx, hy + 40), r_eye=(hx - 45, hy), l_eye=(hx + 45, hy),
                 r_ear=(hx - 110, hy - 10), l_ear=(hx + 110, hy - 10))
    else:  # facing image right: only his left eye and ear are visible
        p.update(nose=(hx + 70, hy + 40), r_eye=None, l_eye=(hx + 45, hy - 5),
                 r_ear=None, l_ear=(hx - 40, hy - 10))
    return p


def draw_block(p):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    k, lw = "black", 8
    d.line([(40, p["ground"]), (W - 40, p["ground"])], fill=k, width=4)
    sc = ((p["r_sho"][0] + p["l_sho"][0]) / 2, (p["r_sho"][1] + p["l_sho"][1]) / 2)
    hc = ((p["r_hip"][0] + p["l_hip"][0]) / 2, (p["r_hip"][1] + p["l_hip"][1]) / 2)
    side_view = p["facing"] != "front"
    # tail: drawn first so the body covers its base, and always behind him.
    # Front view: peeks out at his left side, waist height, curling up.
    # Side view: leaves the back (opposite to where he faces) and curls up.
    if side_view:
        back = -1 if p["facing"] == "right" else 1
        bx, by = hc[0] + back * 35, hc[1] - 10
        pts = [(bx, by), (bx + back * 80, by + 40), (bx + back * 160, by + 20), (bx + back * 185, by - 50)]
    else:
        sx = max(p["l_sho"][0], p["l_hip"][0]) - 20
        wy = (p["l_sho"][1] + 2 * p["l_hip"][1]) / 3
        pts = [(sx, wy), (sx + 70, wy - 10), (sx + 110, wy - 60), (sx + 115, wy - 120)]
    d.line(pts, fill=k, width=6, joint="curve")
    tx, ty = pts[-1]
    d.polygon([(tx - 16, ty + 6), (tx, ty - 34), (tx + 16, ty + 6)], fill="white", outline=k, width=5)  # tuft
    # limbs: implied elbows and knees; in side view the arms start on the centreline
    near = ("l" if p["facing"] == "right" else "r") if side_view else None
    for side in ("r", "l"):
        hip = hc if side_view else p[f"{side}_hip"]
        d.line([hip, p[f"{side}_knee"], p[f"{side}_ank"]], fill=k, width=lw, joint="curve")
        if side != near:  # front view: both arms; side view: only the far arm, behind the torso
            sho = sc if side_view else p[f"{side}_sho"]
            d.line([sho, p[f"{side}_elb"], p[f"{side}_wri"]], fill=k, width=lw, joint="curve")
    if side_view:  # thin torso: a rectangle along the neck-to-hip axis
        ax, ay = hc[0] - sc[0], hc[1] - sc[1]
        n = math.hypot(ax, ay)
        ox, oy = -ay / n * 40, ax / n * 40
        d.polygon([(sc[0] + ox, sc[1] + oy), (sc[0] - ox, sc[1] - oy), (hc[0] - ox, hc[1] - oy), (hc[0] + ox, hc[1] + oy)],
                  fill="white", outline=k, width=lw)
    else:
        d.polygon([p["r_sho"], p["l_sho"], p["l_hip"], p["r_hip"]], fill="white", outline=k, width=lw)
    d.line([p["neck"], sc], fill=k, width=lw)
    if near:  # near arm in front of the torso, from a shoulder point inside it
        sho = (sc[0], sc[1] + 30)
        d.line([sho, p[f"{near}_elb"], p[f"{near}_wri"]], fill=k, width=lw, joint="curve")
        d.ellipse([sho[0] - 9, sho[1] - 9, sho[0] + 9, sho[1] + 9], fill=k)
    for side in ("r", "l"):
        x, y = p[f"{side}_wri"]
        d.ellipse([x - 24, y - 20, x + 24, y + 20], fill="white", outline=k, width=6)
    for side, dirx in zip(("r", "l"), p["feet"]):
        x, y = p[f"{side}_ank"]
        d.polygon([(x, y - 18), (x + dirx * 60, y + 10), (x - dirx * 12, y + 10)], fill="white", outline=k, width=6)
    hx, hy = p["head"]
    d.ellipse([hx - HEAD_R, hy - HEAD_R * 1.05, hx + HEAD_R, hy + HEAD_R * 1.05], fill="white", outline=k, width=lw)
    # muzzle: shows where he faces (front: centred low on the face; side: a bump)
    if side_view:
        fx = 1 if p["facing"] == "right" else -1
        mx, my = hx + fx * (HEAD_R - 20), hy + 50
        d.ellipse([mx - 48, my - 34, mx + 48, my + 34], fill="white", outline=k, width=6)
    else:
        d.ellipse([hx - 45, hy + 35, hx + 45, hy + 90], outline=k, width=5)
    for prop in p["props"]:
        kind, *a = prop
        c = p["prop_color"]
        if kind == "line":
            d.line(a, fill=c, width=7)
        elif kind == "ellipse":
            cx, cy, rx, ry = a
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=c, width=6)
        elif kind == "rect":
            d.rectangle(a, outline=c, width=6)
    return im


# OpenPose (COCO 18) order and the standard drawing colours.
KP = ["nose", "neck", "r_sho", "r_elb", "r_wri", "l_sho", "l_elb", "l_wri", "r_hip", "r_knee", "r_ank",
      "l_hip", "l_knee", "l_ank", "r_eye", "l_eye", "r_ear", "l_ear"]
LIMBS = [(2, 3), (2, 6), (3, 4), (4, 5), (6, 7), (7, 8), (2, 9), (9, 10), (10, 11), (2, 12), (12, 13),
         (13, 14), (2, 1), (1, 15), (15, 17), (1, 16), (16, 18)]
COLORS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0),
          (0, 255, 85), (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255), (0, 0, 255), (85, 0, 255),
          (170, 0, 255), (255, 0, 255), (255, 0, 170), (255, 0, 85)]


def draw_openpose(p):
    im = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(im)
    pts = [p[k] for k in KP]
    stick = 10
    for i, (a, b) in enumerate(LIMBS):
        pa, pb = pts[a - 1], pts[b - 1]
        if pa is None or pb is None:
            continue
        (x1, y1), (x2, y2) = pa, pb
        length = math.hypot(x2 - x1, y2 - y1)
        ang = math.atan2(y2 - y1, x2 - x1)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        poly = []
        for t in range(0, 360, 15):  # ellipse along the limb, like the reference renderer
            r = math.radians(t)
            ex, ey = (length / 2) * math.cos(r), stick * math.sin(r)
            poly.append((cx + ex * math.cos(ang) - ey * math.sin(ang), cy + ex * math.sin(ang) + ey * math.cos(ang)))
        d.polygon(poly, fill=tuple(int(c * 0.6) for c in COLORS[i]))
    for i, pt in enumerate(pts):
        if pt is not None:
            d.ellipse([pt[0] - 8, pt[1] - 8, pt[0] + 8, pt[1] + 8], fill=COLORS[i])
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tw, th = 208, 304
    names = list(POSES)
    cols = 4
    sheet = Image.new("RGB", (cols * 2 * tw, ((len(names) + cols - 1) // cols) * th), (230, 230, 230))
    for i, name in enumerate(names):
        p = full(name)
        b, o = draw_block(p), draw_openpose(p)
        b.save(OUT / f"{name}-block.png")
        o.save(OUT / f"{name}-openpose.png")
        x, y = (i % cols) * 2 * tw, (i // cols) * th
        sheet.paste(b.resize((tw, th)), (x, y))
        sheet.paste(o.resize((tw, th)), (x + tw, y))
        ImageDraw.Draw(sheet).text((x + 6, y + 6), name, fill="black")
    sheet.save(OUT / "sheet.jpg", quality=90)
    print(f"{len(names)} poses in {OUT}")


if __name__ == "__main__":
    main()
