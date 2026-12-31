"""Takes something small out of a moving shot: covers it, frame by frame, with the same place from a clean frame. No GPU, no model.

The clean frame is laid over each frame by the drawing round the spot (shift, turn, zoom, shear), so the shot keeps moving.
Used by ryo-kurosawa.py for the spark that gave the first Hadouken away.
"""
import numpy as np


def blur(a, n):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(n + 1, n) if i == ax else (0, 0) for i in range(2)], "edge"), ax, dtype=np.float64)
        a = (np.take(c, range(2 * n + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * n - 1), ax)) / (2 * n + 1)
    return a.astype(np.float32)


def sample(im, x, y):
    x, y = np.clip(x, 0, im.shape[1] - 1.001), np.clip(y, 0, im.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    if im.ndim == 3:
        u, v = u[..., None], v[..., None]
    return (im[j, i] * (1 - u) + im[j, i + 1] * u) * (1 - v) + (im[j + 1, i] * (1 - u) + im[j + 1, i + 1] * u) * v


def fit(clean, frame, p, box, spot, steps=25):
    """The affine p that takes a place in frame to its place in clean, from the pixels of box outside spot(x, y)"""
    x0, y0, x1, y1 = box
    Y, X = np.mgrid[y0:y1:2, x0:x1:2].astype(np.float32)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for n in (6, 2):
        a, b = blur(clean, n), blur(frame, n)
        gy, gx = np.gradient(a)
        want, w = b[y0:y1:2, x0:x1:2], (~spot(X, Y)).astype(np.float32)
        for _ in range(steps):
            U, V = p[0] * X + p[1] * Y + p[2], p[3] * X + p[4] * Y + p[5]
            e = want - sample(a, U, V)
            k = w * 1 / (1 + (e / 25) ** 2)                      # what moved by itself counts less
            dx, dy, x, y = sample(gx, U, V), sample(gy, U, V), (X - cx) / 100, (Y - cy) / 100
            J = np.stack([dx * x, dx * y, dx, dy * x, dy * y, dy], -1).reshape(-1, 6)
            A = (J * k.reshape(-1, 1)).T @ J + np.eye(6) * 1e-3
            d = np.linalg.solve(A, (J * k.reshape(-1, 1)).T @ e.reshape(-1))
            p = p + np.array([d[0] / 100, d[1] / 100, d[2] - (d[0] * cx + d[1] * cy) / 100, d[3] / 100, d[4] / 100, d[5] - (d[3] * cx + d[4] * cy) / 100])
            if abs(d).max() < .01:
                break
    U, V = p[0] * X + p[1] * Y + p[2], p[3] * X + p[4] * Y + p[5]
    return p, float((w * abs(want - sample(a, U, V))).sum() / w.sum())


def cover(frames, order, clean, centre, reach, near=150):
    """frames[i] for i in order, each next to the one before; clean: the clean frame's number; centre: the spot in it; reach: how far it shines, in pixels.
    Returns {i: (the clean picture laid over frame i, how much of it to use, error)}"""
    grey = lambda f: np.asarray(f, np.float32).mean(2)
    c, p, out = np.asarray(frames[clean], np.float32), np.array([1, 0, 0, 0, 1, 0], float), {}
    H, W = c.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    for i in order:
        q = np.linalg.solve(np.array([[p[0], p[1]], [p[3], p[4]]]), np.array(centre) - p[[2, 5]])
        box = [int(max(0, q[0] - near)), int(max(0, q[1] - near)), int(min(W, q[0] + near)), int(min(H, q[1] + near))]
        far = lambda x, y, p=p: np.hypot(p[0] * x + p[1] * y + p[2] - centre[0], p[3] * x + p[4] * y + p[5] - centre[1])
        p, e = fit(grey(frames[clean]), grey(frames[i]), p, box, lambda x, y: far(x, y) < reach)
        d = np.hypot(p[0] * X + p[1] * Y + p[2] - centre[0], p[3] * X + p[4] * Y + p[5] - centre[1])
        out[i] = (sample(c, p[0] * X + p[1] * Y + p[2], p[3] * X + p[4] * Y + p[5]), np.clip((reach * 1.25 - d) / (reach * .5), 0, 1)[..., None], e)
    return out
