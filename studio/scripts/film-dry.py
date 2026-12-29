"""Takes music out of a take's sound and keeps noises such as breath, steps and cloth. No GPU, no model: steady tones (music) are smooth along time in the spectrum, noises are smooth along pitch.

Usage: python -X utf8 studio/scripts/film-dry.py <take.mp4> <out.wav> [strength, 2] [lowest pitch in Hz, 90]
       python -X utf8 studio/scripts/film-dry.py --look <take.mp4> ...                      share of steady tones per half second, 0 to 100
"""
import sys
import wave
from importlib import import_module

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as view

N, HOP = 4096, 1024
WIN = np.hanning(N + 1)[:-1]


def spectrum(x):
    x = np.pad(x, (N, N + HOP))
    return np.fft.rfft(view(x, N)[::HOP] * WIN, axis=1)


def back(s, n):
    out, norm = np.zeros(len(s) * HOP + N), np.zeros(len(s) * HOP + N)
    for i, f in enumerate(np.fft.irfft(s, N, axis=1)):
        out[i * HOP:i * HOP + N] += f * WIN
        norm[i * HOP:i * HOP + N] += WIN ** 2
    return (out / np.maximum(norm, 1e-6))[N:N + n]


def smooth(m, n, axis):
    pad = [(0, 0), (0, 0)]
    pad[axis] = (n // 2, n // 2)
    return np.median(view(np.pad(m, pad, "reflect"), n, axis=axis), axis=-1)


def tones(s):
    """How much of each point of the spectrum belongs to a steady tone, 0 to 1"""
    m = np.abs(s)
    t, p = smooth(m, 71, 0) ** 2, smooth(m, 31, 1) ** 2   # a tone lasts longer than a breath: 1.5 s
    return t / (t + p + 1e-12)


def dry(x, strength, low):
    s = spectrum(x)
    keep = np.clip(1 - tones(s), 0, 1) ** strength
    hz = np.fft.rfftfreq(N, 1 / 48000)
    keep *= np.clip((hz - low) / low, 0, 1)      # the music's bass lives below
    return back(s * keep, len(x))


def main(*a):
    film = import_module("film-join")
    if a[0] == "--look":
        for f in a[1:]:
            _, s = film.read(f, 0)
            p = spectrum(s.mean(0))
            w, e = tones(p), np.abs(p) ** 2
            share = lambda k: round(100 * float((w[k:k + 23] * e[k:k + 23]).sum() / (e[k:k + 23].sum() + 1e-9)))
            print(f, [share(k) for k in range(4, len(p) - 23, 23)])
        return
    _, s = film.read(a[0], 0)
    out = np.stack([dry(c, float(a[2]) if len(a) > 2 else 2, float(a[3]) if len(a) > 3 else 90) for c in s])
    print(f"left of the sound: {100 * float((out ** 2).sum() / (s ** 2).sum()):.0f} %, loudest {abs(out).max():.2f} (was {abs(s).max():.2f})")
    with wave.open(a[1], "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(film.RATE)
        w.writeframes((out.clip(-1, 1).T * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    main(*sys.argv[1:])
