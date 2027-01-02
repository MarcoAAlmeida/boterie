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
def turned(sprites):
    """5020,20, slapped: his head from 5020,30, turned to the left. His own looks down towards us, and the model kept it facing us (three tries)."""
    a, b = rgba(sprites[(5020, 20)][0]), rgba(sprites[(5020, 30)][0]); a[:13, :18] = b[:13, :18]; return sprites | {(5020, 20): (Image.fromarray(a.astype("uint8")), sprites[(5020, 20)][1])}
def dark(sprites, keys):
    """King's hair painted black, where only the back of his head is seen: in shadow it is as orange as skin, and the model drew a face there."""
    new = dict(sprites)
    for k in keys:
        im, axis = sprites[k]; a = rgba(im); r, g, b, t = a[..., 0], a[..., 1], a[..., 2], a[..., 3]; hair = (t > 0) & (r > 120) & (g > 75) & (r > b + 70) & (g > b + 15) & (r < g * 1.75)
        left, parts = {tuple(p) for p in np.argwhere(hair).tolist()}, []
        while left:
            todo, part = [left.pop()], []
            while todo:
                y, x = todo.pop(); part.append((y, x)); near = {(y + i, x + j) for i in (-1, 0, 1) for j in (-1, 0, 1)} & left; left -= near; todo += near
            parts.append(part)
        if not parts: continue
        head = np.zeros(hair.shape, bool); head[tuple(np.array(max(parts, key=len)).T)] = True; light = (r + g + b)[head]; v = 14 + 46 * (light - light.min()) / max(1, light.max() - light.min())
        a[head, :3] = np.stack([v, v, v * 1.1], -1).astype(int); new[k] = (Image.fromarray(a.astype("uint8")), axis)
    return new
