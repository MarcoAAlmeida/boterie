"""Closes King's front hand in the guide pictures for Óscar. Used by oscar-full.py (guides).
King's fingertips stick out of his glove, and the model drew that loose fist as an open hand, whatever the words said (pages 1 to 3, 2027-01-01).
The three drawings of that hand are looked for in every sprite, pixel by pixel, and covered with his closed back hand from 20,0. King's own files don't change."""
import numpy as np
from PIL import Image
HANDS = {(20, 0): (55, 0, 70, 14), (0, 0): (34, 0, 47, 12), (10, 1): (45, 8, 59, 20)}; FIST = (20, 0), (40, 2, 52, 13)
def rgba(im): return np.array(im.convert("RGBA")).astype(int)
def hand(a):
    """Glove and skin: redder than blue, and not hair."""
    r, g, b, t = a[..., 0], a[..., 1], a[..., 2], a[..., 3]; return (t > 0) & (r > b + 25) & ~((g > 150) & (b < 110))
def cut(sprites, k, box):
    x, y, x2, y2 = box; a = rgba(sprites[k][0])[y:y2, x:x2]; m = hand(a); ys, xs = np.where(m); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def close(sprites, keys):
    """The sprites with that hand closed, and for which of them it was found."""
    kinds, (fist, fm), new, found = [cut(sprites, k, b) for k, b in HANDS.items()], cut(sprites, *FIST), dict(sprites), {}
    for k in keys:
        im, axis = sprites[k]; a = rgba(im); best = (0, None)
        for n, (h, m) in enumerate(kinds):
            H, W = m.shape
            if a.shape[0] < H or a.shape[1] < W: continue
            ys, xs = np.where(m); hit = np.zeros((a.shape[0] - H + 1, a.shape[1] - W + 1))
            for y, x in zip(ys, xs): hit += (a[y:y + hit.shape[0], x:x + hit.shape[1]] == h[y, x]).all(-1)
            hit /= len(ys); i = np.unravel_index(hit.argmax(), hit.shape); best = max(best, (hit[i], (n, *map(int, i))), key=lambda b: b[0])
        found[k] = round(float(best[0]), 2)
        if best[0] < .8: continue
        n, y, x = best[1]; h, m = kinds[n]; H, W = m.shape; part = a[y:y + H, x:x + W]; part[m] = 0
        gy, gx = y + H - fm.shape[0], x; gy, gx = max(0, gy), min(gx, a.shape[1] - fm.shape[1]); a[gy:gy + fm.shape[0], gx:gx + fm.shape[1]][fm] = fist[fm]; new[k] = (Image.fromarray(a.astype("uint8")), axis)
    return new, found
