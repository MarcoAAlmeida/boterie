"""Joins takes into one film: hard cuts between them, a fade from black at the start and to black at the end, sound included. No GPU.

Usage: python -X utf8 studio/scripts/film-join.py <out.mp4> <take.mp4>[:<frames to drop at its start>[:<loudness>]] ...
A take that continues another repeats its last 22 frames: give it as take.mp4:22; take.mp4:22:1.8 also makes its sound 1.8 times louder. All takes need the same size and frame rate.
"""
import re
import sys
from fractions import Fraction
from pathlib import Path

import av
import numpy as np

import made

PARTS = []  # what has been read since the last film was written: its recipe
FPS, RATE, FADE_IN, FADE_OUT, SOFT = 24, 48000, 1.0, 2.0, .03  # seconds; SOFT hides the click where two sounds meet


def read(path, drop):
    PARTS.append((path, None, f"without its first {drop} pictures" if drop else None))
    with av.open(path) as c:
        frames = [f.to_ndarray(format="rgb24") for f in c.decode(video=0)]
    with av.open(path) as c:
        r = av.AudioResampler("fltp", "stereo", RATE)
        parts = [p.to_ndarray() for f in c.decode(audio=0) for p in r.resample(f)] + [p.to_ndarray() for p in r.resample(None)]
    sound = np.concatenate(parts, 1)
    want = len(frames) * RATE // FPS
    sound = np.pad(sound, ((0, 0), (0, max(0, want - sound.shape[1]))))[:, drop * RATE // FPS:want].copy()
    n = round(SOFT * RATE)
    sound[:, :n] *= np.linspace(0, 1, n)
    sound[:, -n:] *= np.linspace(1, 0, n)
    return frames[drop:], sound


def main(out, *takes):
    frames, sounds = [], []
    for t in takes:
        path, drop, gain = re.fullmatch(r"(.+?\.mp4)(?::(\d+))?(?::([\d.]+))?", t).groups()
        f, s = read(path, int(drop or 0))
        s *= float(gain or 1)
        print(f"{Path(path).parent.name}/{Path(path).name}: from {len(frames) / FPS:.2f} s, {len(f) / FPS:.2f} s, loudest {abs(s).max():.2f}")
        frames += f
        sounds.append(s)
    sound = np.concatenate(sounds, 1)
    write(out, frames, sound)


def write(out, frames, sound, fade=True, crf=17, preset="slow"):
    a, b, n = round(FADE_IN * FPS), round(FADE_OUT * FPS), len(frames)
    level = lambda i: min(1, i / a, (n - 1 - i) / b) if fade else 1
    t = np.arange(sound.shape[1]) / RATE
    sound = (sound * (np.clip(np.minimum(t / FADE_IN, (t[-1] - t) / FADE_OUT), 0, 1) if fade else 1)).astype(np.float32).clip(-1, 1)
    h, w = frames[0].shape[:2]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with av.open(out, "w", options={"movflags": "faststart"}) as c:
        v = c.add_stream("libx264", rate=FPS, options={"crf": str(crf), "preset": preset})
        v.width, v.height, v.pix_fmt = w, h, "yuv420p"
        s = c.add_stream("aac", rate=RATE, layout="stereo")
        s.bit_rate = 192000
        for i, f in enumerate(frames):
            k = level(i)
            p = av.VideoFrame.from_ndarray(f if k == 1 else (f * k).astype(np.uint8), format="rgb24")
            p.pts, p.time_base = i, Fraction(1, FPS)
            c.mux(v.encode(p))
        c.mux(v.encode())
        for i in range(0, sound.shape[1], 1024):
            p = av.AudioFrame.from_ndarray(np.ascontiguousarray(sound[:, i:i + 1024]), format="fltp", layout="stereo")
            p.sample_rate, p.pts, p.time_base = RATE, i, Fraction(1, RATE)
            c.mux(s.encode(p))
        c.mux(s.encode())
    made.note(out, parts=list(dict.fromkeys(PARTS)))
    PARTS.clear()
    print(f"{out}: {n / FPS:.1f} s, {Path(out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main(*sys.argv[1:])
