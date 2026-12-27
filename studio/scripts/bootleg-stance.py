"""Bootleg Dalva's fighting stance from ONE drawing, moved with King's measured motion. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/bootleg-stance.py C:/Games/Pulp-Fight/chars/King
Drawn in two sheets, her gloves, hair and back foot changed between frames. Here the back foot is pinned, the tip of the front foot lifts and
taps, and the body rises and sinks, all by as much as King's; every pixel comes from the same drawing.
Writes studio/outputs/last-fare/bootleg-3/qwen/stance-{1,2}-one/, in the same layout as the drawn sheets.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "studio/scripts"), str(ROOT.parent / "jaime/research/ikemen")]
import ikemen_sff  # noqa: E402

moves = import_module("bootleg-moves")
Z = 3.7  # King's pixels in her drawing's pixels
MASTERS = [("2", "stance-1-face", 4), ("2", "stance-1-outfit", 5)]  # their first frame


def motion(folder):
    """Head and front toe heights of King's seven stance drawings"""
    out = []
    for (im, (_, ay)) in (ikemen_sff.read(folder / "Sprite.sff", {(0, i)}, None)[0, i] for i in range(7)):
        ys, xs = np.nonzero(np.array(im)[..., 3])
        low = ys > im.height * .86
        mid = (xs[low].min() + xs[low].max()) / 2
        out.append(((ys.min() - ay) * Z, (ys[low & (xs >= mid)].max() - ay) * Z))
    return out


def smooth(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    king = motion(Path(sys.argv[1]))
    guides = {n: json.loads((moves.LAST / f"bootleg-2-guides/stance-{n}.anim.json").read_text("utf-8")) for n in (1, 2)}
    for v, pick in enumerate(MASTERS, 1):
        cell, x0, y0, s, _ = next(moves.frames(moves.nth(*pick), guides[1]))
        src = np.array(cell).astype(float)
        bg = np.median(src[:4].reshape(-1, 3), 0)
        ink = np.abs(src - bg).max(-1) > 40
        ys, xs = np.nonzero(ink)
        gx, gy = xs / s + x0, ys / s + y0  # around her axis
        toe = gy[(gx > 25) & (gy > -80)].max()
        sole = gy[gx < 15].max()
        print(f"version {v}: back sole {sole:.0f}, front toe {toe:.0f}, King's front toe {[round(k[1]) for k in king]}")
        for sheet, first in ((1, 0), (2, 4)):
            a = guides[sheet]
            out = np.tile(bg, (1024, 1024, 1))
            for n, c in enumerate(a["cells"]):
                f = (first + n) % 7
                body, front = king[f][0] - king[0][0], king[f][1] + sole - 2 * Z - toe  # as far above the back sole as King's (his is 2 pixels under the axis)
                X, Y = np.meshgrid(np.arange(512), np.arange(512))
                px, py = (X + c["dx"]) / a["scale"] + a["left"], (Y + c["dy"]) / a["scale"] + a["top"]
                q = py.copy()
                for _ in range(4):  # where each new pixel came from
                    side = 1 / (1 + np.exp(-(px - 18) / 7))  # 0 back leg, 1 front leg
                    back = body * (1 - smooth(q, -215, -35))
                    fore = body + (front - body) * smooth(q, -175, -55)
                    q = py - (back * (1 - side) + fore * side)
                u, w = (px - x0) * s, (q - y0) * s
                i, j = np.floor(u).astype(int), np.floor(w).astype(int)
                fu, fw = (u - i)[..., None], (w - j)[..., None]
                ok = (i >= 0) & (j >= 0) & (i < src.shape[1] - 1) & (j < src.shape[0] - 1)
                i, j = np.clip(i, 0, src.shape[1] - 2), np.clip(j, 0, src.shape[0] - 2)
                val = (src[j, i] * (1 - fu) + src[j, i + 1] * fu) * (1 - fw) + (src[j + 1, i] * (1 - fu) + src[j + 1, i + 1] * fu) * fw
                out[n // 2 * 512:n // 2 * 512 + 512, n % 2 * 512:n % 2 * 512 + 512] = np.where(ok[..., None], val, bg)
            d = moves.LAST / f"bootleg-3/qwen/stance-{sheet}-one"
            d.mkdir(parents=True, exist_ok=True)
            Image.fromarray(out.round().astype(np.uint8)).save(d / f"stance-{sheet}-one_{v:05d}_.png")


if __name__ == "__main__":
    main()
