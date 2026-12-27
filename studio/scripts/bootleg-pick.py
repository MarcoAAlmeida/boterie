"""Picks, for every frame, the try whose hands and body match Dalva's own drawing best, and says when none is good enough.

Usage: python -X utf8 studio/scripts/bootleg-pick.py <guides folder> <tries folder> [out.jpg]
Guides: <n>.png, Dalva on grey. Tries: <tries>/<model>/frame-<n>/*.png. Prints a table and writes <tries>/picks.json.
Dalva's gloves are black and Bootleg's are red, so for each frame the place of the hands is known: the black areas of the guide that are
gloves in at least two tries, so one odd try can't mislead it. Four numbers, 0 to 1:
  on       how much of the red lies on Dalva's black areas (hands on the hips instead of cupped: low)
  hands    how much of Dalva's hands is red (a missing hand, a black glove or a turned hand: low)
  body     how well the outline agrees, legs left out
  clean    1 less what doesn't belong: her old blue or yellow clothes, and motion lines around her
It doesn't check shoes against boots, or the length of her hair and jacket.
Neighbours that are the same pose in Dalva's drawings (SAME) always share the better picture, so hands can't change between them.
A frame with no good try borrows the picture of the frame whose pose is nearest, when Dalva's two drawings are nearly the same (TWIN).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIDE = 512
GOOD = {"on": .80, "hands": .80, "body": .80, "clean": .95}


def grow(m, k):
    f = ImageFilter.MaxFilter if k > 0 else ImageFilter.MinFilter
    return np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(f(2 * abs(k) + 1))) > 127


def load(p):
    a = np.array(Image.open(p).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)).astype(int)
    back = np.median(np.concatenate([a[:6].reshape(-1, 3), a[:, :6].reshape(-1, 3)]), 0)
    return a, np.abs(a - back).max(-1) > 25


def red(a, fig):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = fig & (r > 55) & (r > 1.9 * g) & (r > 1.35 * b) & (g < 75)
    return grow(grow(m, -1), 1)  # lips are too small to count


SAME = .88
TWIN = .72  # Marco accepted frame 3's drawing in frame 2 of the Hadouken, which are .75 alike


def alike(a, b):
    """How much two of Dalva's drawings agree above the legs, once laid on each other"""
    m = []
    for p in (a, b):
        f = load(p)[1]
        ys, xs = np.nonzero(f)
        top = f[ys.min():ys.min() + int(.55 * np.ptp(ys)), xs.min():]
        c = np.zeros((SIDE, SIDE * 2), bool)
        x = SIDE - int(np.median(np.nonzero(top)[1]))
        c[:top.shape[0], x:x + top.shape[1]] = top
        m.append(c)
    return max((m[0] & np.roll(m[1], (dy, dx), (0, 1))).sum() / (m[0] | np.roll(m[1], (dy, dx), (0, 1))).sum() for dy in range(-12, 13, 4) for dx in range(-24, 25, 4))


def main():
    guides, tries = Path(sys.argv[1]), Path(sys.argv[2])
    picks, rows = {}, []
    for guide in sorted(guides.glob("*.png"), key=lambda p: int(p.stem)):
        n = guide.stem
        g, body = load(guide)
        dark = grow(grow(body & (g.max(-1) < 75), -2), 2)
        files = [p for p in sorted(tries.glob(f"*/frame-{n}/*.png"))]
        data = [(p, *load(p)) for p in files]
        reds = [red(a, f) for _, a, f in data]
        hand = dark & grow(np.sum(reds, 0) >= min(2, len(reds)), 3)
        out = []
        for (p, a, f), r in zip(data, reds):
            on = (r & grow(dark, 5)).sum() / max(1, r.sum())
            hands = (hand & grow(r, 3)).sum() / max(1, hand.sum())
            legs = int(np.nonzero(body)[0].min() + .55 * np.ptp(np.nonzero(body)[0]))  # her trousers were wide: compare the upper body only
            u, v = body[:legs], f[:legs]
            fit = (u & v).sum() / (u | v).sum()
            old = f & (((a[..., 2] > 1.5 * a[..., 0]) & (a[..., 2] > 70)) | ((a[..., 0] > 150) & (a[..., 1] > 110) & (a[..., 2] < 60)))
            lines = f & ~grow(grow(f, -2), 7)
            clean = 1 - min(1, (old.sum() + 4 * lines.sum()) / f.sum())
            s = {"on": round(float(on), 2), "hands": round(float(hands), 2), "body": round(float(fit), 2), "clean": round(float(clean), 2)}
            out.append((on * hands * fit * clean, all(s[k] >= GOOD[k] for k in GOOD), s, p))
        out.sort(key=lambda x: -x[0])
        best = out[0]
        picks[n] = {"file": best[3].relative_to(tries).as_posix(), "good": bool(best[1]), **best[2]}
        rows.append((guide, out))
        print(f"frame {n}: {'' if best[1] else 'NONE GOOD, best is '}{best[3].parent.parent.name} {best[3].stem[-2:-1]}")
        for sc, ok, s, p in out:
            print(f"    {'ok ' if ok else 'bad'} {sc:.2f} {s}  {p.parent.parent.name} {p.stem[-2:-1]}")
    where = {g.stem: g for g, _ in rows}
    score = {g.stem: o[0][0] for g, o in rows}
    for a, b in zip(list(picks), list(picks)[1:]):
        if (k := alike(where[a], where[b])) >= SAME and "borrow" not in picks[a]:
            low, high = sorted((a, b), key=lambda n: score[n])
            picks[low] = {**picks[high], "borrow": high}
            print(f"frame {low}: the same pose as frame {high} ({k:.2f} alike), shares its picture")
    for n, q in picks.items():
        if not q["good"]:
            near = max(((alike(where[n], where[k]), k) for k, o in picks.items() if o["good"]), default=(0, ""))
            if near[0] >= TWIN:
                q.update(borrow=near[1], file=picks[near[1]]["file"])
            print(f"frame {n}: {'borrows' if near[0] >= TWIN else 'must be drawn again, nearest is'} frame {near[1]} ({near[0]:.2f} alike)")
    (tries / "picks.json").write_text(json.dumps(picks, indent=1) + "\n", "utf-8")
    if sys.argv[3:]:
        z = 250
        im = Image.new("RGB", (z * (1 + max(len(o) for _, o in rows)), z * len(rows)), "white")
        d = ImageDraw.Draw(im)
        for y, (guide, out) in enumerate(rows):
            for x, (p, ok, text) in enumerate([(guide, None, "Dalva")] + [(o[3], o[1], f"{o[2]['on']} {o[2]['hands']} {o[2]['body']} {o[2]['clean']} {o[3].parent.parent.name} {o[3].stem[-2:-1]}") for o in out]):
                im.paste(Image.open(p).convert("RGB").resize((z - 6, z - 6), Image.LANCZOS), (x * z + 3, y * z + 3))
                if ok is not None:
                    d.rectangle((x * z + 1, y * z + 1, x * z + z - 2, y * z + z - 2), outline=(40, 160, 70) if ok else (210, 60, 60), width=4)
                d.text((x * z + 8, y * z + 8), text, (0, 0, 0))
        im.save(sys.argv[3], quality=90)


if __name__ == "__main__":
    main()
